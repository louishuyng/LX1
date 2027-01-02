// A note as a PDF. Blood reads the Markdown and sends its blocks as JSON, and TextKit breaks them into pages.
// The thread that calls it waits until the file is there.
#import <AppKit/AppKit.h>
#import <ImageIO/ImageIO.h>
#import <AVFoundation/AVFoundation.h>
#include <sys/stat.h>
#include <sys/mount.h>
#include <fcntl.h>
#include <unistd.h>

@interface LX1Paper : NSObject
+ (BOOL)printNote:(NSString *)blocks to:(NSString *)path;
@end

enum { LX1Strong = 1, LX1Slanted = 2, LX1Coded = 4, LX1Linked = 8, LX1Struck = 16 };
static const CGFloat LX1Margin = 56, LX1Body = 11, LX1Pad = 10;

// A4, or Letter where that is the paper.
static CGSize LX1Sheet(void) {
    NSString *region = NSLocale.currentLocale.countryCode;
    return [@[@"US", @"CA", @"MX", @"PH"] containsObject:region ?: @""] ? CGSizeMake(612, 792) : CGSizeMake(595, 842);
}

static NSColor *LX1Grey(CGFloat white) { return [NSColor colorWithCalibratedWhite:white alpha:1]; }

// San Francisco draws Đ and the Icelandic Ð with one glyph, so a search in the PDF would miss every Đ.
static NSFont *LX1Font(CGFloat size, NSInteger tone, BOOL mono) {
    BOOL strong = tone & LX1Strong, slanted = tone & LX1Slanted;
    if (!mono) {
        NSFont *font = [NSFont fontWithName:strong ? (slanted ? @"HelveticaNeue-BoldItalic" : @"HelveticaNeue-Bold") : slanted ? @"HelveticaNeue-Italic" : @"HelveticaNeue" size:size];
        if (font) return font;
    }
    NSFontWeight weight = strong ? NSFontWeightSemibold : NSFontWeightRegular;
    NSFont *font = mono ? [NSFont monospacedSystemFontOfSize:size weight:weight] : [NSFont systemFontOfSize:size weight:weight];
    if (!slanted) return font;
    return [NSFont fontWithDescriptor:[font.fontDescriptor fontDescriptorWithSymbolicTraits:font.fontDescriptor.symbolicTraits | NSFontDescriptorTraitItalic] size:size] ?: font;
}

static NSString *LX1Words(id value) { return [value isKindOfClass:NSString.class] ? value : @""; }
static NSInteger LX1Number(id value) { return [value isKindOfClass:NSNumber.class] ? [value integerValue] : 0; }

// /tmp and /var are system aliases on macOS. Never resolve a link supplied by a note.
static NSString *LX1Local(NSString *path) {
    if (![path hasPrefix:@"/"] || [path.pathComponents containsObject:@".."] ||
        [path rangeOfString:@"\0"].location != NSNotFound) return nil;
    if ([path hasPrefix:@"/tmp/"] || [path hasPrefix:@"/var/"]) return [@"/private" stringByAppendingString:path];
    return path;
}

static BOOL LX1Header(const unsigned char *b, NSString *ext, BOOL *video) {
    *video = NO;
    if ([ext isEqual:@"png"]) return !memcmp(b, "\x89PNG\r\n\x1a\n", 8);
    if ([ext isEqual:@"jpg"] || [ext isEqual:@"jpeg"]) return !memcmp(b, "\xff\xd8\xff", 3);
    if ([ext isEqual:@"tif"] || [ext isEqual:@"tiff"]) return !memcmp(b, "II*\0", 4) || !memcmp(b, "MM\0*", 4);
    if ([ext isEqual:@"gif"]) return !memcmp(b, "GIF87a", 6) || !memcmp(b, "GIF89a", 6);
    if ([ext isEqual:@"webp"]) return !memcmp(b, "RIFF", 4) && !memcmp(b + 8, "WEBP", 4);
    if ([ext isEqual:@"bmp"]) return !memcmp(b, "BM", 2);
    if (memcmp(b + 4, "ftyp", 4)) return NO;
    if ([ext isEqual:@"heic"]) return !memcmp(b + 8, "heic", 4) || !memcmp(b + 8, "heix", 4) || !memcmp(b + 8, "mif1", 4);
    *video = [@[@"mov", @"mp4", @"m4v"] containsObject:ext];
    return *video && (!memcmp(b + 8, "qt  ", 4) || !memcmp(b + 8, "iso", 3) ||
                      !memcmp(b + 8, "mp4", 3) || !memcmp(b + 8, "M4V ", 4) || !memcmp(b + 8, "avc1", 4));
}

static int LX1Media(NSString *path, BOOL *video, struct stat *info) {
    if (![path.stringByDeletingLastPathComponent.lastPathComponent isEqual:@"media"] ||
        [path.lastPathComponent hasPrefix:@"."]) return -1;
    int fd = open(path.fileSystemRepresentation, O_RDONLY | O_NOFOLLOW_ANY | O_CLOEXEC | O_NONBLOCK);
    if (fd < 0) return -1;
    unsigned char header[12];
    struct statfs volume;
    if (!fstat(fd, info) && S_ISREG(info->st_mode) && !(info->st_flags & SF_DATALESS) &&
        !fstatfs(fd, &volume) && (volume.f_flags & MNT_LOCAL) &&
        pread(fd, header, sizeof header, 0) == sizeof header && LX1Header(header, path.pathExtension.lowercaseString, video) &&
        info->st_size <= (*video ? 500 : 30) * 1024 * 1024) return fd;
    close(fd);
    return -1;
}

static int LX1Output(NSString *path) {
    NSString *local = LX1Local(path);
    return local ? open(local.fileSystemRepresentation, O_WRONLY | O_CREAT | O_EXCL | O_NOFOLLOW_ANY | O_CLOEXEC, 0600) : -1;
}

// A small compressed file may declare a frame far larger than a camera image.
static BOOL LX1FrameFits(double width, double height) {
    return width > 0 && height > 0 && width <= 32768 && height <= 32768 && width * height <= 100000000;
}

static CGImageRef LX1Frame(NSURL *url, NSInteger limit, uint64_t *kind) {
    AVURLAsset *asset = [AVURLAsset URLAssetWithURL:url options:@{AVURLAssetReferenceRestrictionsKey: @(AVAssetReferenceRestrictionForbidAll)}];
    AVAssetImageGenerator *frames = [AVAssetImageGenerator assetImageGeneratorWithAsset:asset];
    frames.appliesPreferredTrackTransform = YES;
    frames.maximumSize = CGSizeMake(limit, limit);
    frames.requestedTimeToleranceAfter = kCMTimeZero;
    // Both callers already run on a worker. Keep synchronous loading on that thread.
#pragma clang diagnostic push
#pragma clang diagnostic ignored "-Wdeprecated-declarations"
    double duration = CMTimeGetSeconds(asset.duration);
    if (!isfinite(duration) || duration < 0 || duration >= (double)INT64_MAX) return NULL;
    NSArray<AVAssetTrack *> *tracks = [asset tracksWithMediaType:AVMediaTypeVideo];
    if (!tracks.count) return NULL;
    for (AVAssetTrack *track in tracks) {
        CGSize size = track.naturalSize;
        if (!LX1FrameFits(size.width, size.height)) return NULL;
    }
    *kind = (uint64_t)duration + 2;
    return [frames copyCGImageAtTime:kCMTimeZero actualTime:NULL error:nil];
#pragma clang diagnostic pop
}

static CGImageRef LX1Decode(NSString *input, NSInteger limit, uint64_t *kind, NSURL **movie) {
    NSString *path = LX1Local(input);
    BOOL video;
    struct stat info;
    int fd = LX1Media(path, &video, &info);
    if (fd < 0) return NULL;
    CGImageRef image = NULL;
    if (video) {
        NSURL *url = [NSURL fileURLWithPath:path].fileReferenceURL;
        struct stat current;
        if (url && !stat(url.fileSystemRepresentation, &current) && current.st_ino == info.st_ino && current.st_dev == info.st_dev) {
            image = LX1Frame(url, limit, kind);
            if (movie) *movie = url;
        }
    } else if (!movie) {
        NSMutableData *data = [NSMutableData dataWithLength:info.st_size];
        if (pread(fd, data.mutableBytes, data.length, 0) == info.st_size) {
            CGImageSourceRef source = CGImageSourceCreateWithData((__bridge CFDataRef)data, NULL);
            if (source) {
                NSDictionary *options = @{(id)kCGImageSourceCreateThumbnailFromImageAlways: @YES, (id)kCGImageSourceCreateThumbnailWithTransform: @YES, (id)kCGImageSourceThumbnailMaxPixelSize: @(limit)};
                NSDictionary *header = CFBridgingRelease(CGImageSourceCopyPropertiesAtIndex(source, 0, NULL));
                if (LX1FrameFits([header[(id)kCGImagePropertyPixelWidth] doubleValue], [header[(id)kCGImagePropertyPixelHeight] doubleValue]))
                    image = CGImageSourceCreateThumbnailAtIndex(source, 0, (__bridge CFDictionaryRef)options);
                CFRelease(source);
                *kind = 1;
            }
        }
    }
    close(fd);
    return image;
}

uint64_t lx1_media_preview(const char *path, unsigned char *output, uint64_t capacity, uint64_t *size) {
    @autoreleasepool {
        if (!path || !output || !size) return 0;
        uint64_t kind = 0;
        CGImageRef image = LX1Decode(@(path), 800, &kind, NULL);
        if (!image) return 0;
        size_t w = CGImageGetWidth(image), h = CGImageGetHeight(image);
        if (!w || !h || w > 800 || h > 800 || w * h * 4 > capacity) {
            CGImageRelease(image);
            return 0;
        }
        CGColorSpaceRef space = CGColorSpaceCreateWithName(kCGColorSpaceSRGB);
        CGContextRef ctx = CGBitmapContextCreate(output, w, h, 8, w * 4, space, kCGImageAlphaPremultipliedLast | kCGBitmapByteOrder32Big);
        CGColorSpaceRelease(space);
        if (!ctx) { CGImageRelease(image); return 0; }
        CGContextSetBlendMode(ctx, kCGBlendModeCopy);
        CGContextDrawImage(ctx, CGRectMake(0, 0, w, h), image);
        CGImageRelease(image);
        CGContextRelease(ctx);
        size[0] = w;
        size[1] = h;
        return kind;
    }
}

uint64_t lx1_media_open(const char *path) {
    @autoreleasepool {
        if (!path) return 0;
        NSURL *movie = nil;
        uint64_t kind = 0;
        CGImageRef frame = LX1Decode(@(path), 800, &kind, &movie);
        if (!frame) return 0;
        CGImageRelease(frame);
        NSURL *player = [NSURL fileURLWithPath:@"/System/Applications/QuickTime Player.app"];
        [NSWorkspace.sharedWorkspace openURLs:@[movie] withApplicationAtURL:player configuration:NSWorkspaceOpenConfiguration.configuration completionHandler:nil];
        return 1;
    }
}

static NSTextAttachment *LX1Picture(NSString *path, CGSize room, uint64_t *kind) {
    CGImageRef picture = LX1Decode(path, 2000, kind, NULL);
    if (!picture) return nil;
    CGFloat w = CGImageGetWidth(picture) / 2.0, h = CGImageGetHeight(picture) / 2.0;
    CGFloat k = MIN(1, MIN(room.width / w, room.height / h));
    NSTextAttachment *seat = [NSTextAttachment new];
    seat.image = [[NSImage alloc] initWithCGImage:picture size:NSMakeSize(w * k, h * k)];
    seat.bounds = CGRectMake(0, 0, w * k, h * k);
    CGImageRelease(picture);
    return seat;
}

static NSAttributedString *LX1Runs(NSArray *runs, CGFloat size, NSInteger base, BOOL mono, NSColor *ink, NSParagraphStyle *shape) {
    NSMutableAttributedString *out = [NSMutableAttributedString new];
    for (NSDictionary *run in [runs isKindOfClass:NSArray.class] ? runs : @[]) {
        if (![run isKindOfClass:NSDictionary.class]) continue;
        NSInteger tone = LX1Number(run[@"tone"]) | base;
        NSMutableDictionary *look = [@{NSFontAttributeName: LX1Font(tone & LX1Coded ? size * 0.92 : size, tone, mono || tone & LX1Coded), NSForegroundColorAttributeName: ink, NSParagraphStyleAttributeName: shape} mutableCopy];
        if (tone & LX1Coded && !mono) look[NSBackgroundColorAttributeName] = LX1Grey(0.93);
        if (tone & LX1Struck) look[NSStrikethroughStyleAttributeName] = @(NSUnderlineStyleSingle);
        NSString *address = LX1Words(run[@"link"]);
        if (tone & LX1Linked) {
            look[NSUnderlineStyleAttributeName] = @(NSUnderlineStyleSingle);
            look[NSForegroundColorAttributeName] = [NSColor colorWithCalibratedRed:0.05 green:0.3 blue:0.65 alpha:1];
            // A link to a file beside the note leads nowhere from a PDF.
            NSURL *url = [NSURL URLWithString:address];
            if ([@[@"http", @"https", @"mailto"] containsObject:url.scheme.lowercaseString ?: @""]) look[@"LX1Link"] = url;
        }
        [out appendAttributedString:[[NSAttributedString alloc] initWithString:LX1Words(run[@"text"]) attributes:look]];
    }
    return out;
}

static NSMutableParagraphStyle *LX1Shape(CGFloat before, CGFloat after, CGFloat indent, CGFloat hang) {
    NSMutableParagraphStyle *shape = [NSMutableParagraphStyle new];
    shape.lineHeightMultiple = 1.18;
    shape.paragraphSpacingBefore = before;
    shape.paragraphSpacing = after;
    shape.firstLineHeadIndent = indent;
    shape.headIndent = indent + hang;
    shape.tabStops = @[[[NSTextTab alloc] initWithTextAlignment:NSTextAlignmentLeft location:indent + hang options:@{}]];
    return shape;
}

static NSAttributedString *LX1Note(NSArray *blocks, CGSize room) {
    NSMutableAttributedString *all = [NSMutableAttributedString new];
    NSInteger box = 0;
    for (NSUInteger i = 0; i < blocks.count; i++) {
        NSDictionary *block = blocks[i];
        if (![block isKindOfClass:NSDictionary.class]) continue;
        NSString *kind = LX1Words(block[@"kind"]);
        NSArray *runs = block[@"runs"];
        NSInteger level = LX1Number(block[@"level"]);
        NSMutableAttributedString *line = [NSMutableAttributedString new];
        if ([kind isEqual:@"title"]) {
            CGFloat size = level == 1 ? 21 : level == 2 ? 16 : 13;
            NSMutableParagraphStyle *shape = LX1Shape(all.length ? size * 0.7 : 0, size * 0.25, 0, 0);
            [line appendAttributedString:LX1Runs(runs, size, LX1Strong, NO, LX1Grey(0.08), shape)];
            [line appendAttributedString:[[NSAttributedString alloc] initWithString:@"\n" attributes:@{NSParagraphStyleAttributeName: shape, NSFontAttributeName: LX1Font(size, 0, NO)}]];
            [line addAttribute:@"LX1Title" value:@YES range:NSMakeRange(0, line.length)];
        } else if ([kind isEqual:@"code"]) {
            NSDictionary *next = i + 1 < blocks.count && [blocks[i + 1] isKindOfClass:NSDictionary.class] ? blocks[i + 1] : @{};
            BOOL first = level == 0, last = ![next[@"kind"] isEqual:@"code"] || LX1Number(next[@"level"]) == 0;
            if (first) box++;
            NSMutableParagraphStyle *shape = LX1Shape(first ? LX1Pad + 4 : 0, last ? LX1Pad + 8 : 0, LX1Pad, 0);
            shape.tailIndent = -LX1Pad;
            shape.lineBreakMode = NSLineBreakByCharWrapping;
            [line appendAttributedString:LX1Runs(runs, 9.5, 0, YES, LX1Grey(0.15), shape)];
            [line appendAttributedString:[[NSAttributedString alloc] initWithString:@"\n" attributes:@{NSParagraphStyleAttributeName: shape, NSFontAttributeName: LX1Font(9.5, 0, YES)}]];
            [line addAttribute:@"LX1Box" value:@(box) range:NSMakeRange(0, line.length)];
        } else if ([kind isEqual:@"image"] || [kind isEqual:@"video"]) {
            uint64_t media = 0;
            NSTextAttachment *seat = LX1Picture(LX1Words(block[@"path"]), CGSizeMake(room.width, room.height - 48), &media);
            NSMutableParagraphStyle *shape = LX1Shape(4, 8, 0, 0);
            shape.lineHeightMultiple = 1;
            NSDictionary *look = @{NSParagraphStyleAttributeName: shape, NSFontAttributeName: LX1Font(LX1Body, LX1Slanted, NO), NSForegroundColorAttributeName: LX1Grey(0.45)};
            if (seat) [line appendAttributedString:[NSAttributedString attributedStringWithAttachment:seat]];
            if (seat && media >= 2) {
                uint64_t seconds = media - 2;
                NSString *caption = [NSString stringWithFormat:@"\n%@  %llu:%02llu", LX1Words(block[@"name"]), seconds / 60, seconds % 60];
                [line appendAttributedString:[[NSAttributedString alloc] initWithString:caption attributes:look]];
            }
            if (!seat) [line appendAttributedString:[[NSAttributedString alloc] initWithString:LX1Words(block[@"name"]) attributes:look]];
            [line appendAttributedString:[[NSAttributedString alloc] initWithString:@"\n" attributes:look]];
            [line addAttributes:look range:NSMakeRange(0, line.length)];
        } else if ([kind isEqual:@"rule"]) {
            [line appendAttributedString:[[NSAttributedString alloc] initWithString:@"\n" attributes:@{NSParagraphStyleAttributeName: LX1Shape(4, 8, 0, 0), NSFontAttributeName: LX1Font(5, 0, NO), @"LX1Rule": @YES}]];
        } else {
            BOOL item = [kind isEqual:@"item"], task = [kind isEqual:@"task"], quote = [kind isEqual:@"quote"];
            NSString *sign = LX1Words(block[@"sign"]);
            BOOL done = task && [sign isEqual:@"x"];
            CGFloat indent = 14 * level, hang = item || task ? 18 : quote ? 12 : 0;
            NSMutableParagraphStyle *shape = LX1Shape(0, item || task ? 2 : 5, quote ? hang : indent, quote ? 0 : hang);
            NSColor *ink = done || quote ? LX1Grey(0.42) : LX1Grey(0.1);
            NSDictionary *look = @{NSParagraphStyleAttributeName: shape, NSFontAttributeName: LX1Font(LX1Body, 0, NO), NSForegroundColorAttributeName: LX1Grey(0.35)};
            NSString *lead = task ? (done ? @"\u2611\t" : @"\u2610\t") : item ? [(sign.length ? sign : @"\u2022") stringByAppendingString:@"\t"] : @"";
            [line appendAttributedString:[[NSAttributedString alloc] initWithString:lead attributes:look]];
            [line appendAttributedString:LX1Runs(runs, LX1Body, done ? LX1Struck : quote ? LX1Slanted : 0, NO, ink, shape)];
            [line appendAttributedString:[[NSAttributedString alloc] initWithString:@"\n" attributes:look]];
            if (quote) [line addAttribute:@"LX1Quote" value:@YES range:NSMakeRange(0, line.length)];
        }
        [all appendAttributedString:line];
    }
    return all;
}

// How high the page may be when a title would end it, so that the title moves over to what it stands for; 0 when none does.
static CGFloat LX1TitleTop(NSTextStorage *text, NSLayoutManager *layout, NSRange glyphs) {
    NSUInteger end = NSMaxRange(glyphs);
    if (glyphs.length == 0 || end >= layout.numberOfGlyphs) return 0;
    CGFloat top = 0;
    while (end > glyphs.location) {
        NSRange line;
        CGRect at = [layout lineFragmentRectForGlyphAtIndex:end - 1 effectiveRange:&line];
        if (![text attribute:@"LX1Title" atIndex:[layout characterIndexForGlyphAtIndex:end - 1] effectiveRange:NULL]) return top;
        top = CGRectGetMinY(at);
        end = line.location;
    }
    return 0;
}

// The box of code, the bar of a quote and a rule, behind the words. NSTextBlock would draw them, but it loses lines
// of a box that goes on over several pages.
static void LX1Behind(NSTextStorage *text, NSLayoutManager *layout, NSRange glyphs, CGFloat wide) {
    NSRange letters = [layout characterRangeForGlyphRange:glyphs actualGlyphRange:NULL];
    for (NSString *name in @[@"LX1Box", @"LX1Quote", @"LX1Rule"]) {
        [text enumerateAttribute:name inRange:letters options:0 usingBlock:^(id value, NSRange range, BOOL *stop) {
            if (!value) return;
            __block CGFloat top = CGFLOAT_MAX, low = 0;
            [layout enumerateLineFragmentsForGlyphRange:[layout glyphRangeForCharacterRange:range actualCharacterRange:NULL] usingBlock:^(NSRect at, NSRect used, NSTextContainer *page, NSRange line, BOOL *end) {
                NSFont *font = [text attribute:NSFontAttributeName atIndex:[layout characterIndexForGlyphAtIndex:line.location] effectiveRange:NULL];
                CGFloat base = NSMinY(at) + [layout locationForGlyphAtIndex:line.location].y;
                top = MIN(top, base - font.ascender);
                low = MAX(low, base - font.descender);
            }];
            CGRect shape = CGRectMake(0, top, wide, low - top);
            if ([name isEqual:@"LX1Box"]) { [LX1Grey(0.955) setFill]; shape = CGRectInset(shape, 0, -LX1Pad); }
            else if ([name isEqual:@"LX1Quote"]) { [LX1Grey(0.8) setFill]; shape.size.width = 2; }
            else { [LX1Grey(0.8) setFill]; shape = CGRectMake(0, CGRectGetMidY(shape), wide, 0.75); }
            NSRectFill(CGRectOffset(shape, LX1Margin, LX1Margin));
        }];
    }
}

static BOOL LX1Print(NSString *json, NSString *path) {
    NSDictionary *note = [NSJSONSerialization JSONObjectWithData:[json dataUsingEncoding:NSUTF8StringEncoding] ?: NSData.data options:0 error:nil];
    if (![note isKindOfClass:NSDictionary.class] || ![note[@"blocks"] isKindOfClass:NSArray.class]) return NO;
    CGSize sheet = LX1Sheet(), room = CGSizeMake(sheet.width - 2 * LX1Margin, sheet.height - 2 * LX1Margin);
    NSTextStorage *text = [[NSTextStorage alloc] initWithAttributedString:LX1Note(note[@"blocks"], room)];
    NSLayoutManager *layout = [NSLayoutManager new];
    layout.usesFontLeading = NO;
    [text addLayoutManager:layout];
    NSMutableArray<NSTextContainer *> *pages = [NSMutableArray new];
    NSUInteger laid = 0;
    do {
        NSTextContainer *page = [[NSTextContainer alloc] initWithSize:room];
        page.lineFragmentPadding = 0;
        [layout addTextContainer:page];
        [pages addObject:page];
        NSRange glyphs = [layout glyphRangeForTextContainer:page];
        CGFloat top = LX1TitleTop(text, layout, glyphs);
        if (top > 0) {
            page.size = CGSizeMake(room.width, top);
            glyphs = [layout glyphRangeForTextContainer:page];
        }
        // Nothing fitted, so another page would not help.
        if (glyphs.length == 0 && laid < layout.numberOfGlyphs) return NO;
        laid = NSMaxRange(glyphs);
    } while (laid < layout.numberOfGlyphs);

    NSMutableData *data = [NSMutableData new];
    CGDataConsumerRef sink = CGDataConsumerCreateWithCFData((__bridge CFMutableDataRef)data);
    CGRect media = CGRectMake(0, 0, sheet.width, sheet.height);
    NSDictionary *about = @{(id)kCGPDFContextTitle: LX1Words(note[@"title"]), (id)kCGPDFContextCreator: @"LX1"};
    CGContextRef pdf = CGPDFContextCreate(sink, &media, (__bridge CFDictionaryRef)about);
    CGDataConsumerRelease(sink);
    if (!pdf) return NO;
    for (NSUInteger i = 0; i < pages.count; i++) @autoreleasepool {
        CGPDFContextBeginPage(pdf, NULL);
        CGContextSaveGState(pdf);
        CGContextTranslateCTM(pdf, 0, sheet.height);
        CGContextScaleCTM(pdf, 1, -1);
        [NSGraphicsContext saveGraphicsState];
        NSGraphicsContext.currentContext = [NSGraphicsContext graphicsContextWithCGContext:pdf flipped:YES];
        NSRange glyphs = [layout glyphRangeForTextContainer:pages[i]];
        NSPoint corner = NSMakePoint(LX1Margin, LX1Margin);
        LX1Behind(text, layout, glyphs, room.width);
        [layout drawBackgroundForGlyphRange:glyphs atPoint:corner];
        [layout drawGlyphsForGlyphRange:glyphs atPoint:corner];
        NSTextContainer *page = pages[i];
        [text enumerateAttribute:@"LX1Link" inRange:[layout characterRangeForGlyphRange:glyphs actualGlyphRange:NULL] options:0 usingBlock:^(NSURL *url, NSRange range, BOOL *stop) {
            if (!url) return;
            NSRange part = NSIntersectionRange([layout glyphRangeForCharacterRange:range actualCharacterRange:NULL], glyphs);
            [layout enumerateEnclosingRectsForGlyphRange:part withinSelectedGlyphRange:NSMakeRange(NSNotFound, 0) inTextContainer:page usingBlock:^(NSRect at, BOOL *end) {
                CGPDFContextSetURLForRect(pdf, (__bridge CFURLRef)url, CGContextConvertRectToDeviceSpace(pdf, CGRectOffset(at, LX1Margin, LX1Margin)));
            }];
        }];
        if (pages.count > 1) {
            NSString *count = [NSString stringWithFormat:@"%lu / %lu", i + 1, pages.count];
            NSDictionary *look = @{NSFontAttributeName: LX1Font(8.5, 0, NO), NSForegroundColorAttributeName: LX1Grey(0.5)};
            CGFloat wide = [count sizeWithAttributes:look].width;
            [count drawAtPoint:NSMakePoint(sheet.width - LX1Margin - wide, sheet.height - LX1Margin * 0.62) withAttributes:look];
        }
        [NSGraphicsContext restoreGraphicsState];
        CGContextRestoreGState(pdf);
        CGPDFContextEndPage(pdf);
    }
    CGPDFContextClose(pdf);
    CGContextRelease(pdf);
    return [data writeToFile:path options:NSDataWritingAtomic error:nil];
}

@implementation LX1Paper

+ (BOOL)createExport:(NSString *)folder {
    NSString *path = LX1Local(folder);
    if (!path) return NO;
    int parent = open(path.stringByDeletingLastPathComponent.fileSystemRepresentation, O_DIRECTORY | O_NOFOLLOW_ANY | O_CLOEXEC);
    if (parent < 0) return NO;
    BOOL made = !mkdirat(parent, path.lastPathComponent.fileSystemRepresentation, 0700);
    close(parent);
    return made;
}

// 0 missing or unsafe, 1 copied, 2 I/O failure. Copy from the descriptor we checked.
+ (uint64_t)exportMedia:(NSString *)path to:(NSString *)output {
    BOOL video;
    struct stat info;
    int source = LX1Media(LX1Local(path), &video, &info);
    if (source < 0) return 0;
    int target = LX1Output(output);
    off_t left = info.st_size;
    char buffer[65536];
    while (target >= 0 && left > 0) {
        ssize_t n = read(source, buffer, MIN(left, sizeof buffer));
        if (n <= 0 || write(target, buffer, n) != n) break;
        left -= n;
    }
    close(source);
    if (target < 0) return 2;
    return !close(target) && !left ? 1 : 2;
}

+ (BOOL)printNote:(NSString *)blocks to:(NSString *)path {
    @autoreleasepool { return LX1Print(blocks, path); }
}

@end

#include "LX1Paste.h"
