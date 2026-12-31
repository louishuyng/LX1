// Tells in a notification of macOS that work in the background ended. The app sends nothing before the user allows it,
// and macOS asks them once only. Blood calls this on the main thread.
#import <AppKit/AppKit.h>
#import <UserNotifications/UserNotifications.h>
#include <signal.h>
#include <unistd.h>

@interface MuoiNotify : NSObject <UNUserNotificationCenterDelegate>
+ (void)startNotices;
+ (void)askForNotices;
+ (void)sendNotice:(NSString *)name title:(NSString *)title body:(NSString *)body pixels:(const uint8_t *)rgba side:(NSInteger)side;
+ (void)takeNotice:(NSString *)name;
+ (NSString *)clickedNotice;
@end

// The names that may still be sent or stand in Notification Center.
static NSMutableSet<NSString *> *MuoiNotices;
static NSString *MuoiClicked;

// `rgba` holds straight alpha. The file moves into the store of macOS with the notification.
static NSURL *MuoiStickerFile(const uint8_t *rgba, NSInteger side) {
    if (side < 1 || side > 1024) return nil;
    NSBitmapImageRep *rep = [[NSBitmapImageRep alloc] initWithBitmapDataPlanes:NULL pixelsWide:side pixelsHigh:side
        bitsPerSample:8 samplesPerPixel:4 hasAlpha:YES isPlanar:NO colorSpaceName:NSDeviceRGBColorSpace
        bitmapFormat:NSBitmapFormatAlphaNonpremultiplied bytesPerRow:side * 4 bitsPerPixel:32];
    if (!rep) return nil;
    memcpy(rep.bitmapData, rgba, side * side * 4);
    NSData *png = [rep representationUsingType:NSBitmapImageFileTypePNG properties:@{}];
    NSString *file = [NSString stringWithFormat:@"muoi-%@.png", NSUUID.UUID.UUIDString];
    NSURL *url = [NSURL fileURLWithPath:[NSTemporaryDirectory() stringByAppendingPathComponent:file]];
    return [png writeToURL:url atomically:YES] ? url : nil;
}

@implementation MuoiNotify

+ (instancetype)shared {
    static MuoiNotify *one;
    static dispatch_once_t once;
    dispatch_once(&once, ^{ one = [self new]; });
    return one;
}

// What an earlier run of the app sent leads nowhere: results are never saved.
+ (void)startNotices {
    MuoiNotices = [NSMutableSet set];
    UNUserNotificationCenter *center = UNUserNotificationCenter.currentNotificationCenter;
    center.delegate = [self shared];
    [center removeAllDeliveredNotifications];
}

+ (void)askForNotices {
    [UNUserNotificationCenter.currentNotificationCenter requestAuthorizationWithOptions:UNAuthorizationOptionAlert
        completionHandler:^(__unused BOOL granted, __unused NSError *error) {}];
}

+ (void)sendNotice:(NSString *)name title:(NSString *)title body:(NSString *)body pixels:(const uint8_t *)rgba side:(NSInteger)side {
    UNMutableNotificationContent *content = [UNMutableNotificationContent new];
    content.title = title;
    content.body = body;
    NSURL *file = MuoiStickerFile(rgba, side);
    UNNotificationAttachment *sticker = file ? [UNNotificationAttachment attachmentWithIdentifier:@"sticker" URL:file options:nil error:nil] : nil;
    if (sticker) content.attachments = @[sticker];
    UNNotificationRequest *request = [UNNotificationRequest requestWithIdentifier:name content:content trigger:nil];
    [MuoiNotices addObject:name];
    UNUserNotificationCenter *center = UNUserNotificationCenter.currentNotificationCenter;
    // Answers at once and shows nothing when the user answered before.
    [center requestAuthorizationWithOptions:UNAuthorizationOptionAlert completionHandler:^(BOOL granted, __unused NSError *error) {
        dispatch_async(dispatch_get_main_queue(), ^{
            // The result may have been looked at while macOS asked.
            BOOL wanted = granted && [MuoiNotices containsObject:name];
            if (!wanted) {
                if (file) [NSFileManager.defaultManager removeItemAtURL:file error:nil];
                return;
            }
            [center addNotificationRequest:request withCompletionHandler:nil];
        });
    }];
}

+ (void)takeNotice:(NSString *)name {
    [MuoiNotices removeObject:name];
    UNUserNotificationCenter *center = UNUserNotificationCenter.currentNotificationCenter;
    [center removePendingNotificationRequestsWithIdentifiers:@[name]];
    [center removeDeliveredNotificationsWithIdentifiers:@[name]];
}

+ (NSString *)clickedNotice {
    NSString *name = MuoiClicked;
    MuoiClicked = nil;
    return name;
}

- (void)userNotificationCenter:(__unused UNUserNotificationCenter *)center willPresentNotification:(__unused UNNotification *)notice
         withCompletionHandler:(void (^)(UNNotificationPresentationOptions))done {
    done(UNNotificationPresentationOptionBanner | UNNotificationPresentationOptionList);
}

// The signal wakes the main loop, which then asks for the name.
- (void)userNotificationCenter:(__unused UNUserNotificationCenter *)center didReceiveNotificationResponse:(UNNotificationResponse *)response
         withCompletionHandler:(void (^)(void))done {
    NSString *name = response.notification.request.identifier;
    BOOL opens = [response.actionIdentifier isEqualToString:UNNotificationDefaultActionIdentifier];
    dispatch_async(dispatch_get_main_queue(), ^{
        if (opens) { MuoiClicked = name; kill(getpid(), SIGUSR1); }
        done();
    });
}

@end
