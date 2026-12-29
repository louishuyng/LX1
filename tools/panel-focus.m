// From the repository root: clang -fobjc-arc -framework Cocoa -framework QuartzCore tools/panel-focus.m -o "$TMPDIR/panel-focus" && "$TMPDIR/panel-focus"
// Add -DREAL_KEY in a GUI session to ask WindowServer instead of simulating key notifications.
#import <Cocoa/Cocoa.h>
@interface UiPanel : NSPanel
@property int attempts;
@property int failures;
@property BOOL simulatedKey;
@end
#import "../app/SplitGlow.m"

@implementation UiPanel
- (BOOL)canBecomeKeyWindow { return YES; }
- (void)makeKeyWindow {
    if (++_attempts <= _failures) return;
#ifdef REAL_KEY
    [super makeKeyWindow];
#else
    self.simulatedKey = YES;
    [NSNotificationCenter.defaultCenter postNotificationName:NSWindowDidBecomeKeyNotification object:self];
#endif
}
#ifndef REAL_KEY
- (BOOL)isKeyWindow { return self.simulatedKey; }
#endif
@end

@interface Field : NSView
@end
@implementation Field
- (BOOL)acceptsFirstResponder { return YES; }
@end

static UiPanel *panel(NSString *title, int failures) {
    UiPanel *p = [[UiPanel alloc] initWithContentRect:NSMakeRect(0,0,1,1)
        styleMask:NSWindowStyleMaskBorderless | NSWindowStyleMaskNonactivatingPanel
        backing:NSBackingStoreBuffered defer:NO];
    p.title = title;
    p.contentView = [Field new];
    p.failures = failures;
    p.animationBehavior = NSWindowAnimationBehaviorNone;
    p.hidesOnDeactivate = NO;
    return p;
}

static void drain(void) {
    NSDate *until = [NSDate dateWithTimeIntervalSinceNow:0.1];
    while (until.timeIntervalSinceNow > 0) {
        NSEvent *event = [NSApp nextEventMatchingMask:NSEventMaskAny untilDate:until
            inMode:NSDefaultRunLoopMode dequeue:YES];
        if (event) [NSApp sendEvent:event];
    }
}

int main(void) {
    @autoreleasepool {
        [NSApplication sharedApplication];
        [NSApp setActivationPolicy:NSApplicationActivationPolicyAccessory];
        [NSApp finishLaunching];
        UiPanel *launcher = panel(@"Muỗi", 1);
        MuoiRevealPanel(launcher, launcher.contentView);
        assert(!launcher.keyWindow && launcher.attempts == 1);
        drain();
        assert(launcher.keyWindow && launcher.firstResponder == launcher.contentView && launcher.attempts == 2);
        [launcher orderOut:nil];

        launcher = panel(@"Muỗi", 3);
        MuoiRevealPanel(launcher, launcher.contentView);
        drain();
        assert(launcher.attempts == 2);
        [launcher orderOut:nil];

        launcher = panel(@"Muỗi", 1);
        UiPanel *peer = panel(@"Muỗi note", 0);
        MuoiRevealPanel(launcher, launcher.contentView);
        [peer orderFrontRegardless];
        [peer makeKeyWindow];
        assert(peer.keyWindow);
        drain();
        assert(peer.keyWindow && launcher.attempts == 1);
        [peer orderOut:nil];
        [launcher orderOut:nil];

        launcher = panel(@"Muỗi", 4);
        MuoiRevealPanel(launcher, launcher.contentView);
        MuoiRevealPanel(launcher, launcher.contentView);
        drain();
        assert(launcher.attempts == 3 && !launcher.keyWindow);
        [launcher orderOut:nil];

        launcher = panel(@"Muỗi", 1);
        MuoiRevealPanel(launcher, launcher.contentView);
        [launcher orderOut:nil];
        drain();
        assert(launcher.attempts == 1);
        launcher = panel(@"Muỗi", 1);
        MuoiRevealPanel(launcher, launcher.contentView);
        [NSNotificationCenter.defaultCenter postNotificationName:NSWindowDidResignKeyNotification object:launcher];
        drain();
        assert(launcher.attempts == 1);
        [launcher orderOut:nil];

        launcher = panel(@"Muỗi", 1);
        MuoiRevealPanel(launcher, launcher.contentView);
        [NSWorkspace.sharedWorkspace.notificationCenter postNotificationName:NSWorkspaceDidActivateApplicationNotification object:nil];
        drain();
        assert(launcher.attempts == 1);
        [launcher orderOut:nil];
        puts("PASS: recovery, bounded failure, peer takeover, supersession, hide, resignation, app switch");
    }
}
