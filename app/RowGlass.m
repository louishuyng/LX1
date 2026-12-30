// The selected row is a glass of macOS that lies under the words. The app cuts a hole with round corners into what it
// draws, and each frame finds those holes and puts a glass there. The glass of the window is cut too, so that the row
// shows the frost under it. Below macOS 26 the app cuts no hole.
#include "../ui_clips.h"

enum { MuoiMostRows = 4 };
// Every other hole the app cuts is as large as its window and has corners of 4 points or none.
static const float MuoiRowCorner = 6;

typedef struct { CGRect row, clip; CGFloat radius; } MuoiRow;

@interface MuoiRowGlass : NSView {
@public
    MuoiRow shown[MuoiMostRows];
    uint32_t count;
    BOOL light, cut, bare;
    CGSize room;
}
@end
@implementation MuoiRowGlass
- (BOOL)isFlipped { return YES; }
- (NSView *)hitTest:(NSPoint)point { return nil; }
@end

// Holds the window's glass, so that a mask can cut it.
@interface MuoiPane : NSView
@end
@implementation MuoiPane
- (BOOL)isFlipped { return YES; }
@end

static CGRect MuoiRect(blood_f32x4 r, CGFloat k) { return CGRectMake(r[0] * k, r[1] * k, r[2] * k, r[3] * k); }

static uint32_t MuoiFindRows(const QuadInst *quads, uint32_t qn, const ClipRect *clips, uint32_t cn, CGFloat k, MuoiRow *out) {
    uint32_t n = 0;
    for (uint32_t i = 0; i < qn && n < MuoiMostRows; i++) {
        const QuadInst *q = &quads[i];
        if (q->kind != 1u || q->radii[0] <= MuoiRowCorner) continue;
        uint32_t slot = q->flags >> 16;
        BOOL indexed = (q->flags & UI_FLAG_CLIP_INDEX) && slot < cn;
        CGRect row = MuoiRect(q->rect, k), clip = MuoiRect(indexed ? clips[slot].rect : q->clip, k);
        // All zeros is a quad that nothing cuts.
        clip = CGRectEqualToRect(clip, CGRectZero) ? row : CGRectIntersection(row, clip);
        if (CGRectIsEmpty(clip)) continue;
        out[n++] = (MuoiRow){ row, clip, q->radii[0] * k };
    }
    return n;
}

static void MuoiCutPane(MacShell *s, MuoiRowGlass *rows) {
    NSView *glass = s->glass_view;
    if (!glass) return;
    NSView *pane = glass.superview;
    if (![pane isKindOfClass:MuoiPane.class]) {
        NSView *root = pane;
        pane = [[MuoiPane alloc] initWithFrame:root.bounds];
        pane.autoresizingMask = NSViewWidthSizable | NSViewHeightSizable;
        pane.wantsLayer = YES;
        [root addSubview:pane positioned:NSWindowBelow relativeTo:glass];
        [pane addSubview:glass];
    }
    if (rows->count == 0) { pane.layer.mask = nil; return; }
    CGMutablePathRef path = CGPathCreateMutable();
    CGPathAddRect(path, NULL, pane.bounds);
    for (uint32_t i = 0; i < rows->count; i++) {
        MuoiRow r = rows->shown[i];
        // Only the end of a list cuts a row, and there a straight edge is right.
        CGRect hole = CGRectIntersection(r.row, r.clip);
        CGFloat radius = MIN(r.radius, MIN(hole.size.width, hole.size.height) / 2);
        CGPathAddRoundedRect(path, NULL, hole, radius, radius);
    }
    CAShapeLayer *mask = (CAShapeLayer *)pane.layer.mask;
    if (!mask) {
        mask = [CAShapeLayer layer];
        mask.fillRule = kCAFillRuleEvenOdd;
        pane.layer.mask = mask;
    }
    mask.frame = pane.bounds;
    mask.path = path;
    CGPathRelease(path);
}

// True when a glass moved, so that this frame and the glass reach the screen together.
static BOOL MuoiPlaceRows(MacShell *s, const QuadInst *quads, uint32_t qn, const ClipRect *clips, uint32_t cn) {
    if (s->headless || !s->window || !s->metal_view) return NO;
    Class glass_class = NSClassFromString(@"NSGlassEffectView");
    NSView *root = s->window.contentView;
    if (!glass_class || !root) return NO;
    MuoiRow found[MuoiMostRows];
    memset(found, 0, sizeof found);
    uint32_t n = MuoiFindRows(quads, qn, clips, cn, s->ui_scale > 0 ? s->ui_scale : 1, found);
    MuoiRowGlass *rows = nil;
    for (NSView *view in root.subviews) if ([view isKindOfClass:MuoiRowGlass.class]) rows = (MuoiRowGlass *)view;
    if (!rows && n == 0) return NO;
    // The host shows the backing again whenever it changes the window's glass.
    if (n > 0 && s->content_bg && !s->content_bg.hidden) s->content_bg.hidden = YES;
    if (n > 0 && s->window.opaque) {
        s->window.opaque = NO;
        s->window.backgroundColor = NSColor.clearColor;
    }
    BOOL light = s->glass.appearance == GlassAppearance_Light || s->theme_light;
    BOOL cut = s->glass_view != nil && [s->glass_view.superview isKindOfClass:MuoiPane.class];
    // A window without frost, such as Settings, gets some under each row: glass this small hardly blurs.
    BOOL bare = !s->frost_view || s->frost_view.hidden;
    if (rows && rows->count == n && rows->light == light && rows->bare == bare && rows->cut == cut && (cut || !s->glass_view) &&
        CGSizeEqualToSize(rows->room, root.bounds.size) && memcmp(rows->shown, found, sizeof found) == 0) return NO;

    [CATransaction begin];
    [CATransaction setDisableActions:YES];
    if (!rows) {
        rows = [[MuoiRowGlass alloc] initWithFrame:root.bounds];
        rows.autoresizingMask = NSViewWidthSizable | NSViewHeightSizable;
        rows.wantsLayer = YES;
        [root addSubview:rows positioned:NSWindowBelow relativeTo:s->metal_view];
    }
    memcpy(rows->shown, found, sizeof found);
    rows->count = n;
    rows->light = light;
    rows->bare = bare;
    rows->room = root.bounds.size;
    while (rows.subviews.count > n) [rows.subviews.lastObject removeFromSuperview];
    while (rows.subviews.count < n) {
        NSView *frame = [[MuoiPane alloc] initWithFrame:NSZeroRect];
        frame.wantsLayer = YES;
        NSVisualEffectView *frost = [[NSVisualEffectView alloc] initWithFrame:NSZeroRect];
        frost.material = NSVisualEffectMaterialFullScreenUI;
        // As much as `dress_window` gives a window.
        frost.alphaValue = 0.5;
        frost.blendingMode = NSVisualEffectBlendingModeBehindWindow;
        frost.state = NSVisualEffectStateActive;
        frost.wantsLayer = YES;
        frost.layer.masksToBounds = YES;
        [frame addSubview:frost];
        [frame addSubview:[[glass_class alloc] initWithFrame:NSZeroRect]];
        [rows addSubview:frame];
    }
    NSAppearance *look = [NSAppearance appearanceNamed:light ? NSAppearanceNameAqua : NSAppearanceNameDarkAqua];
    for (uint32_t i = 0; i < n; i++) {
        NSView *frame = rows.subviews[i], *frost = frame.subviews.firstObject, *glass = frame.subviews.lastObject;
        frame.frame = found[i].clip;
        // The light at the edge of a whole row may reach past it.
        frame.layer.masksToBounds = !CGRectEqualToRect(found[i].row, found[i].clip);
        glass.frame = CGRectOffset(found[i].row, -found[i].clip.origin.x, -found[i].clip.origin.y);
        frost.hidden = !bare;
        frost.frame = glass.frame;
        frost.layer.cornerRadius = found[i].radius;
        if (![glass.appearance.name isEqualToString:look.name]) frost.appearance = glass.appearance = look;
        set_glass_kvc_safe(glass, @(found[i].radius), @"cornerRadius", @"setCornerRadius:");
    }
    MuoiCutPane(s, rows);
    rows->cut = s->glass_view != nil;
    [CATransaction commit];
    return YES;
}
