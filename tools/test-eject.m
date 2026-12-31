// Exercise metadata only. Never open a Disk Arbitration session or enumerate hardware.
#import "../app/MuoiEject.m"
#include <assert.h>

static void never(CFRunLoopTimerRef timer, void *info) { (void)timer; (void)info; }

// The disk never answers, and Muỗi quits meanwhile.
static void quitWhileItWaits(void) {
    CFStringRef mode = CFSTR("MuoiEject");
    CFRunLoopTimerRef timer = CFRunLoopTimerCreate(NULL, CFAbsoluteTimeGetCurrent() + 60, 0, 0, 0, never, NULL);
    CFRunLoopAddTimer(CFRunLoopGetCurrent(), timer, mode);
    dispatch_after(dispatch_time(DISPATCH_TIME_NOW, 200 * NSEC_PER_MSEC), dispatch_get_global_queue(0, 0), ^{ MuoiQuits = YES; });
    NSTimeInterval began = NSProcessInfo.processInfo.systemUptime;
    MuoiEjectResult result = {0};
    MuoiEjectWait(&result, mode, 4);
    assert(!result.finished && NSProcessInfo.processInfo.systemUptime - began < 1);
    CFRelease(timer);
}

int main(void) {
    @autoreleasepool {
        assert(![MuoiEject perform:@"eject-disks" operation:@"read" token:@""].count);
        NSDictionary *disk = @{
            (__bridge NSString *)kDADiskDescriptionMediaWholeKey: @YES,
            (__bridge NSString *)kDADiskDescriptionMediaLeafKey: @NO,
            (__bridge NSString *)kDADiskDescriptionMediaRemovableKey: @YES,
            (__bridge NSString *)kDADiskDescriptionMediaEjectableKey: @YES,
            (__bridge NSString *)kDADiskDescriptionDeviceInternalKey: @NO,
            (__bridge NSString *)kDADiskDescriptionDeviceProtocolKey: @"USB",
            (__bridge NSString *)kDADiskDescriptionMediaBSDNameKey: @"disk7",
            (__bridge NSString *)kDADiskDescriptionMediaSizeKey: @16000000000
        };
        NSString *mount = (__bridge NSString *)kDADiskDescriptionVolumePathKey;
        NSString *kind = (__bridge NSString *)kDADiskDescriptionVolumeKindKey;
        NSString *leaf = (__bridge NSString *)kDADiskDescriptionMediaLeafKey;
        NSString *whole = (__bridge NSString *)kDADiskDescriptionMediaWholeKey;
        NSDictionary *volume = @{whole: @NO, leaf: @YES, kind: @"exfat",
                                 mount: [NSURL fileURLWithPath:@"/Volumes/Field" isDirectory:YES]};
        NSDictionary *item = MuoiEjectCandidate(disk, volume, 71, 72, 10, NO);
        NSString *token = item[@"token"];
        assert(token.length && [item[@"title"] isEqual:@"Field"]);
        assert([item[@"action"] isEqual:@"Eject"] && [item[@"confirm"] containsString:@"Field"]);
        assert([MuoiEjectCandidate(disk, volume, 71, 72, 10, NO)[@"token"] isEqual:token]);
        assert(!MuoiEjectCandidate(disk, volume, 71, 72, 71, NO));
        assert(!MuoiEjectCandidate(disk, volume, 71, 72, 0, NO));
        assert(!MuoiEjectCandidate(disk, volume, 0, 72, 10, NO));
        assert(!MuoiEjectCandidate(disk, volume, 71, 0, 10, NO));

        for (NSString *key in disk) {
            NSMutableDictionary *changed = disk.mutableCopy;
            [changed removeObjectForKey:key];
            assert(!MuoiEjectCandidate(changed, volume, 71, 72, 10, NO));
            changed[key] = [disk[key] isKindOfClass:NSString.class] ? @"Virtual Interface" : @(![disk[key] boolValue]);
            assert(!MuoiEjectCandidate(changed, volume, 71, 72, 10, NO));
        }
        NSMutableDictionary *changed = volume.mutableCopy;
        changed[mount] = [NSURL fileURLWithPath:@"/" isDirectory:YES];
        assert(!MuoiEjectCandidate(disk, changed, 71, 72, 10, NO));
        changed[mount] = volume[mount];
        changed[kind] = @"apfs";
        assert(!MuoiEjectCandidate(disk, changed, 71, 72, 10, NO));
        changed[kind] = volume[kind];
        changed[whole] = @YES;
        assert(!MuoiEjectCandidate(disk, changed, 71, 72, 10, NO));
        changed[whole] = @NO;
        changed[leaf] = @NO;
        assert(!MuoiEjectCandidate(disk, changed, 71, 72, 10, NO));

        // Reusing the BSD name or replacing just the partition invalidates confirmation.
        assert(![MuoiEjectCandidate(disk, volume, 81, 82, 10, NO)[@"token"] isEqual:token]);
        assert(![MuoiEjectCandidate(disk, volume, 71, 82, 10, NO)[@"token"] isEqual:token]);
        assert(!MuoiEjectCandidate(disk, volume, 71, 72, 10, YES));
        NSMutableDictionary *unmounted = volume.mutableCopy;
        [unmounted removeObjectForKey:mount];
        assert(!MuoiEjectCandidate(disk, unmounted, 71, 72, 10, NO));
        assert([MuoiEjectCandidate(disk, unmounted, 71, 72, 10, YES)[@"token"] isEqual:token]);
        assert(![MuoiEjectCandidate(disk, unmounted, 81, 82, 10, YES)[@"token"] isEqual:token]);
        NSMutableDictionary *plain = disk.mutableCopy;
        [plain addEntriesFromDictionary:volume];
        plain[whole] = @YES;
        assert(MuoiEjectCandidate(plain, plain, 71, 71, 10, NO)[@"confirm"]);

        assert(!MuoiEjectError((MuoiEjectResult){YES, kDAReturnSuccess}));
        assert([MuoiEjectError((MuoiEjectResult){NO, 0}) containsString:@"timed out"]);
        assert([MuoiEjectError((MuoiEjectResult){YES, kDAReturnBusy}) containsString:@"in use"]);
        assert([MuoiEjectError((MuoiEjectResult){YES, unix_err(EBUSY)}) containsString:@"in use"]);
        assert(MuoiEjectError((MuoiEjectResult){YES, kDAReturnNotPermitted}));
        quitWhileItWaits();
    }
}
