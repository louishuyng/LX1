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
- (void)orderOut:(id)sender {
    self.simulatedKey = NO;
    [super orderOut:sender];
}
#endif
@end

@interface App : NSApplication
@end
@implementation App
#ifndef REAL_KEY
- (NSWindow *)keyWindow {
    for (NSWindow *window in self.windows) if (window.keyWindow) return window;
    return nil;
}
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

// Half a second at least, and then until `done`: a shared runner can take seconds for what a Mac does at once.
static void drainUntil(BOOL (^done)(void)) {
    NSDate *least = [NSDate dateWithTimeIntervalSinceNow:0.5];
    NSDate *most = [NSDate dateWithTimeIntervalSinceNow:30];
    while (least.timeIntervalSinceNow > 0 || (!done() && most.timeIntervalSinceNow > 0)) {
        NSEvent *event = [NSApp nextEventMatchingMask:NSEventMaskAny untilDate:[NSDate dateWithTimeIntervalSinceNow:0.05]
            inMode:NSDefaultRunLoopMode dequeue:YES];
        if (event) [NSApp sendEvent:event];
    }
}
static void drain(void) { drainUntil(^{ return YES; }); }
static void drainLoss(void) { drainUntil(^BOOL { return !muoiLoss; }); }

// What macOS does to a launcher with the key. `how` says what came before. Returns how often the app heard of the loss.
typedef enum { Nothing, Space, SpaceLongAgo, SpaceThenNote, SpaceThenHide } How;
static int lose(UiPanel *p, How how) {
    static int blurs;
    blurs = 0;
    MuoiRevealPanel(p, p.contentView);
    if (how != Nothing) [NSWorkspace.sharedWorkspace.notificationCenter
        postNotificationName:NSWorkspaceActiveSpaceDidChangeNotification object:nil];
    if (how == SpaceLongAgo) [NSThread sleepForTimeInterval:MuoiSpaceSettles + 0.1];
    p.simulatedKey = NO;
    MuoiPanelResigned(p, p.contentView, ^{ ++blurs; });
    UiPanel *note = nil;
    if (how == SpaceThenNote) {
        note = panel(@"Muỗi note", 0);
        [note orderFrontRegardless];
        [note makeKeyWindow];
    }
    if (how == SpaceThenHide) [p orderOut:nil];
    drainLoss();
    [note orderOut:nil];
    return blurs;
}

#ifndef REAL_KEY
// Simulate the owner of an alert changing off the main thread, never a real permission.
static MuoiFront alertThenReturn(pid_t previous) {
    assert(!NSThread.isMainThread);
    static int sample;
    return sample++ % 6 == 4 ? MuoiQuestion : MuoiNoQuestion;
}
static MuoiFront alertStillUp(pid_t previous) {
    assert(!NSThread.isMainThread);
    return MuoiQuestion;
}

static void checkQuestions(void) {
    for (NSString *identifier in MuoiAgents()) {
        assert(MuoiQuestionAgent(identifier, @"/System/Library/CoreServices/Test.app"));
        assert(!MuoiQuestionAgent(identifier, @"/Applications/Test.app"));
    }
    assert(!MuoiQuestionAgent(@"com.apple.finder", @"/System/Library/CoreServices/Finder.app"));
    assert(!MuoiQuestionAgent(nil, nil));
    UiPanel *p = panel(@"Muỗi", 0);
    __block int blurs = 0;
    void (^blur)(void) = ^{ ++blurs; };
    for (int answer = 0; answer < 2; ++answer) {
        MuoiRevealPanel(p, p.contentView);
        p.simulatedKey = NO;
        MuoiWatchKeyLoss(p, p.contentView, blur, NO, alertThenReturn);
        // The question comes at the fifth look, however long that takes here.
        muoiLoss.settle = muoiLoss.deadline;
        drainLoss();
        assert(!muoiLoss && !blurs && p.keyWindow && p.firstResponder == p.contentView);
    }
    p.simulatedKey = NO;
    MuoiWatchKeyLoss(p, p.contentView, blur, NO, alertStillUp);
    drainUntil(^BOOL { return muoiLoss.sawQuestion; });
    assert(muoiLoss.sawQuestion && !blurs && !p.keyWindow);
    [muoiLoss received:MuoiSwitched];
    drainLoss();
    assert(!muoiLoss && blurs == 1 && !p.keyWindow);
    MuoiWatchKeyLoss(p, p.contentView, blur, NO, alertStillUp);
    muoiLoss.deadline = 0;
    drainLoss();
    assert(!muoiLoss && blurs == 2 && !p.keyWindow);
    MuoiWatchKeyLoss(p, p.contentView, blur, NO, alertStillUp);
    MuoiRevealPanel(p, p.contentView);
    drainLoss();
    assert(!muoiLoss && blurs == 2 && p.keyWindow);
    p.simulatedKey = NO;
    MuoiWatchKeyLoss(p, p.contentView, blur, NO, alertStillUp);
    [p orderOut:nil];
    drainLoss();
    assert(!muoiLoss && blurs == 2 && !p.visible);
}
#endif

int main(void) {
    @autoreleasepool {
        [App sharedApplication];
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
#ifndef REAL_KEY
        launcher = panel(@"Muỗi", 0);
        assert(lose(launcher, Space) == 0 && launcher.keyWindow && launcher.firstResponder == launcher.contentView);
        // One change of Space gives the key back once. After that somebody else wants it.
        launcher.simulatedKey = NO;
        __block int blurs = 0;
        MuoiPanelResigned(launcher, launcher.contentView, ^{ ++blurs; });
        drainLoss();
        assert(blurs == 1 && !launcher.keyWindow);
        assert(lose(launcher, Nothing) == 1 && !launcher.keyWindow);
        assert(lose(launcher, SpaceLongAgo) == 1 && !launcher.keyWindow);
        assert(lose(launcher, SpaceThenNote) == 1 && !launcher.keyWindow);
        lose(launcher, SpaceThenHide);
        assert(!launcher.visible && !launcher.keyWindow);
        launcher = panel(@"Muỗi", 0);
        MuoiRevealPanel(launcher, launcher.contentView);
        launcher.failures = 9;
        assert(lose(launcher, Space) == 1 && !launcher.keyWindow);
        [launcher orderOut:nil];
        peer = panel(@"Muỗi note", 0);
        assert(lose(peer, Space) == 1);
        [peer orderOut:nil];
        checkQuestions();
#endif
        puts("PASS: recovery, bounded failure, peer takeover, supersession, hide, resignation, app switch, Space change, permission alerts");
    }
}
