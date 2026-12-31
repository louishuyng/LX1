// From the repository root: clang -fobjc-arc -framework Cocoa -framework QuartzCore tools/mask-window.m -o build/mask-window && build/mask-window
// Asks the real macOS, so it shows two small windows for a moment. macOS may give the first one the keyboard.
#import <Cocoa/Cocoa.h>
@interface UiPanel : NSPanel
@property int left;
@end
#define MUOI_MASK_TEST
#import "../app/SplitGlow.m"
#define muoiMask muoiMasks[0].window
#define muoiMaskFace muoiMasks[0].face
#define muoiMaskBadge muoiMasks[0].badge
#define muoiMaskDrawn muoiMasks[0].drawn

@implementation UiPanel
- (BOOL)canBecomeKeyWindow { return YES; }
- (NSRect)constrainFrameRect:(NSRect)rect toScreen:(NSScreen *)screen { return rect; }
- (void)resignKeyWindow { ++_left; [super resignKeyWindow]; }
// The same four as in tools/blood-0.0.22.patch.
- (void)orderFrontRegardless { [super orderFrontRegardless]; MuoiSyncGlow(self); }
- (void)orderOut:(id)sender { [super orderOut:sender]; MuoiSyncGlow(self); }
- (void)setFrameOrigin:(NSPoint)origin { [super setFrameOrigin:origin]; MuoiSyncGlow(self); }
- (void)setFrame:(NSRect)frame display:(BOOL)display { [super setFrame:frame display:display]; MuoiSyncGlow(self); }
@end

static void check(BOOL ok, NSString *what) {
    if (ok) return;
    fprintf(stderr, "FAIL: %s\n", what.UTF8String);
    exit(1);
}

static UiPanel *panel(NSString *title, NSRect at) {
    UiPanel *p = [[UiPanel alloc] initWithContentRect:at styleMask:NSWindowStyleMaskBorderless | NSWindowStyleMaskNonactivatingPanel
                                              backing:NSBackingStoreBuffered defer:NO];
    p.title = title;
    p.level = NSFloatingWindowLevel;
    p.hidesOnDeactivate = NO;
    p.releasedWhenClosed = NO;
    p.animationBehavior = NSWindowAnimationBehaviorNone;
    return p;
}

static void drain(double seconds) {
    NSDate *until = [NSDate dateWithTimeIntervalSinceNow:seconds];
    NSEvent *event;
    while ((event = [NSApp nextEventMatchingMask:NSEventMaskAny untilDate:until inMode:NSDefaultRunLoopMode dequeue:YES])) [NSApp sendEvent:event];
}

// The order of `window` on the screen from the front, or -1, and its frame, both as macOS shows them.
static NSInteger depth(NSWindow *window, NSRect *frame) {
    NSArray *all = CFBridgingRelease(CGWindowListCopyWindowInfo(kCGWindowListOptionOnScreenOnly, kCGNullWindowID));
    CGFloat top = NSMaxY(NSScreen.screens[0].frame);
    for (NSUInteger i = 0; i < all.count; i++) {
        if ([all[i][(id)kCGWindowNumber] integerValue] != window.windowNumber) continue;
        CGRect r;
        CGRectMakeWithDictionaryRepresentation((CFDictionaryRef)all[i][(id)kCGWindowBounds], &r);
        if (frame) *frame = NSMakeRect(r.origin.x, top - CGRectGetMaxY(r), r.size.width, r.size.height);
        return i;
    }
    return -1;
}

// Both on the screen or neither, whenever anybody looks.
static BOOL together(NSWindow *panel) { return (depth(panel, NULL) >= 0) == (depth(muoiMask, NULL) >= 0); }

static BOOL near(CGFloat a, CGFloat b) { return fabs(a - b) < 0.01; }

static NSRect faceOnScreen(void) {
    NSRect f = muoiMaskDrawn.face;
    return NSMakeRect(NSMinX(muoiMask.frame) + f.origin.x, NSMaxY(muoiMask.frame) - CGRectGetMaxY(f), f.size.width, f.size.height);
}

#define HIT(at) [NSWindow windowNumberAtPoint:at belowWindowWithWindowNumber:0]

static void dress(int part, int w, int h, int solidFrom) {
    NSMutableData *px = [NSMutableData dataWithLength:4 * w * h];
    uint8_t *p = px.mutableBytes;
    for (int y = 0; y < h; y++) for (int x = solidFrom; x < w; x++) memset(p + 4 * (y * w + x), 255, 4);
    [MuoiMask dress:part pixels:px.bytes width:w height:h];
}

// Blood, Bone, Amber, Swamp and Vein in each of the three sizes, as `mask_seat` in src/panel/mask.blood gives them.
typedef struct { NSRect face, badge; CGFloat floor, words; } Seat;
static const Seat seats[] = {
    {{{-10, -5.5}, {58, 41.5}}, {{-10, 24.8}, {16, 16}}, 49, 56}, {{{-7.5, -9}, {53.5, 48}}, {{-7.5, 27.8}, {16, 16}}, 49, 56},
    {{{-15, -8}, {70, 50}}, {{-15, 28}, {20, 20}}, 50, 64}, {{{-11, -11}, {62.5, 56}}, {{-11, 30}, {20, 20}}, 50, 64},
    {{{-16.5, -10}, {79, 56.5}}, {{-16.5, 30}, {22, 22}}, 52, 72}, {{{-12.5, -14}, {71, 64}}, {{-12.5, 30}, {22, 22}}, 52, 72},
};

static void atTheEdges(void) {
    NSRect screen = NSMakeRect(0, 0, 1440, 875);
    for (size_t i = 0; i < sizeof seats / sizeof *seats; i++) {
        Seat s = seats[i];
        MuoiSeat want = { s.face, s.badge };
        NSRect free = NSMakeRect(300, 200, 720, 560);
        MuoiSeat same = MuoiFitMask(want, s.floor, free, screen);
        check(NSEqualRects(same.face, s.face) && NSEqualRects(same.badge, s.badge), @"away from the edges nothing changes");
        for (int x = -40; x <= 30; x++) for (int y = -40; y <= 30; y++) {
            // `x` and `y`: how far the launcher is from the left and the top edge. Below 0 it is half out, as while dragged.
            NSRect at = NSMakeRect(x, 875 - y - 560, 720, 560);
            MuoiSeat fit = MuoiFitMask(want, s.floor, at, screen);
            check(NSMinX(fit.face) >= MAX(NSMinX(s.face), MIN(0, -x)) - 0.01, @"not cut at the left");
            check(NSMinY(fit.face) >= MAX(NSMinY(s.face), MIN(0, -y)) - 0.01, @"not cut at the top");
            check(NSMaxX(fit.face) <= NSMaxX(s.face) + 0.01 && NSMaxX(fit.face) < s.words, @"clear of the words");
            check(NSMaxY(fit.face) <= MAX(NSMaxY(s.face), s.floor) + 0.01 && NSMaxY(fit.badge) <= MAX(NSMaxY(s.badge), s.floor) + 0.01, @"over the line");
            check(NSWidth(fit.face) >= NSWidth(s.face) * 0.7, @"still large");
            check(fabs(NSWidth(fit.face) / NSHeight(fit.face) - NSWidth(s.face) / NSHeight(s.face)) < 0.05, @"not stretched");
        }
    }
}

// How many Masks the app still holds, on the screen or not.
static NSUInteger masksHeld(void) {
    NSUInteger n = 0;
    @autoreleasepool { for (NSWindow *window in NSApp.windows) n += [window isKindOfClass:MuoiMask.class]; }
    return n;
}

static NSRect noteFaceOnScreen(void) {
    MuoiOneMask *m = &muoiMasks[1];
    return NSMakeRect(NSMinX(m->window.frame) + m->drawn.face.origin.x, NSMaxY(m->window.frame) - CGRectGetMaxY(m->drawn.face), m->drawn.face.size.width, m->drawn.face.size.height);
}

// The Mask of the note that floats, together with that of the launcher.
static void besideNote(UiPanel *launcher, Seat s) {
    NSRect screen = NSScreen.screens[0].visibleFrame;
    NSRect home = NSMakeRect(NSMidX(screen) - 380, NSMidY(screen) - 80, 220, 170);
    UiPanel *old = panel(@"Muỗi note", home), *note = panel(@"Muỗi note", home);
    note.backgroundColor = NSColor.blackColor;
    [launcher orderFrontRegardless];
    [note orderFrontRegardless];
    [MuoiMask pressAt:NSMakePoint(35, 30) floor:s.floor compact:NO catches:NO];
    [MuoiMask seatFace:s.face badge:s.badge];
    [MuoiNoteMask pressAt:NSZeroPoint floor:43 compact:NO catches:NO];
    [MuoiNoteMask seatFace:s.face badge:NSZeroRect];
    NSMutableData *px = [NSMutableData dataWithLength:4 * 140 * 100];
    memset(px.mutableBytes, 255, px.length);
    [MuoiNoteMask dress:0 pixels:px.bytes width:140 height:100];
    dress(0, 140, 100, 70);
    NSWindow *mask = muoiMasks[1].window;
    check(mask.parentWindow == note && !old.childWindows.count && muoiMask.parentWindow == launcher && mask != muoiMask, @"one for each, over the note that shows");
    drain(0.15);
    check(depth(mask, NULL) >= 0 && depth(mask, NULL) < depth(note, NULL), @"in front of the note");
    check(mask.level == note.level && (mask.collectionBehavior & note.collectionBehavior) == note.collectionBehavior, @"on the same Spaces");
    NSRect face = noteFaceOnScreen();
    NSPoint corner = NSMakePoint(NSMinX(note.frame) + 4, NSMaxY(note.frame) - 4);
    check(NSPointInRect(corner, face) && HIT(corner) == note.windowNumber && HIT(NSMakePoint(NSMinX(face) + 3, NSMaxY(face) - 3)) != mask.windowNumber, @"the corner that resizes the note takes its own click");
    check(mask.ignoresMouseEvents && !mask.canBecomeKeyWindow, @"never takes a click or the keyboard");
    NSUInteger work = muoiMaskWork;
    for (int i = 0; i <= 20; i++) {
        [note setFrameOrigin:NSMakePoint(home.origin.x + 2 * i, home.origin.y - 2 * i)];
        check(near(NSMinX(noteFaceOnScreen()), NSMinX(note.frame) + NSMinX(s.face)) && near(NSMaxY(noteFaceOnScreen()), NSMaxY(note.frame) - NSMinY(s.face)), @"stays at the corner of the note in a drag");
    }
    check(muoiMaskWork == work, @"a drag of the note costs nothing here");
    for (int i = 0; i < 20; i++) {
        [note setFrame:NSMakeRect(home.origin.x - i, home.origin.y, 220 + i, 170 + i) display:NO];
        check(near(NSMinX(noteFaceOnScreen()), NSMinX(note.frame) + NSMinX(s.face)) && near(NSMaxY(noteFaceOnScreen()), NSMaxY(note.frame) - NSMinY(s.face)), @"and while its top left corner is dragged");
    }
    [note setFrameOrigin:NSMakePoint(NSMinX(screen), NSMaxY(screen) - NSHeight(note.frame))];
    check(NSContainsRect(NSInsetRect(screen, -0.01, -0.01), noteFaceOnScreen()) && NSEqualSizes(MuoiNoteMask.faceSize, noteFaceOnScreen().size) && NSEqualSizes(MuoiMask.faceSize, s.face.size), @"whole at the corner of the screen, and only that one gets smaller");
    [note setFrame:home display:NO];
    for (int i = 0; i < 20; i++) {
        [note orderOut:nil];
        check(!mask.visible && muoiMask.visible, @"goes with the note, and the launcher keeps its own");
        [note orderFrontRegardless];
        check(mask.visible, @"comes back with the note");
        [launcher orderOut:nil];
        check(mask.visible && !muoiMask.visible, @"stays when the launcher goes");
        [launcher orderFrontRegardless];
    }
    [MuoiMask closeMask];
    check(!muoiMask && mask.visible && muoiMasks[1].face, @"closing one leaves the other");
    // The app closes the note 10 seconds after it was hidden.
    [note orderOut:nil];
    __weak NSWindow *gone = mask;
    mask = nil;
    @autoreleasepool { [MuoiNoteMask closeMask]; [note close]; drain(0.05); }
    check(!muoiMasks[1].window && !muoiMasks[1].face && !gone.visible && note.childWindows.count == 0, @"nothing of it stays");
    [old close];
    [launcher orderOut:nil];
}

int main(void) {
    @autoreleasepool {
        atTheEdges();
        [NSApplication sharedApplication];
        [NSApp setActivationPolicy:NSApplicationActivationPolicyAccessory];
        [NSApp finishLaunching];
        if (NSScreen.screens.count == 0) { puts("PASS: places at the edges. No screen here, so nothing asked macOS"); return 0; }

        NSRect screen = NSScreen.screens[0].visibleFrame;
        NSRect home = NSMakeRect(NSMidX(screen) - 120, NSMidY(screen) - 80, 240, 160);
        UiPanel *launcher = panel(@"Muỗi", home);
        launcher.backgroundColor = NSColor.blackColor;
        Seat s = seats[2];
        [MuoiMask pressAt:NSMakePoint(35, 30) floor:s.floor compact:NO catches:NO];
        [MuoiMask seatFace:s.face badge:s.badge];
        dress(0, 140, 100, 70);
        check(muoiMask.parentWindow == launcher && !muoiMask.visible, @"waits hidden with the launcher");
        check(NSEqualSizes(MuoiMask.faceSize, s.face.size), @"tells its size");

        // It shows and hides with the launcher, also many times in a row, and at no moment alone.
        [launcher orderFrontRegardless];
        check(launcher.visible && muoiMask.visible, @"one order shows both");
        for (int i = 0; i < 20; i++) { check(together(launcher), @"comes with the launcher"); usleep(2000); }
        drain(0.1);
        NSInteger front = depth(muoiMask, NULL), back = depth(launcher, NULL);
        check(front >= 0 && front < back, @"in front of the launcher");
        for (int i = 0; i < 30; i++) {
            [launcher orderOut:nil];
            if (i % 3) drain(0.004);
            check(!muoiMask.visible && together(launcher), @"goes with the launcher");
            [launcher orderFrontRegardless];
            if (i % 2) drain(0.004);
            check(muoiMask.visible && together(launcher), @"comes back with it");
        }
        drain(0.1);

        // Drag: macOS moves the child, and this code has nothing left to do.
        NSUInteger work = muoiMaskWork;
        for (int i = 0; i <= 40; i++) {
            [launcher setFrameOrigin:NSMakePoint(home.origin.x + 3 * i, home.origin.y - 2 * i)];
            check(near(NSMinX(faceOnScreen()), NSMinX(launcher.frame) - 15) && near(NSMaxY(faceOnScreen()), NSMaxY(launcher.frame) + 8), @"stays at the corner in a drag");
            if (i % 4) continue;
            [CATransaction flush];
            NSRect a, b;
            if (depth(launcher, &a) >= 0 && depth(muoiMask, &b) >= 0)
                check(near(NSMinX(a) - NSMinX(b), NSMinX(launcher.frame) - NSMinX(muoiMask.frame)) && near(NSMaxY(b) - NSMaxY(a), NSMaxY(muoiMask.frame) - NSMaxY(launcher.frame)), @"no lag on the screen");
        }
        check(muoiMaskWork == work, @"a drag costs nothing here");
        // Another size: the compact bar opens downwards, and a corner is dragged.
        for (int i = 0; i < 20; i++) {
            NSRect f = launcher.frame;
            CGFloat h = i % 2 ? 160 : 61;
            [launcher setFrame:NSMakeRect(home.origin.x - i, NSMaxY(f) - h + i, 240 + i, h) display:NO];
            check(near(NSMinX(faceOnScreen()), NSMinX(launcher.frame) - 15) && near(NSMaxY(faceOnScreen()), NSMaxY(launcher.frame) + 8), @"stays at the corner in another size");
        }
        [launcher setFrame:home display:NO];
        drain(0.1);

        // At rest nothing works.
        work = muoiMaskWork;
        for (int i = 0; i < 20; i++) { [MuoiMask moveFace:NSZeroPoint badge:NSZeroPoint]; MuoiSyncMask(launcher); drain(0.005); }
        check(muoiMaskWork == work, @"nothing is drawn at rest");

        // The corner of the screen: whole, and the launcher stays.
        [launcher setFrameOrigin:NSMakePoint(NSMinX(screen), NSMaxY(screen) - 160)];
        check(NSEqualPoints(launcher.frame.origin, NSMakePoint(NSMinX(screen), NSMaxY(screen) - 160)), @"the launcher keeps its place");
        check(NSContainsRect(NSInsetRect(screen, -0.01, -0.01), faceOnScreen()), @"whole at the corner of the screen");
        check(NSWidth(faceOnScreen()) < 70 && NSEqualSizes(MuoiMask.faceSize, faceOnScreen().size), @"smaller there, and says so");
        [MuoiMask moveFace:NSMakePoint(0, -5) badge:NSMakePoint(0, -5)];
        check(NSContainsRect(NSInsetRect(screen, -0.01, -0.01), faceOnScreen()), @"also whole in its hop");
        [MuoiMask moveFace:NSZeroPoint badge:NSZeroPoint];
        [launcher setFrame:home display:NO];
        drain(0.2);

        // Clicks. The left half of the picture is clear.
        launcher.left = 0;
        NSRect face = faceOnScreen();
        NSPoint clear = NSMakePoint(NSMinX(face) + 8, NSMidY(face)), solid = NSMakePoint(NSMinX(face) + 60, NSMidY(face));
        NSPoint out = NSMakePoint(NSMinX(face) + 60, NSMaxY(face) - 3);
        check(HIT(clear) != muoiMask.windowNumber && HIT(solid) == launcher.windowNumber && HIT(out) != muoiMask.windowNumber, @"without a badge every click goes through");
        for (int turn = 0; turn < 3; turn++) {
            [MuoiMask pressAt:NSMakePoint(35, 30) floor:s.floor compact:NO catches:YES];
            check(muoiMask.visible && muoiMask.parentWindow == launcher && launcher.childWindows.count == 1, @"one Mask, still there");
            drain(0.15);
            check(HIT(solid) == muoiMask.windowNumber && HIT(out) == muoiMask.windowNumber, @"with a badge the picture takes the click");
            check(HIT(clear) != muoiMask.windowNumber, @"and what is clear still does not");
            [MuoiMask pressAt:NSMakePoint(35, 30) floor:s.floor compact:NO catches:NO];
            drain(0.15);
            check(HIT(solid) == launcher.windowNumber && HIT(out) != muoiMask.windowNumber, @"and not after the badge went");
        }
        [MuoiMask pressAt:NSMakePoint(35, 30) floor:s.floor compact:NO catches:YES];
        for (int k = 0; k < 2; k++) {
            NSPoint at = NSMakePoint(k ? 500 : 50, 30);
            for (NSNumber *type in @[@(NSEventTypeLeftMouseDown), @(NSEventTypeLeftMouseUp)]) {
                NSEvent *e = [NSEvent mouseEventWithType:type.integerValue location:at modifierFlags:0 timestamp:0 windowNumber:muoiMask.windowNumber context:nil eventNumber:0 clickCount:1 pressure:1];
                if (type.integerValue == NSEventTypeLeftMouseDown) [muoiMask.contentView mouseDown:e]; else [muoiMask.contentView mouseUp:e];
                NSEvent *got = [NSApp nextEventMatchingMask:NSEventMaskLeftMouseDown | NSEventMaskLeftMouseUp untilDate:[NSDate dateWithTimeIntervalSinceNow:1] inMode:NSDefaultRunLoopMode dequeue:YES];
                check(got.window == launcher && got.type == type.integerValue, @"the launcher gets the click");
                NSPoint to = got.locationInWindow;
                check(k ? to.x < 0 && to.y < 0 : near(to.x, 35) && near(to.y, 130), @"at its own place for it");
            }
        }

        // The edges of the launcher under it: the launcher hears the click, the drag and its end where they are. What is
        // outside is the badge, and so is the top edge of the compact bar, which gives no other size.
        struct { NSPoint at; BOOL compact, edge; NSString *what; } edges[] = {
            { { 2, 157 }, NO, YES, @"the corner" }, { { 2, 120 }, NO, YES, @"the left edge" }, { { 40, 156 }, NO, YES, @"the top edge" },
            { { 2, 120 }, YES, YES, @"the left edge of the compact bar" }, { { 40, 156 }, YES, NO, @"the top of the compact bar" },
            { { -4, 120 }, NO, NO, @"left of the launcher" }, { { 40, 163 }, NO, NO, @"above the launcher" }, { { 12, 140 }, NO, NO, @"inside" },
        };
        for (size_t i = 0; i < sizeof edges / sizeof *edges; i++) {
            [MuoiMask pressAt:NSMakePoint(35, 30) floor:s.floor compact:edges[i].compact catches:YES];
            NSPoint moved = NSMakePoint(-60, 210);
            for (NSNumber *type in @[@(NSEventTypeLeftMouseDown), @(NSEventTypeLeftMouseDragged), @(NSEventTypeLeftMouseUp)]) {
                BOOL down = type.integerValue == NSEventTypeLeftMouseDown, drag = type.integerValue == NSEventTypeLeftMouseDragged;
                NSPoint real = down ? edges[i].at : moved, want = edges[i].edge ? real : down ? NSMakePoint(35, 130) : NSMakePoint(-1, -1);
                NSPoint at = [muoiMask convertPointFromScreen:[launcher convertPointToScreen:real]];
                NSEvent *e = [NSEvent mouseEventWithType:type.integerValue location:at modifierFlags:0 timestamp:0 windowNumber:muoiMask.windowNumber context:nil eventNumber:0 clickCount:1 pressure:1];
                if (down) [muoiMask.contentView mouseDown:e]; else if (drag) [muoiMask.contentView mouseDragged:e]; else [muoiMask.contentView mouseUp:e];
                BOOL silent = drag && !edges[i].edge;
                NSEvent *got = [NSApp nextEventMatchingMask:NSEventMaskLeftMouseDown | NSEventMaskLeftMouseDragged | NSEventMaskLeftMouseUp untilDate:[NSDate dateWithTimeIntervalSinceNow:silent ? 0.05 : 1] inMode:NSDefaultRunLoopMode dequeue:YES];
                check(silent ? !got : got.window == launcher && got.type == type.integerValue && near(got.locationInWindow.x, want.x) && near(got.locationInWindow.y, want.y), edges[i].what);
            }
        }

        // The keyboard and VoiceOver.
        check(!muoiMask.canBecomeKeyWindow && !muoiMask.canBecomeMainWindow && launcher.left == 0, @"never takes the keyboard");
        BOOL active = NSApp.active;
        NSWindow *key = NSApp.keyWindow;
        [muoiMask makeKeyWindow];
        check(!muoiMask.keyWindow && NSApp.active == active && NSApp.keyWindow == key && launcher.left == 0, @"not even when asked");
        check(!muoiMask.accessibilityElement && !muoiMask.contentView.accessibilityElement, @"not a thing to read");
        check((muoiMask.collectionBehavior & NSWindowCollectionBehaviorIgnoresCycle) != 0, @"not in the cycle of windows");

        // What opens later, such as the guides, the intro, a note or a dialog, lies over both.
        UiPanel *guides = panel(@"guides", NSInsetRect(home, -30, -30));
        guides.backgroundColor = NSColor.clearColor;
        [guides orderFrontRegardless];
        drain(0.1);
        check(depth(guides, NULL) < depth(muoiMask, NULL) && depth(muoiMask, NULL) < depth(launcher, NULL), @"under a window that opens later");
        [MuoiMask pressAt:NSMakePoint(35, 30) floor:s.floor compact:NO catches:NO];
        drain(0.1);
        check(depth(guides, NULL) < depth(muoiMask, NULL) && depth(muoiMask, NULL) < depth(launcher, NULL), @"also when the badge goes meanwhile");
        [guides orderOut:nil];
        // The glow stays under the launcher.
        [MuoiSplitGlow setFloat:0xff0000 forKey:@"accent"];
        drain(0.1);
        check(depth(muoiMask, NULL) < depth(launcher, NULL) && depth(launcher, NULL) < depth(muoiGlow, NULL), @"Mask, launcher, glow");
        [launcher orderOut:nil];
        [launcher orderFrontRegardless];
        drain(0.1);
        check(depth(muoiMask, NULL) < depth(launcher, NULL) && depth(launcher, NULL) < depth(muoiGlow, NULL), @"in the same order the next time");

        // The pictures go, and the empty window takes nothing.
        [launcher orderOut:nil];
        drain(0.05);
        dress(0, 0, 0, 0);
        dress(1, 0, 0, 0);
        check(!muoiMaskFace && !muoiMaskBadge, @"no picture stays");

        // Another place for the mascot takes the window away, also while the launcher shows, and the corner brings it back.
        for (int i = 0; i < 6; i++) {
            BOOL shows = i % 2, catches = i > 2;
            [launcher orderFrontRegardless];
            [MuoiMask pressAt:NSMakePoint(35, 30) floor:s.floor compact:NO catches:catches];
            [MuoiMask seatFace:s.face badge:s.badge];
            dress(0, 140, 100, 70);
            check(muoiMask.visible && muoiMask.parentWindow == launcher && muoiMask.ignoresMouseEvents == !catches && muoiMaskFace, @"comes with the corner");
            if (!shows) [launcher orderOut:nil];
            NSInteger number = muoiMask.windowNumber;
            __weak NSPanel *gone = muoiMask;
            @autoreleasepool { [MuoiMask closeMask]; drain(0.05); }
            check(!muoiMask && !muoiMaskFace && !muoiMaskBadge && launcher.childWindows.count == (muoiGlow.parentWindow == launcher), @"nothing of it stays");
            check(!gone || !gone.visible, @"not on the screen");
            check(launcher.visible == shows && number > 0, @"the launcher stays as it was");
            [MuoiMask closeMask];
        }
        // Each turn of the click makes a new window. However fast they come, the old one is gone.
        [launcher orderFrontRegardless];
        NSUInteger held = masksHeld();
        for (int i = 0; i < 200; i++) {
            @autoreleasepool {
                BOOL corner = i % 7 != 6;
                if (!corner) [MuoiMask closeMask];
                else {
                    [MuoiMask pressAt:NSMakePoint(35, 30) floor:s.floor compact:NO catches:i % 2];
                    [MuoiMask seatFace:s.face badge:s.badge];
                }
                if (i % 5 == 0) drain(0.005);
                NSUInteger seen = 0;
                for (NSWindow *child in launcher.childWindows) seen += [child isKindOfClass:MuoiMask.class];
                check(seen == corner && (muoiMask != nil) == corner, @"one Mask on the corner and none away from it");
            }
        }
        @autoreleasepool { [MuoiMask closeMask]; drain(0.05); }
        check(masksHeld() <= held, @"no old Mask stays in the app");
        besideNote(launcher, s);
        puts("PASS: one order for both, rapid open and close, drag, sizes, edges, clicks, keyboard, layers, rest, pictures, no window without it, and one for the note");
    }
}
