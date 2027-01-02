// Exercise metadata only. Never open a Disk Arbitration session or enumerate hardware.
#import "../app/LX1Eject.m"
#include <assert.h>

static void never(CFRunLoopTimerRef timer, void *info) { (void)timer; (void)info; }

// The disk never answers, and LX1 quits meanwhile.
static void quitWhileItWaits(void) {
    CFStringRef mode = CFSTR("LX1Eject");
    CFRunLoopTimerRef timer = CFRunLoopTimerCreate(NULL, CFAbsoluteTimeGetCurrent() + 60, 0, 0, 0, never, NULL);
    CFRunLoopAddTimer(CFRunLoopGetCurrent(), timer, mode);
    dispatch_after(dispatch_time(DISPATCH_TIME_NOW, 200 * NSEC_PER_MSEC), dispatch_get_global_queue(0, 0), ^{ LX1Quits = YES; });
    NSTimeInterval began = NSProcessInfo.processInfo.systemUptime;
    LX1EjectResult result = {0};
    LX1EjectWait(&result, mode, 4);
    assert(!result.finished && NSProcessInfo.processInfo.systemUptime - began < 1);
    CFRelease(timer);
}

int main(void) {
    @autoreleasepool {
        assert(![LX1Eject perform:@"eject-disks" operation:@"read" token:@""].count);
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
        NSDictionary *item = LX1EjectCandidate(disk, volume, 71, 72, 10, NO);
        NSString *token = item[@"token"];
        assert(token.length && [item[@"title"] isEqual:@"Field"]);
        assert([item[@"action"] isEqual:@"Eject"] && [item[@"confirm"] containsString:@"Field"]);
        assert([LX1EjectCandidate(disk, volume, 71, 72, 10, NO)[@"token"] isEqual:token]);
        assert(!LX1EjectCandidate(disk, volume, 71, 72, 71, NO));
        assert(!LX1EjectCandidate(disk, volume, 71, 72, 0, NO));
        assert(!LX1EjectCandidate(disk, volume, 0, 72, 10, NO));
        assert(!LX1EjectCandidate(disk, volume, 71, 0, 10, NO));

        for (NSString *key in disk) {
            NSMutableDictionary *changed = disk.mutableCopy;
            [changed removeObjectForKey:key];
            assert(!LX1EjectCandidate(changed, volume, 71, 72, 10, NO));
            changed[key] = [disk[key] isKindOfClass:NSString.class] ? @"Virtual Interface" : @(![disk[key] boolValue]);
            assert(!LX1EjectCandidate(changed, volume, 71, 72, 10, NO));
        }
        NSMutableDictionary *changed = volume.mutableCopy;
        changed[mount] = [NSURL fileURLWithPath:@"/" isDirectory:YES];
        assert(!LX1EjectCandidate(disk, changed, 71, 72, 10, NO));
        changed[mount] = volume[mount];
        changed[kind] = @"apfs";
        assert(!LX1EjectCandidate(disk, changed, 71, 72, 10, NO));
        changed[kind] = volume[kind];
        changed[whole] = @YES;
        assert(!LX1EjectCandidate(disk, changed, 71, 72, 10, NO));
        changed[whole] = @NO;
        changed[leaf] = @NO;
        assert(!LX1EjectCandidate(disk, changed, 71, 72, 10, NO));

        // Reusing the BSD name or replacing just the partition invalidates confirmation.
        assert(![LX1EjectCandidate(disk, volume, 81, 82, 10, NO)[@"token"] isEqual:token]);
        assert(![LX1EjectCandidate(disk, volume, 71, 82, 10, NO)[@"token"] isEqual:token]);
        assert(!LX1EjectCandidate(disk, volume, 71, 72, 10, YES));
        NSMutableDictionary *unmounted = volume.mutableCopy;
        [unmounted removeObjectForKey:mount];
        assert(!LX1EjectCandidate(disk, unmounted, 71, 72, 10, NO));
        assert([LX1EjectCandidate(disk, unmounted, 71, 72, 10, YES)[@"token"] isEqual:token]);
        assert(![LX1EjectCandidate(disk, unmounted, 81, 82, 10, YES)[@"token"] isEqual:token]);
        NSMutableDictionary *plain = disk.mutableCopy;
        [plain addEntriesFromDictionary:volume];
        plain[whole] = @YES;
        assert(LX1EjectCandidate(plain, plain, 71, 71, 10, NO)[@"confirm"]);

        assert(!LX1EjectError((LX1EjectResult){YES, kDAReturnSuccess}));
        assert([LX1EjectError((LX1EjectResult){NO, 0}) containsString:@"timed out"]);
        assert([LX1EjectError((LX1EjectResult){YES, kDAReturnBusy}) containsString:@"in use"]);
        assert([LX1EjectError((LX1EjectResult){YES, unix_err(EBUSY)}) containsString:@"in use"]);
        assert(LX1EjectError((LX1EjectResult){YES, kDAReturnNotPermitted}));
        quitWhileItWaits();
    }
}
