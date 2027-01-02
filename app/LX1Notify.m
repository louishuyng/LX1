// Tells in a notification of macOS that work in the background ended. macOS asks the user once, when they choose this
// way, and without their yes nothing is sent and the app hears so. Blood calls this on the main thread.
#import <AppKit/AppKit.h>
#import <UserNotifications/UserNotifications.h>
#include <signal.h>
#include <unistd.h>

@interface LX1Notify : NSObject <UNUserNotificationCenterDelegate>
+ (void)startNotices;
+ (void)askForNotices;
+ (void)sendNotice:(NSString *)name title:(NSString *)title body:(NSString *)body pixels:(const uint8_t *)rgba side:(NSInteger)side;
+ (NSInteger)noticeAnswer:(NSString *)name;
+ (NSInteger)noticeLeave;
+ (void)takeNotice:(NSString *)name;
+ (NSString *)clickedNotice;
@end

// The names that may still be sent or stand in Notification Center.
static NSMutableSet<NSString *> *LX1Notices;
static NSString *LX1Clicked;
// What `noticeLeave` gives. Only for the main thread.
static NSInteger LX1Leave;
// By name: YES once macOS took the notification, NO when it did not. Only for the main thread.
static NSMutableDictionary<NSString *, NSNumber *> *LX1Answers;

// `rgba` holds straight alpha. The file moves into the store of macOS with the notification.
static NSURL *LX1StickerFile(const uint8_t *rgba, NSInteger side) {
    if (side < 1 || side > 1024) return nil;
    NSBitmapImageRep *rep = [[NSBitmapImageRep alloc] initWithBitmapDataPlanes:NULL pixelsWide:side pixelsHigh:side
        bitsPerSample:8 samplesPerPixel:4 hasAlpha:YES isPlanar:NO colorSpaceName:NSDeviceRGBColorSpace
        bitmapFormat:NSBitmapFormatAlphaNonpremultiplied bytesPerRow:side * 4 bitsPerPixel:32];
    if (!rep) return nil;
    memcpy(rep.bitmapData, rgba, side * side * 4);
    NSData *png = [rep representationUsingType:NSBitmapImageFileTypePNG properties:@{}];
    NSString *file = [NSString stringWithFormat:@"lx1-%@.png", NSUUID.UUID.UUIDString];
    NSURL *url = [NSURL fileURLWithPath:[NSTemporaryDirectory() stringByAppendingPathComponent:file]];
    return [png writeToURL:url atomically:YES] ? url : nil;
}

// Allowed, and it can be seen somewhere.
static BOOL LX1MayNotify(UNAuthorizationStatus status, UNNotificationSetting banner, UNNotificationSetting center) {
    return status == UNAuthorizationStatusAuthorized && (banner == UNNotificationSettingEnabled || center == UNNotificationSettingEnabled);
}

static NSInteger LX1LeaveOf(UNAuthorizationStatus status, UNNotificationSetting banner, UNNotificationSetting center) {
    return status == UNAuthorizationStatusNotDetermined ? 1 : LX1MayNotify(status, banner, center) ? 2 : 3;
}

@implementation LX1Notify

+ (instancetype)shared {
    static LX1Notify *one;
    static dispatch_once_t once;
    dispatch_once(&once, ^{ one = [self new]; });
    return one;
}

// What an earlier run of the app sent leads nowhere: results are never saved.
+ (void)startNotices {
    LX1Notices = [NSMutableSet set];
    LX1Answers = [NSMutableDictionary dictionary];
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
    NSURL *file = LX1StickerFile(rgba, side);
    UNNotificationAttachment *sticker = file ? [UNNotificationAttachment attachmentWithIdentifier:@"sticker" URL:file options:nil error:nil] : nil;
    if (sticker) content.attachments = @[sticker];
    UNNotificationRequest *request = [UNNotificationRequest requestWithIdentifier:name content:content trigger:nil];
    [LX1Notices addObject:name];
    UNUserNotificationCenter *center = UNUserNotificationCenter.currentNotificationCenter;
    [LX1Answers removeObjectForKey:name];
    // Read each time, because the user can change it in System Settings at any moment.
    [center getNotificationSettingsWithCompletionHandler:^(UNNotificationSettings *now) {
        BOOL granted = LX1MayNotify(now.authorizationStatus, now.alertSetting, now.notificationCenterSetting);
        dispatch_async(dispatch_get_main_queue(), ^{
            // The result may have been looked at meanwhile.
            BOOL wanted = granted && [LX1Notices containsObject:name];
            if (!wanted) {
                if (file) [NSFileManager.defaultManager removeItemAtURL:file error:nil];
                LX1Answers[name] = @NO;
                return;
            }
            [center addNotificationRequest:request withCompletionHandler:^(NSError *error) {
                dispatch_async(dispatch_get_main_queue(), ^{ LX1Answers[name] = @(error == nil); });
            }];
        });
    }];
}

// 0 until macOS answered, 1 when it took the notification, 2 when it did not. Each answer is given once.
+ (NSInteger)noticeAnswer:(NSString *)name {
    NSNumber *taken = LX1Answers[name];
    if (!taken) return 0;
    [LX1Answers removeObjectForKey:name];
    return taken.boolValue ? 1 : 2;
}

// The last answer of macOS: 0 none yet, 1 it has not asked the user, 2 allowed, 3 not allowed. Reads it again for the next call.
+ (NSInteger)noticeLeave {
    [UNUserNotificationCenter.currentNotificationCenter getNotificationSettingsWithCompletionHandler:^(UNNotificationSettings *now) {
        NSInteger leave = LX1LeaveOf(now.authorizationStatus, now.alertSetting, now.notificationCenterSetting);
        dispatch_async(dispatch_get_main_queue(), ^{ LX1Leave = leave; });
    }];
    return LX1Leave;
}

+ (void)takeNotice:(NSString *)name {
    [LX1Notices removeObject:name];
    UNUserNotificationCenter *center = UNUserNotificationCenter.currentNotificationCenter;
    [center removePendingNotificationRequestsWithIdentifiers:@[name]];
    [center removeDeliveredNotificationsWithIdentifiers:@[name]];
}

+ (NSString *)clickedNotice {
    NSString *name = LX1Clicked;
    LX1Clicked = nil;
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
        if (opens) { LX1Clicked = name; kill(getpid(), SIGUSR1); }
        done();
    });
}

@end
