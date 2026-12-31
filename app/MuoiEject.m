// Only a direct, removable disk with one plain volume can be ejected.
// A second volume could be busy after macOS has already unmounted the first.
#import <Foundation/Foundation.h>
#import "MuoiQuit.h"
#import <DiskArbitration/DiskArbitration.h>
#import <IOKit/IOKitLib.h>
#import <IOKit/storage/IOBlockStorageDriver.h>
#import <IOKit/storage/IOMedia.h>
#import <IOKit/storage/IOPartitionScheme.h>
#import <IOKit/storage/IOStorageProtocolCharacteristics.h>
#include <errno.h>
#include <mach/error.h>

@interface MuoiEject : NSObject
+ (NSDictionary *)perform:(NSString *)command operation:(NSString *)op token:(NSString *)token;
@end

static NSDictionary *MuoiEjectCandidate(NSDictionary *disk, NSDictionary *volume,
                                         uint64_t diskID, uint64_t volumeID, uint64_t bootID,
                                         BOOL unmounted) {
    if (!diskID || !volumeID || !bootID || diskID == bootID || volumeID == bootID) return nil;
    NSString *whole = (__bridge NSString *)kDADiskDescriptionMediaWholeKey;
    NSString *leaf = (__bridge NSString *)kDADiskDescriptionMediaLeafKey;
    NSString *mount = (__bridge NSString *)kDADiskDescriptionVolumePathKey;
    id yes = (__bridge id)kCFBooleanTrue, no = (__bridge id)kCFBooleanFalse;
    id plain = diskID == volumeID ? yes : no;
    if (disk[whole] != yes || disk[leaf] != plain || volume[whole] != plain ||
        volume[leaf] != yes || (plain == no && disk[mount]) ||
        disk[(__bridge NSString *)kDADiskDescriptionDeviceInternalKey] != no ||
        disk[(__bridge NSString *)kDADiskDescriptionMediaRemovableKey] != yes ||
        disk[(__bridge NSString *)kDADiskDescriptionMediaEjectableKey] != yes) return nil;

    NSString *bus = disk[(__bridge NSString *)kDADiskDescriptionDeviceProtocolKey];
    NSString *kind = volume[(__bridge NSString *)kDADiskDescriptionVolumeKindKey];
    NSString *bsd = disk[(__bridge NSString *)kDADiskDescriptionMediaBSDNameKey];
    NSNumber *size = disk[(__bridge NSString *)kDADiskDescriptionMediaSizeKey];
    if (![bus isEqual:@kIOPropertyPhysicalInterconnectTypeUSB] &&
        ![bus isEqual:@kIOPropertyPhysicalInterconnectTypeSecureDigital]) return nil;
    if (![kind isEqual:@"exfat"] && ![kind isEqual:@"msdos"] && ![kind isEqual:@"hfs"]) return nil;
    if (![bsd isKindOfClass:NSString.class] || ![bsd hasPrefix:@"disk"] || bsd.length <= 4 ||
        ![size isKindOfClass:NSNumber.class] || size == yes || size.longLongValue <= 0) return nil;
    for (NSUInteger i = 4; i < bsd.length; i++) {
        unichar digit = [bsd characterAtIndex:i];
        if (digit < '0' || digit > '9') return nil;
    }

    // A new attachment can inherit both the BSD name and a cloned filesystem UUID.
    NSString *token = [NSString stringWithFormat:@"%llu:%llu:%@:%@:%@:%@", diskID, volumeID, bsd, size, bus, kind];
    NSURL *url = volume[mount];
    if (unmounted) return url ? nil : @{@"token": token};
    if (![url isKindOfClass:NSURL.class] || !url.isFileURL ||
        ![url.path.stringByDeletingLastPathComponent isEqual:@"/Volumes"]) return nil;
    NSString *name = url.lastPathComponent;
    if (!name.length || [name rangeOfCharacterFromSet:NSCharacterSet.controlCharacterSet].location != NSNotFound) return nil;
    return @{@"title": name, @"detail": [NSString stringWithFormat:@"%@ · %@", bus, bsd],
             @"action": @"Eject", @"token": token,
             @"confirm": [NSString stringWithFormat:@"Eject “%@” (%@)?", name, bsd]};
}

static uint64_t MuoiEjectID(io_service_t media) {
    uint64_t entryID = 0;
    return media && IORegistryEntryGetRegistryEntryID(media, &entryID) == KERN_SUCCESS ? entryID : 0;
}

static uint64_t MuoiEjectDiskID(DADiskRef disk) {
    // Resolve the current owner of the name, not a retained media handle.
    const char *name = disk ? DADiskGetBSDName(disk) : NULL;
    if (!name) return 0;
    CFMutableDictionaryRef match = IOBSDNameMatching(kIOMainPortDefault, 0, name);
    if (!match) return 0;
    io_service_t media = IOServiceGetMatchingService(kIOMainPortDefault, match);
    uint64_t entryID = MuoiEjectID(media);
    if (media) IOObjectRelease(media);
    return entryID;
}

static uint64_t MuoiEjectBootID(DASessionRef session) {
    NSURL *root = [NSURL fileURLWithPath:@"/" isDirectory:YES];
    DADiskRef boot = DADiskCreateFromVolumePath(NULL, session, (__bridge CFURLRef)root);
    if (!boot) return 0;
    DADiskRef whole = DADiskCopyWholeDisk(boot);
    uint64_t entryID = MuoiEjectDiskID(whole);
    if (whole) CFRelease(whole);
    CFRelease(boot);
    return entryID;
}

static BOOL MuoiEjectParent(io_service_t media, const char *className) {
    io_registry_entry_t parent;
    if (IORegistryEntryGetParentEntry(media, kIOServicePlane, &parent) != KERN_SUCCESS) return NO;
    BOOL matches = IOObjectConformsTo(parent, className);
    IOObjectRelease(parent);
    return matches;
}

static io_service_t MuoiEjectCopyVolume(io_service_t media) {
    if (!MuoiEjectParent(media, kIOBlockStorageDriverClass)) return IO_OBJECT_NULL;
    io_iterator_t children;
    if (IORegistryEntryCreateIterator(media, kIOServicePlane, kIORegistryIterateRecursively,
                                      &children) != KERN_SUCCESS) return IO_OBJECT_NULL;
    io_service_t child, volume = IO_OBJECT_NULL;
    BOOL valid = YES;
    while ((child = IOIteratorNext(children))) {
        if (!IOObjectConformsTo(child, kIOMediaClass)) {
            IOObjectRelease(child);
            continue;
        }
        if (volume || !MuoiEjectParent(child, kIOPartitionSchemeClass)) {
            IOObjectRelease(child);
            valid = NO;
            break;
        }
        volume = child;
    }
    valid = valid && IOIteratorIsValid(children);
    IOObjectRelease(children);
    if (!valid) {
        if (volume) IOObjectRelease(volume);
        return IO_OBJECT_NULL;
    }
    if (volume) return volume;
    return IOObjectRetain(media) == KERN_SUCCESS ? media : IO_OBJECT_NULL;
}

static NSDictionary *MuoiEjectInspect(DASessionRef session, DADiskRef disk, io_service_t media,
                                       uint64_t bootID, BOOL unmounted) {
    io_service_t volume = MuoiEjectCopyVolume(media);
    if (!volume) return nil;
    DADiskRef part = DADiskCreateFromIOMedia(NULL, session, volume);
    NSDictionary *info = CFBridgingRelease(DADiskCopyDescription(disk));
    NSDictionary *contents = part ? CFBridgingRelease(DADiskCopyDescription(part)) : nil;
    uint64_t diskID = MuoiEjectID(media), volumeID = MuoiEjectID(volume);
    BOOL same = MuoiEjectDiskID(part) == volumeID && MuoiEjectDiskID(disk) == diskID;
    if (part) CFRelease(part);
    IOObjectRelease(volume);
    if (!same) return nil;
    return MuoiEjectCandidate(info, contents, diskID, volumeID, bootID, unmounted);
}

typedef struct {
    BOOL finished;
    DAReturn status;
} MuoiEjectResult;

static NSString *MuoiEjectError(MuoiEjectResult result) {
    if (!result.finished) return @"Eject timed out. Check the disk in Finder.";
    if (result.status == kDAReturnSuccess) return nil;
    if (result.status == kDAReturnBusy || result.status == kDAReturnExclusiveAccess ||
        result.status == unix_err(EBUSY)) return @"Disk in use. Close its files and try again.";
    return @"Could not eject the disk. Check it in Finder.";
}

static void MuoiEjectFinished(DADiskRef disk, DADissenterRef dissenter, void *context) {
    (void)disk;
    MuoiEjectResult *result = context;
    result->status = dissenter ? DADissenterGetStatus(dissenter) : kDAReturnSuccess;
    result->finished = YES;
    CFRunLoopStop(CFRunLoopGetCurrent());
}

static void MuoiEjectWait(MuoiEjectResult *result, CFStringRef mode, double seconds) {
    NSTimeInterval end = NSProcessInfo.processInfo.systemUptime + seconds;
    while (!result->finished && !MuoiQuits && NSProcessInfo.processInfo.systemUptime < end)
        if (CFRunLoopRunInMode(mode, 0.05, false) == kCFRunLoopRunFinished) return;
}

static NSDictionary *MuoiEjectApply(DASessionRef session, DADiskRef disk, io_service_t media,
                                    uint64_t bootID, NSString *token) {
    // Only this worker's private mode can deliver callbacks that refer to the stack.
    CFRunLoopRef loop = CFRunLoopGetCurrent();
    CFStringRef mode = CFSTR("MuoiEject");
    for (int phase = 0; phase < 2; phase++) {
        BOOL eject = phase == 1;
        NSDictionary *current = MuoiEjectInspect(session, disk, media, bootID, eject);
        if (![current[@"token"] isEqual:token]) return @{@"error": @"Disk changed. Check it in Finder."};
        MuoiEjectResult result = {0};
        DASessionScheduleWithRunLoop(session, loop, mode);
        if (eject) DADiskEject(disk, kDADiskEjectOptionDefault, MuoiEjectFinished, &result);
        else DADiskUnmount(disk, kDADiskUnmountOptionWhole, MuoiEjectFinished, &result);
        MuoiEjectWait(&result, mode, 10);
        DASessionUnscheduleFromRunLoop(session, loop, mode);
        NSString *error = MuoiEjectError(result);
        if (error) return @{@"error": error};
    }
    return @{@"value": @"Ejected"};
}

@implementation MuoiEject
+ (NSDictionary *)perform:(NSString *)command operation:(NSString *)op token:(NSString *)token {
    if (![command isEqual:@"eject-disks"] || [op isEqual:@"read"]) return @{};
    BOOL apply = [op isEqual:@"apply"];
    if (!apply && ![op isEqual:@"open"]) return @{};
    NSDictionary *unavailable = @{@"error": @"Could not verify removable disks."};
    NSDictionary *changed = @{@"error": @"Disk changed. Choose it again."};
    if (apply && !token.length) return changed;
    DASessionRef session = DASessionCreate(NULL);
    if (!session) return unavailable;
    uint64_t bootID = MuoiEjectBootID(session);
    NSMutableDictionary *match = CFBridgingRelease(IOServiceMatching(kIOMediaClass));
    match[@kIOPropertyMatchKey] = @{@kIOMediaWholeKey: @YES, @kIOMediaRemovableKey: @YES,
                                    @kIOMediaEjectableKey: @YES};
    io_iterator_t disks;
    if (!bootID || !match || IOServiceGetMatchingServices(kIOMainPortDefault,
            (__bridge_retained CFDictionaryRef)match, &disks) != KERN_SUCCESS) {
        CFRelease(session);
        return unavailable;
    }
    NSMutableArray *items = [NSMutableArray array];
    NSDictionary *answer = nil;
    io_service_t media;
    while ((media = IOIteratorNext(disks))) {
        DADiskRef disk = DADiskCreateFromIOMedia(NULL, session, media);
        if (disk) {
            NSDictionary *item = MuoiEjectInspect(session, disk, media, bootID, NO);
            if (apply && [item[@"token"] isEqual:token])
                answer = MuoiEjectApply(session, disk, media, bootID, token);
            if (!apply && item) [items addObject:item];
            CFRelease(disk);
        }
        IOObjectRelease(media);
        if (answer) break;
    }
    if (!answer) answer = apply ? changed : @{@"items": items};
    IOObjectRelease(disks);
    CFRelease(session);
    return answer;
}
@end
