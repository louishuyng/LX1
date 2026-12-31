// Resolve a native key loss before the host turns it into a blur, for every launcher page.
typedef enum { MuoiNoQuestion, MuoiQuestion, MuoiSwitched } MuoiFront;

static NSArray *MuoiAgents(void) {
    return @[@"com.apple.UserNotificationCenter", @"com.apple.CoreLocationAgent",
        @"com.apple.accessibility.universalAccessAuthWarn", @"com.apple.SecurityAgent"];
}

static BOOL MuoiQuestionAgent(NSString *identifier, NSString *path) {
    return identifier && [MuoiAgents() containsObject:identifier] && [path hasPrefix:@"/System/Library/"];
}

// A nonactivating launcher can lose the key without changing the frontmost app.
// Never use window titles, which may contain private text and are often unavailable.
static MuoiFront MuoiReadFront(pid_t previous) {
    NSWorkspace *workspace = NSWorkspace.sharedWorkspace;
    NSRunningApplication *front = workspace.frontmostApplication;
    if (MuoiQuestionAgent(front.bundleIdentifier, front.bundleURL.path)) return MuoiQuestion;
    if (front && front.processIdentifier != previous && front.processIdentifier != getpid()) return MuoiSwitched;
    NSMutableSet *agents = [NSMutableSet set];
    for (NSString *identifier in MuoiAgents()) {
        for (NSRunningApplication *app in [NSRunningApplication runningApplicationsWithBundleIdentifier:identifier]) {
            if (MuoiQuestionAgent(identifier, app.bundleURL.path)) [agents addObject:@(app.processIdentifier)];
        }
    }
    if (!agents.count) return MuoiNoQuestion;
    NSArray *windows = CFBridgingRelease(CGWindowListCopyWindowInfo(
        kCGWindowListOptionOnScreenOnly | kCGWindowListExcludeDesktopElements, kCGNullWindowID));
    for (NSDictionary *window in windows) {
        if ([agents containsObject:window[(__bridge id)kCGWindowOwnerPID]] &&
            [window[(__bridge id)kCGWindowAlpha] doubleValue] > 0) return MuoiQuestion;
    }
    return MuoiNoQuestion;
}

@interface MuoiKeyLoss : NSObject
@property (weak) NSWindow *panel;
@property (weak) NSView *view;
@property (copy) void (^blur)(void);
@property pid_t previous;
@property CFTimeInterval deadline;
@property (strong) NSTimer *timeout;
@property BOOL sawQuestion;
@property CFTimeInterval settle;
@property BOOL space;
@property MuoiFront (*readFront)(pid_t);
- (void)received:(MuoiFront)answer;
@end

// Only the most recent loss may return the key. All state except the snapshot lives on the main queue.
static MuoiKeyLoss *muoiLoss;
static pid_t muoiPrevious;

@implementation MuoiKeyLoss
- (void)dealloc { [_timeout invalidate]; }

- (BOOL)pending {
    if (muoiLoss != self) return NO;
    if (!self.panel.visible || self.view.window != self.panel || self.panel.keyWindow) {
        muoiLoss = nil;
        return NO;
    }
    return YES;
}

- (void)finish:(BOOL)recover {
    if (![self pending]) return;
    NSWindow *panel = self.panel;
    NSView *view = self.view;
    void (^blur)(void) = self.blur;
    muoiLoss = nil;
    if (recover && !NSApp.keyWindow) {
        [panel makeKeyWindow];
        if (panel.keyWindow) [panel makeFirstResponder:view];
    }
    if (!panel.keyWindow) blur();
}

- (void)check {
    if (![self pending]) return;
    if ((NSApp.keyWindow && NSApp.keyWindow != self.panel) || CACurrentMediaTime() >= self.deadline) {
        [self finish:NO];
        return;
    }
    pid_t previous = self.previous;
    MuoiFront (*readFront)(pid_t) = self.readFront;
    __weak MuoiKeyLoss *weak = self;
    dispatch_async(dispatch_get_global_queue(QOS_CLASS_USER_INITIATED, 0), ^{
        @autoreleasepool {
            MuoiFront answer = readFront(previous);
            dispatch_async(dispatch_get_main_queue(), ^{ [weak received:answer]; });
        }
    });
}

- (void)received:(MuoiFront)answer {
    if (![self pending]) return;
    // On a new Space macOS activates its last app without a user click.
    BOOL settlingSpace = self.space && !self.sawQuestion;
    if ((answer == MuoiSwitched && !settlingSpace) || NSApp.keyWindow || CACurrentMediaTime() >= self.deadline) {
        [self finish:NO];
        return;
    }
    if (answer == MuoiQuestion) self.sawQuestion = YES;
    else if (self.sawQuestion || self.space || CACurrentMediaTime() >= self.settle) {
        // Recheck after the async snapshot: an app switch must always win.
        pid_t front = NSWorkspace.sharedWorkspace.frontmostApplication.processIdentifier;
        [self finish:settlingSpace || (self.sawQuestion && (front == self.previous || front == getpid()))];
        return;
    }
    // Resign can precede both agent activation and the alert's appearance.
    __weak MuoiKeyLoss *weak = self;
    dispatch_after(dispatch_time(DISPATCH_TIME_NOW, (self.sawQuestion ? 100 : 50) * NSEC_PER_MSEC),
        dispatch_get_main_queue(), ^{ [weak check]; });
}
@end

static void MuoiWatchKeyLoss(NSWindow *panel, NSView *view, void (^blur)(void), BOOL space,
                             MuoiFront (*readFront)(pid_t)) {
    MuoiKeyLoss *loss = [MuoiKeyLoss new];
    loss.panel = panel;
    loss.view = view;
    loss.blur = blur;
    loss.space = space;
    loss.previous = muoiPrevious;
    loss.settle = CACurrentMediaTime() + 0.35;
    loss.deadline = CACurrentMediaTime() + 300;
    loss.readFront = readFront;
    muoiLoss = loss;
    __weak MuoiKeyLoss *weak = loss;
    loss.timeout = [NSTimer scheduledTimerWithTimeInterval:300 repeats:NO block:^(NSTimer *timer) {
        [weak finish:NO];
    }];
    dispatch_async(dispatch_get_main_queue(), ^{ [weak check]; });
}
