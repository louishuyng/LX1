// The sticker of a notification keeps its colours. Sends nothing and asks for nothing:
// clang -fobjc-arc -framework AppKit -framework UserNotifications tools/test-notify.m -o build/test-notify && build/test-notify
#import "../app/MuoiNotify.m"

int main(void) {
    @autoreleasepool {
        uint8_t px[16] = {250, 35, 59, 255, 61, 240, 122, 255, 0, 0, 0, 0, 255, 255, 255, 128};
        NSURL *file = MuoiStickerFile(px, 2);
        NSBitmapImageRep *rep = [NSBitmapImageRep imageRepWithData:[NSData dataWithContentsOfURL:file]];
        [NSFileManager.defaultManager removeItemAtURL:file error:nil];
        NSUInteger red[4], half[4];
        [rep getPixel:red atX:0 y:0];
        [rep getPixel:half atX:1 y:1];
        BOOL ok = rep.pixelsWide == 2 && red[0] == 250 && red[1] == 35 && red[2] == 59 && red[3] == 255 && half[3] == 128;
        ok = ok && !MuoiStickerFile(px, 0) && !MuoiStickerFile(px, 4000) && [MuoiNotify clickedNotice] == nil;
        printf("%s\n", ok ? "notify: ok" : "notify: FAILED");
        return ok ? 0 : 1;
    }
}
