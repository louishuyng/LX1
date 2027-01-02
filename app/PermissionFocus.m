// Resolve a native key loss before the host turns it into a blur, for every launcher page.
typedef enum { LX1NoQuestion, LX1Question, LX1Switched } LX1Front;

static NSArray *LX1Agents(void) {
    return @[@"com.apple.UserNotificationCenter", @"com.apple.CoreLocationAgent",
        @"com.apple.accessibility.universalAccessAuthWarn", @"com.apple.SecurityAgent"];
}

static BOOL LX1QuestionAgent(NSString *identifier, NSString *path) {
    return identifier && [LX1Agents() containsObject:identifier] && [path hasPrefix:@"/System/Library/"];
}

// A nonactivating launcher can lose the key without changing the frontmost app.
// Never use window titles, which may contain private text and are often unavailable.
static LX1Front LX1ReadFront(pid_t previous) {
    NSWorkspace *workspace = NSWorkspace.sharedWorkspace;
    NSRunningApplication *front = workspace.frontmostApplication;
    if (LX1QuestionAgent(front.bundleIdentifier, front.bundleURL.path)) return LX1Question;
    if (front && front.processIdentifier != previous && front.processIdentifier != getpid()) return LX1Switched;
    NSMutableSet *agents = [NSMutableSet set];
    for (NSString *identifier in LX1Agents()) {
        for (NSRunningApplication *app in [NSRunningApplication runningApplicationsWithBundleIdentifier:identifier]) {
            if (LX1QuestionAgent(identifier, app.bundleURL.path)) [agents addObject:@(app.processIdentifier)];
        }
    }
    if (!agents.count) return LX1NoQuestion;
    NSArray *windows = CFBridgingRelease(CGWindowListCopyWindowInfo(
        kCGWindowListOptionOnScreenOnly | kCGWindowListExcludeDesktopElements, kCGNullWindowID));
    for (NSDictionary *window in windows) {
        if ([agents containsObject:window[(__bridge id)kCGWindowOwnerPID]] &&
            [window[(__bridge id)kCGWindowAlpha] doubleValue] > 0) return LX1Question;
    }
    return LX1NoQuestion;
}

@interface LX1KeyLoss : NSObject
@property (weak) NSWindow *panel;
@property (weak) NSView *view;
@property (copy) void (^blur)(void);
@property pid_t previous;
@property CFTimeInterval deadline;
@property (strong) NSTimer *timeout;
@property BOOL sawQuestion;
@property CFTimeInterval settle;
@property BOOL space;
@property LX1Front (*readFront)(pid_t);
- (void)received:(LX1Front)answer;
@end

// Only the most recent loss may return the key. All state except the snapshot lives on the main queue.
static LX1KeyLoss *lx1Loss;
static pid_t lx1Previous;

@implementation LX1KeyLoss
- (void)dealloc { [_timeout invalidate]; }

- (BOOL)pending {
    if (lx1Loss != self) return NO;
    if (!self.panel.visible || self.view.window != self.panel || self.panel.keyWindow) {
        lx1Loss = nil;
        return NO;
    }
    return YES;
}

- (void)finish:(BOOL)recover {
    if (![self pending]) return;
    NSWindow *panel = self.panel;
    NSView *view = self.view;
    void (^blur)(void) = self.blur;
    lx1Loss = nil;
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
    LX1Front (*readFront)(pid_t) = self.readFront;
    __weak LX1KeyLoss *weak = self;
    dispatch_async(dispatch_get_global_queue(QOS_CLASS_USER_INITIATED, 0), ^{
        @autoreleasepool {
            LX1Front answer = readFront(previous);
            dispatch_async(dispatch_get_main_queue(), ^{ [weak received:answer]; });
        }
    });
}

- (void)received:(LX1Front)answer {
    if (![self pending]) return;
    // On a new Space macOS activates its last app without a user click.
    BOOL settlingSpace = self.space && !self.sawQuestion;
    if ((answer == LX1Switched && !settlingSpace) || NSApp.keyWindow || CACurrentMediaTime() >= self.deadline) {
        [self finish:NO];
        return;
    }
    if (answer == LX1Question) self.sawQuestion = YES;
    else if (self.sawQuestion || self.space || CACurrentMediaTime() >= self.settle) {
        // Recheck after the async snapshot: an app switch must always win.
        pid_t front = NSWorkspace.sharedWorkspace.frontmostApplication.processIdentifier;
        [self finish:settlingSpace || (self.sawQuestion && (front == self.previous || front == getpid()))];
        return;
    }
    // Resign can precede both agent activation and the alert's appearance.
    __weak LX1KeyLoss *weak = self;
    dispatch_after(dispatch_time(DISPATCH_TIME_NOW, (self.sawQuestion ? 100 : 50) * NSEC_PER_MSEC),
        dispatch_get_main_queue(), ^{ [weak check]; });
}
@end

static void LX1WatchKeyLoss(NSWindow *panel, NSView *view, void (^blur)(void), BOOL space,
                             LX1Front (*readFront)(pid_t)) {
    LX1KeyLoss *loss = [LX1KeyLoss new];
    loss.panel = panel;
    loss.view = view;
    loss.blur = blur;
    loss.space = space;
    loss.previous = lx1Previous;
    loss.settle = CACurrentMediaTime() + 0.35;
    loss.deadline = CACurrentMediaTime() + 300;
    loss.readFront = readFront;
    lx1Loss = loss;
    __weak LX1KeyLoss *weak = loss;
    loss.timeout = [NSTimer scheduledTimerWithTimeInterval:300 repeats:NO block:^(NSTimer *timer) {
        [weak finish:NO];
    }];
    dispatch_async(dispatch_get_main_queue(), ^{ [weak check]; });
}
