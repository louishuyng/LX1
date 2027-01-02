// The selected row is a glass of macOS that lies under the words. The app cuts a hole with round corners into what it
// draws, and each frame finds those holes and puts a glass there. The glass of the window is cut too, so that the row
// shows the frost under it. Below macOS 26 the app cuts no hole.
#include "../ui_clips.h"
#include "SharpSides.h"

enum { LX1MostRows = 4 };
// Every other hole the app cuts is as large as its window and has corners of 4 points or none.
static const float LX1RowCorner = 6;

typedef struct { CGRect row, clip; CGFloat radius; } LX1Row;

@interface LX1RowGlass : NSView {
@public
    LX1Row shown[LX1MostRows];
    uint32_t count;
    BOOL light, cut, bare;
    CGSize room;
}
@end
@implementation LX1RowGlass
- (BOOL)isFlipped { return YES; }
- (NSView *)hitTest:(NSPoint)point { return nil; }
@end

// Holds the window's glass, so that a mask can cut it.
@interface LX1Pane : NSView
@end
@implementation LX1Pane
- (BOOL)isFlipped { return YES; }
@end

static CGRect LX1Rect(blood_f32x4 r, CGFloat k) { return CGRectMake(r[0] * k, r[1] * k, r[2] * k, r[3] * k); }

static uint32_t LX1FindRows(const QuadInst *quads, uint32_t qn, const ClipRect *clips, uint32_t cn, CGFloat k, float scale, LX1Row *out) {
    uint32_t n = 0;
    for (uint32_t i = 0; i < qn && n < LX1MostRows; i++) {
        const QuadInst *q = &quads[i];
        if (q->kind != 1u || q->radii[0] <= LX1RowCorner) continue;
        uint32_t slot = q->flags >> 16;
        BOOL indexed = (q->flags & UI_FLAG_CLIP_INDEX) && slot < cn;
        // On the pixels where the hole is drawn.
        CGRect row = LX1Rect(LX1Sharp(q->rect, scale), k), clip = LX1Rect(LX1Sharp(indexed ? clips[slot].rect : q->clip, scale), k);
        // All zeros is a quad that nothing cuts.
        clip = CGRectEqualToRect(clip, CGRectZero) ? row : CGRectIntersection(row, clip);
        if (CGRectIsEmpty(clip)) continue;
        out[n++] = (LX1Row){ row, clip, q->radii[0] * k };
    }
    return n;
}

static void LX1CutPane(MacShell *s, LX1RowGlass *rows) {
    NSView *glass = s->glass_view;
    if (!glass) return;
    NSView *pane = glass.superview;
    if (![pane isKindOfClass:LX1Pane.class]) {
        NSView *root = pane;
        pane = [[LX1Pane alloc] initWithFrame:root.bounds];
        pane.autoresizingMask = NSViewWidthSizable | NSViewHeightSizable;
        pane.wantsLayer = YES;
        [root addSubview:pane positioned:NSWindowBelow relativeTo:glass];
        [pane addSubview:glass];
    }
    if (rows->count == 0) { pane.layer.mask = nil; return; }
    CGMutablePathRef path = CGPathCreateMutable();
    CGPathAddRect(path, NULL, pane.bounds);
    for (uint32_t i = 0; i < rows->count; i++) {
        LX1Row r = rows->shown[i];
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

// At the edge of a light Solid panel, sRGB encoding can take a colour channel above
// coverage. Give Metal an opaque ground and let the layer cut the silhouette once.
static BOOL LX1MaskPanel(MacShell *s, const QuadInst *quads, uint32_t qn) {
    if (!s->is_panel || !s->metal_view) return NO;
    CALayer *layer = s->metal_view.layer;
    if (!layer) return NO;
    CGFloat radius = 0;
    for (uint32_t i = 0; i < qn; i++) {
        const QuadInst *q = &quads[i];
        if (q->kind == 1u) continue; // The transparent hole before the pane.
        if (q->kind == 0u && q->border[3] == 0)
            radius = LX1PanelRadius(q->rect, __builtin_convertvector(q->radii, LX1Box),
                                     q->fill[3], s->w_pt, s->h_pt);
        break;
    }
    radius *= s->ui_scale > 0 ? s->ui_scale : 1;
    if (layer.cornerRadius != radius || layer.masksToBounds != (radius > 0)) {
        [CATransaction begin];
        [CATransaction setDisableActions:YES];
        layer.cornerRadius = radius;
        layer.masksToBounds = radius > 0;
        [CATransaction commit];
        s->sync_next_present = true;
    }
    return radius > 0;
}

// True when a glass moved, so that this frame and the glass reach the screen together.
static BOOL LX1PlaceRows(MacShell *s, const QuadInst *quads, uint32_t qn, const ClipRect *clips, uint32_t cn) {
    if (s->headless || !s->window || !s->metal_view) return NO;
    Class glass_class = NSClassFromString(@"NSGlassEffectView");
    NSView *root = s->window.contentView;
    if (!glass_class || !root) return NO;
    LX1Row found[LX1MostRows];
    memset(found, 0, sizeof found);
    CGFloat k = s->ui_scale > 0 ? s->ui_scale : 1;
    uint32_t n = LX1FindRows(quads, qn, clips, cn, k, (float)(s->window.backingScaleFactor * k), found);
    LX1RowGlass *rows = nil;
    for (NSView *view in root.subviews) if ([view isKindOfClass:LX1RowGlass.class]) rows = (LX1RowGlass *)view;
    if (!rows && n == 0) return NO;
    // The host shows the backing again whenever it changes the window's glass.
    if (n > 0 && s->content_bg && !s->content_bg.hidden) s->content_bg.hidden = YES;
    if (n > 0 && s->window.opaque) {
        s->window.opaque = NO;
        s->window.backgroundColor = NSColor.clearColor;
    }
    BOOL light = s->glass.appearance == GlassAppearance_Light || s->theme_light;
    BOOL cut = s->glass_view != nil && [s->glass_view.superview isKindOfClass:LX1Pane.class];
    // A window without frost, such as Settings, gets some under each row: glass this small hardly blurs.
    BOOL bare = !s->frost_view || s->frost_view.hidden;
    if (rows && rows->count == n && rows->light == light && rows->bare == bare && rows->cut == cut && (cut || !s->glass_view) &&
        CGSizeEqualToSize(rows->room, root.bounds.size) && memcmp(rows->shown, found, sizeof found) == 0) return NO;

    [CATransaction begin];
    [CATransaction setDisableActions:YES];
    if (!rows) {
        rows = [[LX1RowGlass alloc] initWithFrame:root.bounds];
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
        NSView *frame = [[LX1Pane alloc] initWithFrame:NSZeroRect];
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
    LX1CutPane(s, rows);
    rows->cut = s->glass_view != nil;
    [CATransaction commit];
    return YES;
}
