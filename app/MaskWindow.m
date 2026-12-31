// The Mask of the mascot lies over the corner of the launcher or of the floating note, in a window that is a child of it,
// so macOS shows, hides, moves and orders the two as one. The app gives the pictures and their places, and nothing here
// draws at rest. Below, `panel` is the window under the Mask.
#import <Cocoa/Cocoa.h>

// Places count from the top left corner of the panel, downwards. `floor`: the line under the search bar.
typedef struct { NSRect face, badge; } MuoiSeat;
typedef struct { MuoiSeat seat; NSPoint face_by, badge_by, press; CGFloat floor; BOOL compact, catches; } MuoiMaskPlace;

// Room for the hop and the shake.
static const CGFloat MuoiMaskRoom = 6;
// `begin_resize` in src/panel/resize.blood takes a click this near to an edge.
static const CGFloat MuoiEdge = 7;
// `drawn`: where the two pictures are in the window, from its top left corner.
typedef struct { NSPanel *window; __weak NSWindow *owner; NSImage *face, *badge; MuoiSeat drawn; MuoiMaskPlace place; NSSize size; } MuoiOneMask;
// The launcher's, and the note's.
static MuoiOneMask muoiMasks[2];
#ifdef MUOI_MASK_TEST
static NSUInteger muoiMaskWork;
#define MUOI_MASK_WORKED() ++muoiMaskWork
#else
#define MUOI_MASK_WORKED()
#endif

static CGFloat MuoiHalf(CGFloat v) { return floor(v * 2 + 0.5) / 2; }

// At the edge of a screen the Mask stays on it: it moves inside and gets smaller, so that it reaches neither the words
// beside it nor the list under it. The launcher stays where it is.
static MuoiSeat MuoiFitMask(MuoiSeat want, CGFloat floor, NSRect panel, NSRect screen) {
    NSRect f = want.face, b = want.badge;
    CGFloat left = MAX(NSMinX(f), MIN(0, NSMinX(screen) - NSMinX(panel)));
    CGFloat top = MAX(NSMinY(f), MIN(0, NSMaxY(panel) - NSMaxY(screen)));
    if (left <= NSMinX(f) && top <= NSMinY(f)) return want;
    CGFloat bottom = MAX(NSMaxY(f), MIN(floor, top + NSHeight(f)));
    CGFloat k = MIN(1, MIN((NSMaxX(f) - left) / NSWidth(f), (bottom - top) / NSHeight(f)));
    CGFloat w = MuoiHalf(NSWidth(f) * k), h = MuoiHalf(NSHeight(f) * k);
    NSRect face = NSMakeRect(NSMaxX(f) - w, MAX(top, MIN(MuoiHalf(NSMidY(f) - h / 2), bottom - h)), w, h);
    NSRect badge = NSOffsetRect(b, NSMinX(face) - NSMinX(f), NSMaxY(face) - NSMaxY(f));
    badge.origin.y = MIN(badge.origin.y, floor - NSHeight(b));
    return (MuoiSeat){ face, badge };
}

static NSRect MuoiScreenOf(NSRect panel) {
    NSPoint middle = NSMakePoint(NSMidX(panel), NSMidY(panel));
    for (NSScreen *screen in NSScreen.screens) if (NSPointInRect(middle, screen.frame)) return screen.visibleFrame;
    return NSScreen.screens.count ? NSScreen.screens[0].visibleFrame : NSInsetRect(panel, -100, -100);
}

static void MuoiPlaceMask(MuoiOneMask *mask, NSWindow *panel) {
    MuoiMaskPlace p = mask->place;
    if (NSIsEmptyRect(p.seat.face)) return;
    NSRect screen = MuoiScreenOf(panel.frame);
    MuoiSeat seat = MuoiFitMask(p.seat, p.floor, panel.frame, screen);
    mask->size = seat.face.size;
    // Whole points, because macOS puts a window on nothing else.
    NSRect room = NSIntegralRect(NSInsetRect(NSUnionRect(seat.face, seat.badge), -MuoiMaskRoom, -MuoiMaskRoom));
    NSRect frame = NSMakeRect(NSMinX(panel.frame) + NSMinX(room), NSMaxY(panel.frame) - NSMaxY(room), NSWidth(room), NSHeight(room));
    CGFloat roof = MIN(NSMinY(seat.face), NSMaxY(panel.frame) - NSMaxY(screen));
    NSRect face = NSOffsetRect(seat.face, p.face_by.x, p.face_by.y);
    face.origin.y = MAX(face.origin.y, roof);
    if (!NSEqualRects(frame, mask->window.frame)) {
        [mask->window setFrame:frame display:NO];
        MUOI_MASK_WORKED();
    }
    MuoiSeat drawn = { NSOffsetRect(face, -NSMinX(room), -NSMinY(room)), NSOffsetRect(seat.badge, p.badge_by.x - NSMinX(room), p.badge_by.y - NSMinY(room)) };
    if (!NSEqualRects(drawn.face, mask->drawn.face) || !NSEqualRects(drawn.badge, mask->drawn.badge)) {
        mask->drawn = drawn;
        mask->window.contentView.needsDisplay = YES;
    }
    if (!mask->window.parentWindow) [panel addChildWindow:mask->window ordered:NSWindowAbove];
}

static void MuoiSyncMask(NSWindow *panel) {
    for (int i = 0; i < 2; i++) if (muoiMasks[i].window && muoiMasks[i].owner == panel) MuoiPlaceMask(&muoiMasks[i], panel);
}

@interface MuoiMask : NSPanel
+ (MuoiOneMask *)mine;
@end

// Over the note that floats. It never takes a click.
@interface MuoiNoteMask : MuoiMask
@end

@interface MuoiMaskView : NSView
@end
@implementation MuoiMaskView {
    BOOL _edge;
}
- (BOOL)isFlipped { return YES; }
- (BOOL)isOpaque { return NO; }
// A click goes through where this leaves the window clear. A layer with a picture would take it on its whole rectangle.
- (void)drawRect:(NSRect)dirty {
    MUOI_MASK_WORKED();
    MuoiOneMask *mask = [self.window.class mine];
    NSDictionary *smooth = @{ NSImageHintInterpolation: @(NSImageInterpolationHigh) };
    [mask->face drawInRect:mask->drawn.face fromRect:NSZeroRect operation:NSCompositingOperationSourceOver fraction:1 respectFlipped:YES hints:smooth];
    [mask->badge drawInRect:mask->drawn.badge fromRect:NSZeroRect operation:NSCompositingOperationSourceOver fraction:1 respectFlipped:YES hints:smooth];
}
- (BOOL)acceptsFirstMouse:(NSEvent *)event { return YES; }
- (BOOL)isAccessibilityElement { return NO; }

// The panel hears the click at its own place for it. One that ends outside ends outside there too. Its edges stay
// edges: a click there keeps its own place, so that a drag gives the launcher another size. Outside it is the badge.
- (void)pass:(NSEvent *)event {
    MuoiMaskPlace place = [self.window.class mine]->place;
    NSWindow *panel = [self.window.class mine]->owner;
    if (!panel) return;
    NSPoint own = [panel convertPointFromScreen:[self.window convertPointToScreen:event.locationInWindow]];
    CGFloat down = NSHeight(panel.frame) - own.y;
    if (event.type == NSEventTypeLeftMouseDown)
        _edge = own.x >= 0 && down >= 0 && (own.x <= MuoiEdge || (!place.compact && down <= MuoiEdge));
    BOOL inside = _edge || NSPointInRect(event.locationInWindow, self.bounds);
    NSPoint at = _edge ? own : NSMakePoint(place.press.x, NSHeight(panel.frame) - place.press.y);
    NSEvent *passed = [NSEvent mouseEventWithType:event.type location:inside ? at : NSMakePoint(-1, -1)
        modifierFlags:event.modifierFlags timestamp:event.timestamp windowNumber:panel.windowNumber context:nil
        eventNumber:event.eventNumber clickCount:event.clickCount pressure:event.pressure];
    if (passed) [NSApp postEvent:passed atStart:NO];
}
- (void)mouseDown:(NSEvent *)event { [self pass:event]; }
- (void)mouseDragged:(NSEvent *)event { if (_edge) [self pass:event]; }
- (void)mouseUp:(NSEvent *)event { [self pass:event]; }
@end

@implementation MuoiMask

+ (MuoiOneMask *)mine { return &muoiMasks[0]; }
+ (NSString *)over { return @"Muỗi"; }
- (BOOL)canBecomeKeyWindow { return NO; }
- (BOOL)canBecomeMainWindow { return NO; }
- (BOOL)isAccessibilityElement { return NO; }
- (NSRect)constrainFrameRect:(NSRect)rect toScreen:(NSScreen *)screen { return rect; }

// macOS lets a click through where a window is clear, until `ignoresMouseEvents` is set once, also to NO. So a Mask that
// takes clicks is a new window that never sets it.
+ (void)openOver:(NSWindow *)panel catches:(BOOL)catches {
    MuoiOneMask *mine = [self mine];
    NSPanel *mask = [[self alloc] initWithContentRect:mine->window ? mine->window.frame : NSMakeRect(NSMinX(panel.frame), NSMaxY(panel.frame), 1, 1)
                                            styleMask:NSWindowStyleMaskBorderless | NSWindowStyleMaskNonactivatingPanel
                                              backing:NSBackingStoreBuffered defer:NO];
    mask.opaque = NO;
    mask.backgroundColor = NSColor.clearColor;
    mask.hasShadow = NO;
    mask.hidesOnDeactivate = NO;
    mask.releasedWhenClosed = NO;
    mask.excludedFromWindowsMenu = YES;
    mask.animationBehavior = NSWindowAnimationBehaviorNone;
    mask.collectionBehavior = panel.collectionBehavior | NSWindowCollectionBehaviorIgnoresCycle;
    mask.level = panel.level;
    if (!catches) mask.ignoresMouseEvents = YES;
    mask.contentView = [[MuoiMaskView alloc] initWithFrame:mask.contentView.bounds];
    NSPanel *old = mine->window;
    mine->window = mask;
    mine->owner = panel;
    MUOI_MASK_WORKED();
    [panel addChildWindow:mask ordered:NSWindowAbove];
    [old.parentWindow removeChildWindow:old];
    [old orderOut:nil];
}

// The place at rest. An empty `face` leaves the Mask where it was.
+ (void)seatFace:(NSRect)face badge:(NSRect)badge {
    MuoiOneMask *mine = [self mine];
    mine->place.seat = (MuoiSeat){ face, badge };
    if (!mine->window) {
        NSWindow *panel = nil;
        // One that was closed a moment ago can still be here.
        for (NSWindow *window in NSApp.windows)
            if ([window isKindOfClass:UiPanel.class] && [window.title isEqualToString:[self over]] && (!panel || window.visible)) panel = window;
        if (panel) [self openOver:panel catches:mine->place.catches];
    }
    MuoiSyncMask(mine->owner);
}

// Where a click goes in the panel, and whether the Mask takes one.
+ (void)pressAt:(NSPoint)press floor:(double)floor compact:(BOOL)compact catches:(BOOL)catches {
    MuoiOneMask *mine = [self mine];
    NSWindow *panel = mine->owner;
    BOOL turned = catches != mine->place.catches;
    mine->place.press = press;
    mine->place.floor = floor;
    mine->place.compact = compact;
    mine->place.catches = catches;
    if (turned && panel) [self openOver:panel catches:catches];
    MuoiSyncMask(panel);
}

// How far each is from its place, while it moves.
+ (void)moveFace:(NSPoint)face badge:(NSPoint)badge {
    MuoiOneMask *mine = [self mine];
    mine->place.face_by = face;
    mine->place.badge_by = badge;
    MuoiSyncMask(mine->owner);
}

// Straight alpha, top row first, as the app draws its pictures. No bytes let the picture go.
+ (void)dress:(int64_t)part pixels:(const uint8_t *)pixels width:(int64_t)width height:(int64_t)height {
    NSImage *image = nil;
    if (width > 0 && height > 0) {
        NSData *copy = [NSData dataWithBytes:pixels length:4 * width * height];
        CGDataProviderRef from = CGDataProviderCreateWithCFData((__bridge CFDataRef)copy);
        CGColorSpaceRef space = CGColorSpaceCreateWithName(kCGColorSpaceSRGB);
        CGImageRef made = CGImageCreate(width, height, 8, 32, 4 * width, space, (CGBitmapInfo)kCGImageAlphaLast, from, NULL, true, kCGRenderingIntentDefault);
        CGColorSpaceRelease(space);
        CGDataProviderRelease(from);
        if (made) image = [[NSImage alloc] initWithCGImage:made size:NSMakeSize(width / 2.0, height / 2.0)];
        CGImageRelease(made);
    }
    MuoiOneMask *mine = [self mine];
    if (part) mine->badge = image; else mine->face = image;
    mine->window.contentView.needsDisplay = YES;
}

// The mascot went somewhere else, so no window, no picture and no click of it stays.
+ (void)closeMask {
    MuoiOneMask *mine = [self mine];
    [mine->window.parentWindow removeChildWindow:mine->window];
    [mine->window orderOut:nil];
    *mine = (MuoiOneMask){ 0 };
}

// The size that fits on the screen, in points, so that the app can draw exactly that.
+ (NSSize)faceSize { return [self mine]->size; }
@end

@implementation MuoiNoteMask
+ (MuoiOneMask *)mine { return &muoiMasks[1]; }
+ (NSString *)over { return @"Muỗi note"; }
@end
