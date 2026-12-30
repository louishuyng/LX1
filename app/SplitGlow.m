#import <QuartzCore/QuartzCore.h>

// Each explicit launcher reveal owns at most one more main-queue turn.
static NSUInteger muoiFocusEpoch;

// Arriving on a Space, macOS activates the app that was last used there, which takes the key from the launcher
// 10 to 25 ms after the change. When a person picks an app on another Space, it takes the key before the change.
static const CFTimeInterval MuoiSpaceSettles = 0.25;
static CFTimeInterval muoiSpaceChanged = -1;

static void MuoiWatchSpaces(void) {
    static dispatch_once_t once;
    dispatch_once(&once, ^{
        [NSWorkspace.sharedWorkspace.notificationCenter addObserverForName:NSWorkspaceActiveSpaceDidChangeNotification
            object:nil queue:nil usingBlock:^(NSNotification *note) { muoiSpaceChanged = CACurrentMediaTime(); }];
    });
}

static void MuoiRevealPanel(NSWindow *panel, NSView *view) {
    [panel orderFrontRegardless];
    if (!view || ![panel.title isEqualToString:@"Muỗi"]) {
        [panel makeKeyWindow];
        if (view) [panel makeFirstResponder:view];
        return;
    }

    MuoiWatchSpaces();
    NSUInteger epoch = ++muoiFocusEpoch;
    NSWorkspace *workspace = NSWorkspace.sharedWorkspace;
    NSRunningApplication *front = workspace.frontmostApplication;
    NSNotificationCenter *center = NSNotificationCenter.defaultCenter;
    id resigned = [center addObserverForName:NSWindowDidResignKeyNotification object:panel
        queue:nil usingBlock:^(NSNotification *note) { ++muoiFocusEpoch; }];
    id became = [center addObserverForName:NSWindowDidBecomeKeyNotification object:nil
        queue:nil usingBlock:^(NSNotification *note) {
            if (note.object != panel) ++muoiFocusEpoch;
        }];
    id switched = [workspace.notificationCenter addObserverForName:NSWorkspaceDidActivateApplicationNotification
        object:nil queue:NSOperationQueue.mainQueue usingBlock:^(NSNotification *note) { ++muoiFocusEpoch; }];
    void (^finish)(void) = ^{
        [center removeObserver:resigned];
        [center removeObserver:became];
        [workspace.notificationCenter removeObserver:switched];
    };

    [panel makeKeyWindow];
    [panel makeFirstResponder:view];
    if (panel.keyWindow && panel.firstResponder == view) {
        finish();
        return;
    }
    dispatch_async(dispatch_get_main_queue(), ^{
        finish();
        if (epoch != muoiFocusEpoch || !panel.visible || view.window != panel ||
            ![front isEqual:workspace.frontmostApplication] ||
            (NSApp.keyWindow && NSApp.keyWindow != panel)) return;
        if (!panel.keyWindow) [panel makeKeyWindow];
        if (panel.keyWindow && panel.firstResponder != view) [panel makeFirstResponder:view];
    });
}

// Takes the key back once after a change of Space. `blur` tells the app about every loss that stays.
static void MuoiPanelResigned(NSWindow *panel, NSView *view, void (^blur)(void)) {
    BOOL space = muoiSpaceChanged >= 0 && CACurrentMediaTime() - muoiSpaceChanged < MuoiSpaceSettles;
    if (!space || !panel.visible || ![panel.title isEqualToString:@"Muỗi"]) {
        blur();
        return;
    }
    muoiSpaceChanged = -1;
    dispatch_async(dispatch_get_main_queue(), ^{
        if (panel.visible && !NSApp.keyWindow) {
            [panel makeKeyWindow];
            [panel makeFirstResponder:view];
        }
        if (!panel.keyWindow) blur();
    });
}

static const CGFloat MuoiGlowMargin = 16;
static NSPanel *muoiGlow;
static __weak NSWindow *muoiGlowOwner;

// Stretch only the straight parts. The rounded cutout and falloff stay in points
// even when the panel collapses to the search bar.
static CGImageRef MuoiGlowMask(void) {
    const CGFloat half = MuoiGlowMargin + 6;
    const size_t side = 4 * half;
    CGContextRef ctx = CGBitmapContextCreate(NULL, side, side, 8, side, NULL, (CGBitmapInfo)kCGImageAlphaOnly);
    if (!ctx) return NULL;
    uint8_t *pixels = CGBitmapContextGetData(ctx);
    for (size_t y = 0; y < side; y++) {
        for (size_t x = 0; x < side; x++) {
            CGFloat dx = fabs((x + 0.5) / 2 - half) - 2;
            CGFloat dy = fabs((y + 0.5) / 2 - half) - 2;
            CGFloat distance = hypot(MAX(dx, 0), MAX(dy, 0)) - 4;
            CGFloat t = MIN(1, MAX(0, distance / MuoiGlowMargin));
            pixels[y * side + x] =
                distance < 0 ? 0 : round(115 * (1 - t) * (1 - t) * (1 + t));
        }
    }
    CGImageRef image = CGBitmapContextCreateImage(ctx);
    CGContextRelease(ctx);
    return image;
}

static void MuoiSyncGlow(NSWindow *panel) {
    if (!muoiGlow || muoiGlowOwner != panel) return;
    if (!panel.visible) {
        if (muoiGlow.visible) [muoiGlow orderOut:nil];
        return;
    }
    NSRect frame = NSInsetRect(panel.frame, -MuoiGlowMargin, -MuoiGlowMargin);
    if (!NSEqualRects(frame, muoiGlow.frame)) [muoiGlow setFrame:frame display:NO];
    // AppKit detaches a child when it is ordered out.
    if (!muoiGlow.parentWindow) [panel addChildWindow:muoiGlow ordered:NSWindowBelow];
    if (!muoiGlow.visible) [muoiGlow orderWindow:NSWindowBelow relativeTo:panel.windowNumber];
}

@interface MuoiSplitGlow : NSPanel
@end

@implementation MuoiSplitGlow

- (BOOL)canBecomeKeyWindow { return NO; }
- (BOOL)canBecomeMainWindow { return NO; }

- (NSRect)constrainFrameRect:(NSRect)rect toScreen:(NSScreen *)screen {
    return rect;
}

+ (void)setHidden:(BOOL)hidden {
    if (!hidden || !muoiGlow) return;
    [muoiGlow.parentWindow removeChildWindow:muoiGlow];
    [muoiGlow orderOut:nil];
    muoiGlow = nil;
    muoiGlowOwner = nil;
}

+ (void)setFloat:(float)value forKey:(NSString *)key {
    if (![key isEqualToString:@"accent"]) return;
    NSWindow *panel = muoiGlowOwner;
    if (!panel) {
        for (NSWindow *candidate in NSApp.windows) {
            if ([candidate isKindOfClass:UiPanel.class] && [candidate.title isEqualToString:@"Muỗi"]) {
                panel = candidate;
                break;
            }
        }
        if (!panel) return;
        CGImageRef image = MuoiGlowMask();
        if (!image) return;
        NSPanel *glow = [[self alloc] initWithContentRect:NSInsetRect(panel.frame, -MuoiGlowMargin, -MuoiGlowMargin)
                                               styleMask:NSWindowStyleMaskBorderless | NSWindowStyleMaskNonactivatingPanel
                                                 backing:NSBackingStoreBuffered defer:NO];
        glow.opaque = NO;
        glow.backgroundColor = NSColor.clearColor;
        glow.hasShadow = NO;
        glow.ignoresMouseEvents = YES;
        glow.hidesOnDeactivate = NO;
        glow.excludedFromWindowsMenu = YES;
        glow.animationBehavior = NSWindowAnimationBehaviorNone;
        glow.collectionBehavior = panel.collectionBehavior | NSWindowCollectionBehaviorIgnoresCycle;
        glow.level = panel.level;
        [glow setAccessibilityElement:NO];

        CALayer *light = [CALayer layer];
        CALayer *mask = [CALayer layer];
        mask.contents = (__bridge id)image;
        CGImageRelease(image);
        mask.contentsScale = 2;
        CGFloat inset = 1.0 / (MuoiGlowMargin + 6);
        mask.contentsCenter = CGRectMake((1 - inset) / 2, (1 - inset) / 2, inset, inset);
        light.frame = glow.contentView.bounds;
        mask.frame = light.bounds;
        mask.autoresizingMask = kCALayerWidthSizable | kCALayerHeightSizable;
        light.mask = mask;
        glow.contentView.layer = light;
        glow.contentView.wantsLayer = YES;
        muoiGlow = glow;
        muoiGlowOwner = panel;
    }
    uint32_t rgb = (uint32_t)value;
    NSColor *accent = [NSColor colorWithSRGBRed:(rgb >> 16)/255.0 green:((rgb >> 8) & 255)/255.0
                                          blue:(rgb & 255)/255.0 alpha:1];
    [CATransaction begin];
    [CATransaction setDisableActions:YES];
    muoiGlow.contentView.layer.backgroundColor = accent.CGColor;
    [CATransaction commit];
    MuoiSyncGlow(panel);
}
@end
