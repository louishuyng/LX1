// Exercise the assertion lifecycle without asking powerd to change sleep policy.
#import <Foundation/Foundation.h>
#import <IOKit/pwr_mgt/IOPMLib.h>
#include <assert.h>

static BOOL held, failRelease;
static double seconds;
static IOReturn createAssertion(CFStringRef kind, double timeout, CFStringRef action, IOPMAssertionID *out) {
    assert(!held && CFEqual(kind, kIOPMAssertPreventUserIdleSystemSleep));
    assert(CFEqual(action, kIOPMAssertionTimeoutActionRelease));
    seconds = timeout;
    *out = 17;
    held = YES;
    return kIOReturnSuccess;
}
static IOReturn releaseAssertion(IOPMAssertionID identifier) {
    assert(held && identifier == 17);
    if (failRelease) return kIOReturnError;
    held = NO;
    return kIOReturnSuccess;
}
#define IOPMAssertionCreateWithDescription(type,name,details,reason,bundle,time,action,id) createAssertion(type,time,action,id)
#define IOPMAssertionRelease releaseAssertion
#define IOPMAssertionCopyProperties(id) (held && (id) == 17 ? CFBridgingRetain(@{}) : NULL)
#import "../app/MuoiAwake.m"

int main(void) {
    @autoreleasepool {
        for (NSString *duration in @[@"15", @"30", @"60", @"120", @"0"]) {
            NSDictionary *start = [MuoiAwake perform:@"keep-awake" operation:@"apply" token:duration];
            assert([start[@"token"] isEqual:duration] && seconds == duration.integerValue * 60);
            assert([MuoiAwake perform:@"keep-awake" operation:@"apply" token:@"15"][@"error"]);
            failRelease = YES;
            assert([MuoiAwake perform:@"keep-awake" operation:@"apply" token:@"stop"][@"error"] && held);
            failRelease = NO;
            if (seconds) held = NO; // Simulate macOS expiring the assertion first.
            assert([[MuoiAwake perform:@"keep-awake" operation:@"apply" token:@"stop"][@"value"] isEqual:@"Off"]);
            assert(!held);
        }
        assert([MuoiAwake perform:@"keep-awake" operation:@"apply" token:@"-1"][@"error"] && !held);
    }
}
