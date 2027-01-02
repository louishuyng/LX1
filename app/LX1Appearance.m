#import <AppKit/AppKit.h>

// The observer lives as long as NSApp. Only changes wake the runner, never a timer.
@interface LX1Appearance : NSObject
+ (NSUInteger)takeAppearance;
@end

@implementation LX1Appearance
static NSUInteger pendingAppearance;

+ (NSUInteger)takeAppearance {
    static LX1Appearance *observer;
    if (!observer) {
        observer = [LX1Appearance new];
        [NSApp addObserver:observer forKeyPath:@"effectiveAppearance"
                    options:NSKeyValueObservingOptionInitial | NSKeyValueObservingOptionNew context:NULL];
    }
    NSUInteger change = pendingAppearance;
    pendingAppearance = 0;
    return change;
}

- (void)observeValueForKeyPath:(NSString *)keyPath ofObject:(id)object
                        change:(NSDictionary *)change context:(void *)context {
    NSAppearanceName name = [NSApp.effectiveAppearance bestMatchFromAppearancesWithNames:
        @[NSAppearanceNameAqua, NSAppearanceNameDarkAqua]];
    pendingAppearance = [name isEqual:NSAppearanceNameAqua] ? 1 : 2;
    [NSApp postEvent:[NSEvent otherEventWithType:NSEventTypeApplicationDefined location:NSZeroPoint
        modifierFlags:0 timestamp:0 windowNumber:0 context:nil subtype:0 data1:0 data2:0] atStart:NO];
}
@end
