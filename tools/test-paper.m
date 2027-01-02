// A note becomes a PDF with its words, links and pictures, over as many pages as it takes. Uses invented notes:
// rtk clang -std=c23 -Wall -Werror -fobjc-arc -framework AppKit -framework Quartz -framework ImageIO -framework AVFoundation -framework CoreMedia -framework CoreVideo tools/test-paper.m -o build/test-paper && rtk build/test-paper
// With a folder behind it, the PDFs stay there to be looked at.
#import "../app/LX1Paper.m"
#import <Quartz/Quartz.h>
#include <assert.h>

static NSDictionary *run(NSString *text, NSInteger tone, NSString *link) { return @{@"text": text, @"tone": @(tone), @"link": link}; }
static NSDictionary *block(NSString *kind, NSInteger level, NSString *sign, NSArray *runs) { return @{@"kind": kind, @"level": @(level), @"sign": sign, @"runs": runs, @"path": @"", @"name": @""}; }

static PDFDocument *print(NSString *path, NSArray *blocks) {
    NSData *json = [NSJSONSerialization dataWithJSONObject:@{@"title": @"Tea time", @"blocks": blocks} options:0 error:nil];
    NSString *note = [[NSString alloc] initWithData:json encoding:NSUTF8StringEncoding];
    // The app prints on a thread of its own.
    __block BOOL printed = NO;
    dispatch_semaphore_t done = dispatch_semaphore_create(0);
    dispatch_async(dispatch_get_global_queue(QOS_CLASS_USER_INITIATED, 0), ^{ printed = [LX1Paper printNote:note to:path]; dispatch_semaphore_signal(done); });
    dispatch_semaphore_wait(done, DISPATCH_TIME_FOREVER);
    assert(printed);
    PDFDocument *made = [[PDFDocument alloc] initWithURL:[NSURL fileURLWithPath:path]];
    assert(made.pageCount > 0 && [made.documentAttributes[PDFDocumentTitleAttribute] isEqual:@"Tea time"]);
    return made;
}

static void picture(NSString *path, NSInteger w, NSInteger h) {
    NSBitmapImageRep *rep = [[NSBitmapImageRep alloc] initWithBitmapDataPlanes:NULL pixelsWide:w pixelsHigh:h bitsPerSample:8 samplesPerPixel:4 hasAlpha:YES isPlanar:NO colorSpaceName:NSDeviceRGBColorSpace bytesPerRow:0 bitsPerPixel:0];
    [NSGraphicsContext saveGraphicsState];
    NSGraphicsContext.currentContext = [NSGraphicsContext graphicsContextWithBitmapImageRep:rep];
    [NSColor.systemOrangeColor setFill];
    NSRectFill(NSMakeRect(0, 0, w, h));
    [NSColor.systemPurpleColor setFill];
    NSRectFill(NSMakeRect(0, 0, w, h / 3.0));
    [NSGraphicsContext restoreGraphicsState];
    assert([[rep representationUsingType:NSBitmapImageFileTypePNG properties:@{}] writeToFile:path atomically:YES]);
}

static void movie(NSString *path) {
    AVAssetWriter *writer = [AVAssetWriter assetWriterWithURL:[NSURL fileURLWithPath:path] fileType:AVFileTypeQuickTimeMovie error:nil];
    NSDictionary *settings = @{AVVideoCodecKey: AVVideoCodecTypeJPEG, AVVideoWidthKey: @64, AVVideoHeightKey: @64};
    AVAssetWriterInput *input = [AVAssetWriterInput assetWriterInputWithMediaType:AVMediaTypeVideo outputSettings:settings];
    AVAssetWriterInputPixelBufferAdaptor *frames = [AVAssetWriterInputPixelBufferAdaptor assetWriterInputPixelBufferAdaptorWithAssetWriterInput:input sourcePixelBufferAttributes:nil];
    [writer addInput:input];
    assert([writer startWriting]);
    [writer startSessionAtSourceTime:kCMTimeZero];
    CVPixelBufferRef pixels;
    assert(!CVPixelBufferCreate(NULL, 64, 64, kCVPixelFormatType_32BGRA, NULL, &pixels));
    CVPixelBufferLockBaseAddress(pixels, 0);
    memset(CVPixelBufferGetBaseAddress(pixels), 128, 64 * CVPixelBufferGetBytesPerRow(pixels));
    CVPixelBufferUnlockBaseAddress(pixels, 0);
    if (![frames appendPixelBuffer:pixels withPresentationTime:kCMTimeZero]) { NSLog(@"%@", writer.error); abort(); }
    CVPixelBufferRelease(pixels);
    [writer endSessionAtSourceTime:CMTimeMake(2, 1)];
    [input markAsFinished];
    dispatch_semaphore_t done = dispatch_semaphore_create(0);
    [writer finishWritingWithCompletionHandler:^{ dispatch_semaphore_signal(done); }];
    dispatch_semaphore_wait(done, DISPATCH_TIME_FOREVER);
    assert(writer.status == AVAssetWriterStatusCompleted);
}

static NSArray *paste(NSPasteboard *board, NSString *root) {
    uint64_t ticket = [LX1Paste paste:board into:root];
    assert(ticket);
    NSDate *deadline = [NSDate dateWithTimeIntervalSinceNow:10];
    NSArray *answer;
    while (!(answer = [LX1Paste poll:ticket cancel:NO])) {
        assert(deadline.timeIntervalSinceNow > 0);
        [NSRunLoop.currentRunLoop runUntilDate:[NSDate dateWithTimeIntervalSinceNow:0.005]];
    }
    assert(answer.count == 2 && [answer[0] isEqual:@""]);
    return answer[1];
}

int main(int argc, char **argv) {
    @autoreleasepool {
        NSString *root = argc > 1 ? @(argv[1]) : [NSTemporaryDirectory() stringByAppendingPathComponent:NSUUID.UUID.UUIDString];
        [NSFileManager.defaultManager createDirectoryAtPath:root withIntermediateDirectories:YES attributes:nil error:nil];
        NSString *media = [root stringByAppendingPathComponent:@"media"];
        [NSFileManager.defaultManager createDirectoryAtPath:media withIntermediateDirectories:YES attributes:nil error:nil];
        NSString *wide = [media stringByAppendingPathComponent:@"wide.png"], *tall = [media stringByAppendingPathComponent:@"tall.png"];
        picture(wide, 3000, 1200);
        picture(tall, 300, 6000);
        NSString *clip = [media stringByAppendingPathComponent:[NSUUID.UUID.UUIDString stringByAppendingString:@".mov"]];
        movie(clip);
        assert(!LX1FrameFits(20000, 20000) && !LX1FrameFits(0, 10) && LX1FrameFits(8192, 4096));
        NSPasteboard *board = NSPasteboard.pasteboardWithUniqueName;
        [board clearContents];
        assert([board setString:@"notes" forType:NSPasteboardTypeString]);
        assert(![LX1Paste paste:board into:root]);
        [board clearContents];
        assert([board setData:[NSData dataWithContentsOfFile:wide] forType:NSPasteboardTypePNG]);
        NSArray *pictureRow = paste(board, root);
        assert(pictureRow.count == 3 && [paste(board, root)[0] isEqual:pictureRow[0]]);
        [board clearContents];
        assert([board writeObjects:@[[NSURL fileURLWithPath:clip]]]);
        assert([paste(board, root)[0] hasSuffix:@".mov"]);
        [board releaseGlobally];
        NSString *thumb = [root stringByAppendingPathComponent:NSUUID.UUID.UUIDString];
        uint64_t dims[2] = {};
        NSMutableData *pixels = [NSMutableData dataWithLength:800 * 800 * 4];
        assert(lx1_media_preview(wide.UTF8String, pixels.mutableBytes, pixels.length, dims) == 1);
        NSInteger width = dims[0];
        assert(width > 0 && width <= 800);
        assert(!lx1_media_preview(tall.UTF8String, pixels.mutableBytes, 4, dims));
        assert([LX1Paper exportMedia:wide to:thumb] == 1);
        assert(!lx1_media_open(wide.UTF8String));
        NSString *poster = [thumb stringByAppendingString:@".png"];
        assert(lx1_media_preview(clip.UTF8String, pixels.mutableBytes, pixels.length, dims) == 4);
        assert(dims[0] == 64);
        NSString *alias = [clip stringByAppendingString:@".mov"];
        assert(!symlink(clip.fileSystemRepresentation, alias.fileSystemRepresentation));
        assert(!lx1_media_open(alias.UTF8String));
        assert(!lx1_media_preview(alias.UTF8String, pixels.mutableBytes, pixels.length, dims));
        assert([LX1Paper exportMedia:alias to:poster] == 0);
        NSString *nested = [thumb stringByAppendingString:@".folder"];
        assert([LX1Paper createExport:nested] && ![LX1Paper createExport:nested]);
        NSString *linked = [nested stringByAppendingPathComponent:@"media"];
        assert(!symlink(media.fileSystemRepresentation, linked.fileSystemRepresentation));
        assert([LX1Paper exportMedia:[linked stringByAppendingPathComponent:@"wide.png"] to:thumb] == 0);
        for (NSString *ext in @[@"png", @"mov"]) {
            NSString *large = [media stringByAppendingPathComponent:[NSUUID.UUID.UUIDString stringByAppendingPathExtension:ext]];
            BOOL video = [ext isEqual:@"mov"];
            assert([NSFileManager.defaultManager copyItemAtPath:video ? clip : wide toPath:large error:nil]);
            assert(!truncate(large.fileSystemRepresentation, (video ? 500 : 30) * 1024 * 1024 + 1));
            assert([LX1Paper exportMedia:large to:thumb] == 0);
            assert(!unlink(large.fileSystemRepresentation));
        }
        assert([LX1Paper exportMedia:wide to:[thumb stringByAppendingString:@".copy"]] == 1);
        assert([LX1Paper exportMedia:[media stringByAppendingString:@"/../media/wide.png"] to:poster] == 0);
        assert([LX1Paper exportMedia:poster to:thumb] == 0);
        assert([LX1Paper exportMedia:wide to:thumb] == 2);
        assert([LX1Paper exportMedia:wide to:[clip stringByAppendingString:@".mp4"]] == 1);
        assert([LX1Paper exportMedia:[clip stringByAppendingString:@".mp4"] to:thumb] == 0);

        NSMutableArray *blocks = [@[
            block(@"title", 1, @"", @[run(@"Trà chiều ở Đà Lạt", 0, @"")]),
            block(@"text", 0, @"", @[run(@"Bring ", 0, @""), run(@"warm", LX1Strong, @""), run(@" and ", 0, @""), run(@"dry", LX1Slanted, @""), run(@" clothes, see ", 0, @""), run(@"the list", LX1Linked, @"https://example.com/list"), run(@" or run ", 0, @""), run(@"make tea", LX1Coded, @"")]),
            block(@"task", 0, @" ", @[run(@"Buy tea", 0, @"")]),
            block(@"task", 1, @"x", @[run(@"Boil water", 0, @"")]),
            block(@"item", 0, @"", @[run(@"A long item that goes on and on until it has to wrap to a second line, which hangs under the words of the first", 0, @"")]),
            block(@"item", 0, @"12.", @[run(@"Twelfth", 0, @"")]),
            block(@"quote", 0, @"", @[run(@"Leave before the traffic.", 0, @"")]),
            block(@"rule", 0, @"", @[]),
            block(@"title", 2, @"", @[run(@"Code", 0, @"")]),
        ] mutableCopy];
        [blocks addObject:block(@"code", 0, @"", @[run(@"let tea = 1", 0, @"")])];
        [blocks addObject:block(@"code", 1, @"", @[run(@"", 0, @"")])];
        [blocks addObject:block(@"code", 2, @"", @[run(@"    print(tea)", 0, @"")])];
        for (NSString *file in @[wide, tall, [root stringByAppendingPathComponent:@"gone.png"]]) [blocks addObject:@{@"kind": @"image", @"path": file, @"name": [@"Picture not found: " stringByAppendingString:file.lastPathComponent]}];
        [blocks addObject:@{@"kind": @"video", @"path": clip, @"name": @"Tea.mov"}];
        PDFDocument *one = print([root stringByAppendingPathComponent:@"one.pdf"], blocks);
        NSString *words = one.string;
        for (NSString *part in @[@"Trà chiều ở Đà Lạt", @"warm", @"Buy tea", @"Boil water", @"12.", @"print(tea)", @"Picture not found: gone.png"]) assert([words containsString:part]);
        assert(![words containsString:@"wide.png"]);
        assert([words containsString:@"Tea.mov"] && [words containsString:@"0:02"]);
        NSMutableArray *links = [NSMutableArray new];
        for (NSUInteger i = 0; i < one.pageCount; i++) for (PDFAnnotation *note in [one pageAtIndex:i].annotations) if (note.URL) [links addObject:note];
        assert(links.count == 1 && [[links[0] URL].absoluteString isEqual:@"https://example.com/list"]);
        // The link lies over its words.
        PDFSelection *under = [[one pageAtIndex:0] selectionForRect:[links[0] bounds]];
        assert([under.string containsString:@"the list"]);

        // Every line of a long note is there once, in order, and a block of code goes on over a page.
        NSMutableArray *many = [NSMutableArray arrayWithObject:block(@"title", 1, @"", @[run(@"Long", 0, @"")])];
        for (int i = 0; i < 400; i++) [many addObject:block(i < 200 ? @"text" : @"code", i == 200 ? 0 : i, @"", @[run([NSString stringWithFormat:@"line-%03d.", i], 0, @"")])];
        for (NSUInteger i = 1; i < 201; i++) many[i] = block(@"text", 0, @"", many[i][@"runs"]);
        PDFDocument *long_note = print([root stringByAppendingPathComponent:@"long.pdf"], many);
        NSUInteger at = 0;
        NSString *all = long_note.string;
        for (int i = 0; i < 400; i++) {
            NSRange found = [all rangeOfString:[NSString stringWithFormat:@"line-%03d.", i] options:0 range:NSMakeRange(at, all.length - at)];
            assert(found.location != NSNotFound);
            at = NSMaxRange(found);
        }
        assert(long_note.pageCount > 5);

        // A title goes over to the next page with what it stands for.
        for (int n = 20; n < 50; n++) {
            NSMutableArray *some = [NSMutableArray new];
            for (int i = 0; i < n; i++) [some addObject:block(@"text", 0, @"", @[run(@"words", 0, @"")])];
            [some addObjectsFromArray:@[block(@"title", 2, @"", @[run(@"Heading", 0, @"")]), block(@"text", 0, @"", @[run(@"below", 0, @"")])]];
            PDFDocument *made = print([root stringByAppendingPathComponent:@"title.pdf"], some);
            for (NSUInteger i = 0; i < made.pageCount; i++) assert([[made pageAtIndex:i].string containsString:@"Heading"] == [[made pageAtIndex:i].string containsString:@"below"]);
        }

        // An empty note, text that is no JSON, and a folder that is not there.
        assert(print([root stringByAppendingPathComponent:@"empty.pdf"], @[]).pageCount == 1);
        assert(!LX1Print(@"{", [root stringByAppendingPathComponent:@"bad.pdf"]) && !LX1Print(@"{\"blocks\":[]}", @"/dev/null/none.pdf"));
        assert(![LX1Paper printNote:@"{\"blocks\":[]}" to:@"/dev/null/none.pdf"]);
        if (argc < 2) [NSFileManager.defaultManager removeItemAtPath:root error:nil];
        puts("paper: words, links, pictures and pages are right");
    }
    return 0;
}
