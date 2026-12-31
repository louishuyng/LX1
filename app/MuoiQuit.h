// Muỗi quits while a system command may still wait for macOS, so each wait here ends when it does.
#pragma once
#import <Foundation/Foundation.h>
#include <stdatomic.h>

static atomic_bool MuoiQuits;

// Whether `done` came within `seconds`, and before Muỗi quit.
static inline BOOL MuoiWait(dispatch_semaphore_t done, double seconds) {
    NSTimeInterval end = NSProcessInfo.processInfo.systemUptime + seconds;
    while (!MuoiQuits) {
        double left = MIN(end - NSProcessInfo.processInfo.systemUptime, 0.05);
        if (!dispatch_semaphore_wait(done, dispatch_time(DISPATCH_TIME_NOW, (int64_t)(MAX(left, 0) * NSEC_PER_SEC)))) return YES;
        if (left <= 0) return NO;
    }
    return NO;
}
