#import <Foundation/Foundation.h>
#import <IOKit/pwr_mgt/IOPMLib.h>

@interface MuoiAwake : NSObject
+ (NSDictionary *)perform:(NSString *)command operation:(NSString *)op token:(NSString *)token;
@end

@implementation MuoiAwake
// Only the system worker touches our assertion. A different process keeping the Mac
// awake must never turn our switch on, nor be released when the user stops ours.
+ (NSDictionary *)perform:(NSString *)command operation:(NSString *)op token:(NSString *)token {
    static IOPMAssertionID assertion = kIOPMNullAssertionID;
    static NSString *end;
    if (assertion != kIOPMNullAssertionID) {
        NSDictionary *existing = CFBridgingRelease(IOPMAssertionCopyProperties(assertion));
        if (!existing) {
            assertion = kIOPMNullAssertionID;
            end = nil;
        }
    }
    if ([op isEqualToString:@"read"]) return @{@"value": end ?: @"Off"};
    if ([token isEqualToString:@"stop"]) {
        if (assertion != kIOPMNullAssertionID &&
            IOPMAssertionRelease(assertion) != kIOReturnSuccess &&
            CFBridgingRelease(IOPMAssertionCopyProperties(assertion))) {
            return @{@"error": @"Could not stop Keep awake"};
        }
        assertion = kIOPMNullAssertionID;
        end = nil;
        return @{@"value": @"Off"};
    }
    if (![@[@"15", @"30", @"60", @"120", @"0"] containsObject:token] || assertion != kIOPMNullAssertionID)
        return @{@"error": @"Check the current Keep awake session"};
    NSTimeInterval seconds = token.integerValue * 60;
    IOPMAssertionID created = kIOPMNullAssertionID;
    IOReturn result = IOPMAssertionCreateWithDescription(kIOPMAssertPreventUserIdleSystemSleep,
        CFSTR("Muoi Keep Awake"), NULL, NULL, NULL, seconds, kIOPMAssertionTimeoutActionRelease, &created);
    if (result != kIOReturnSuccess) return @{@"error": @"Could not keep the Mac awake"};
    if (!CFBridgingRelease(IOPMAssertionCopyProperties(created))) {
        IOPMAssertionRelease(created);
        return @{@"error": @"Could not verify Keep awake"};
    }
    assertion = created;
    end = seconds ? [@"Until " stringByAppendingString:[NSDateFormatter localizedStringFromDate:
        [NSDate dateWithTimeIntervalSinceNow:seconds] dateStyle:NSDateFormatterNoStyle timeStyle:NSDateFormatterShortStyle]] : @"Until stopped";
    return @{@"value": end, @"token": token};
}
@end
