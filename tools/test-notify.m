// The sticker of a notification keeps its colours. Sends nothing and asks for nothing:
// clang -fobjc-arc -framework AppKit -framework UserNotifications tools/test-notify.m -o build/test-notify && build/test-notify
#import "../app/LX1Notify.m"

int main(void) {
    @autoreleasepool {
        uint8_t px[16] = {250, 35, 59, 255, 61, 240, 122, 255, 0, 0, 0, 0, 255, 255, 255, 128};
        NSURL *file = LX1StickerFile(px, 2);
        NSBitmapImageRep *rep = [NSBitmapImageRep imageRepWithData:[NSData dataWithContentsOfURL:file]];
        [NSFileManager.defaultManager removeItemAtURL:file error:nil];
        NSUInteger red[4], half[4];
        [rep getPixel:red atX:0 y:0];
        [rep getPixel:half atX:1 y:1];
        BOOL ok = rep.pixelsWide == 2 && red[0] == 250 && red[1] == 35 && red[2] == 59 && red[3] == 255 && half[3] == 128;
        ok = ok && !LX1StickerFile(px, 0) && !LX1StickerFile(px, 4000) && [LX1Notify clickedNotice] == nil;
        UNNotificationSetting on = UNNotificationSettingEnabled, off = UNNotificationSettingDisabled;
        ok = ok && LX1MayNotify(UNAuthorizationStatusAuthorized, on, off) && LX1MayNotify(UNAuthorizationStatusAuthorized, off, on);
        ok = ok && !LX1MayNotify(UNAuthorizationStatusAuthorized, off, off) && !LX1MayNotify(UNAuthorizationStatusDenied, on, on) && !LX1MayNotify(UNAuthorizationStatusNotDetermined, on, on);
        ok = ok && LX1LeaveOf(UNAuthorizationStatusNotDetermined, on, on) == 1 && LX1LeaveOf(UNAuthorizationStatusAuthorized, on, off) == 2 && LX1LeaveOf(UNAuthorizationStatusAuthorized, off, off) == 3 && LX1LeaveOf(UNAuthorizationStatusDenied, on, on) == 3;
        LX1Answers = [@{@"a": @YES, @"b": @NO} mutableCopy];
        ok = ok && [LX1Notify noticeAnswer:@"a"] == 1 && [LX1Notify noticeAnswer:@"a"] == 0 && [LX1Notify noticeAnswer:@"b"] == 2 && [LX1Notify noticeAnswer:@"c"] == 0;
        printf("%s\n", ok ? "notify: ok" : "notify: FAILED");
        return ok ? 0 : 1;
    }
}
