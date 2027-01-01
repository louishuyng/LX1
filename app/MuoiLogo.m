// The logo of the installed app in Finder, as the custom icon that macOS keeps beside `Contents`. The signature seals
// only what is in `Contents`. Blood calls this on the main thread, and the work is done on a queue of its own.
#import <AppKit/AppKit.h>
#include <stdatomic.h>
#include <sys/xattr.h>

@interface MuoiLogo : NSObject
+ (void)wearLogo:(NSString *)art on:(NSString *)app mark:(NSString *)mark;
+ (BOOL)logoChanged;
@end

static const char *MuoiLogoMark = "dev.louishuyng.muoi.logo";
static atomic_ulong MuoiLogoAsked;
static atomic_bool MuoiLogoNew;

// Each size is drawn from the vector, so none is a scaled one.
static NSImage *MuoiLogoImage(NSString *art) {
    NSImage *drawing = [[NSImage alloc] initWithContentsOfFile:art];
    if (!drawing) return nil;
    NSImage *logo = [[NSImage alloc] initWithSize:NSMakeSize(512, 512)];
    for (NSInteger points = 16; points <= 512; points *= 2) {
        for (NSInteger scale = 1; scale <= 2; scale++) {
            if (points == 64) continue;
            NSInteger px = points * scale;
            NSBitmapImageRep *rep = [[NSBitmapImageRep alloc] initWithBitmapDataPlanes:NULL pixelsWide:px pixelsHigh:px
                bitsPerSample:8 samplesPerPixel:4 hasAlpha:YES isPlanar:NO colorSpaceName:NSDeviceRGBColorSpace bytesPerRow:0 bitsPerPixel:0];
            NSGraphicsContext *context = rep ? [NSGraphicsContext graphicsContextWithBitmapImageRep:rep] : nil;
            if (!context) return nil;
            [NSGraphicsContext saveGraphicsState];
            NSGraphicsContext.currentContext = context;
            [drawing drawInRect:NSMakeRect(0, 0, px, px) fromRect:NSZeroRect operation:NSCompositingOperationSourceOver fraction:1];
            [NSGraphicsContext restoreGraphicsState];
            rep.size = NSMakeSize(points, points);
            [logo addRepresentation:rep];
        }
    }
    return logo;
}

static NSString *MuoiLogoWorn(NSString *app) {
    char text[64];
    ssize_t n = getxattr(app.fileSystemRepresentation, MuoiLogoMark, text, sizeof text, 0, 0);
    return n > 0 ? [[NSString alloc] initWithBytes:text length:(NSUInteger)n encoding:NSUTF8StringEncoding] : nil;
}

// No `art` puts the logo of the bundle back. An icon that the user gave the app in Finder has no mark and stays.
static BOOL MuoiWear(NSString *art, NSString *app, NSString *mark) {
    NSString *worn = MuoiLogoWorn(app);
    BOOL custom = [NSFileManager.defaultManager fileExistsAtPath:[app stringByAppendingPathComponent:@"Icon\r"]];
    if (custom && !worn) return NO;
    if (art.length == 0) {
        if (!worn) return NO;
        if (custom && ![NSWorkspace.sharedWorkspace setIcon:nil forFile:app options:0]) return NO;
        return removexattr(app.fileSystemRepresentation, MuoiLogoMark, 0) == 0;
    }
    if (custom && [worn isEqual:mark]) return NO;
    NSImage *logo = MuoiLogoImage(art);
    // The mark is there first, so a quit in between leaves nothing that looks like the user's own icon.
    if (!logo || setxattr(app.fileSystemRepresentation, MuoiLogoMark, "-", 1, 0, 0) != 0) return NO;
    if (![NSWorkspace.sharedWorkspace setIcon:logo forFile:app options:0]) {
        if (!custom) removexattr(app.fileSystemRepresentation, MuoiLogoMark, 0);
        return NO;
    }
    const char *text = mark.UTF8String;
    return setxattr(app.fileSystemRepresentation, MuoiLogoMark, text, strlen(text), 0, 0) == 0;
}

@implementation MuoiLogo

+ (void)wearLogo:(NSString *)art on:(NSString *)app mark:(NSString *)mark {
    static dispatch_queue_t queue;
    static dispatch_once_t once;
    dispatch_once(&once, ^{ queue = dispatch_queue_create("dev.louishuyng.muoi.logo", dispatch_queue_attr_make_with_qos_class(NULL, QOS_CLASS_UTILITY, 0)); });
    unsigned long asked = atomic_fetch_add(&MuoiLogoAsked, 1) + 1;
    NSString *file = [art copy], *bundle = [app copy], *name = [mark copy];
    // Walking through the themes sets only the one where the user stops.
    dispatch_after(dispatch_time(DISPATCH_TIME_NOW, 300 * NSEC_PER_MSEC), queue, ^{
        @autoreleasepool {
            if (atomic_load(&MuoiLogoAsked) == asked && MuoiWear(file, bundle, name)) atomic_store(&MuoiLogoNew, true);
        }
    });
}

// Whether the logo changed since the last call.
+ (BOOL)logoChanged { return atomic_exchange(&MuoiLogoNew, false); }

@end
