// Whether LX1 may use Location. macOS answers "not determined" until it has registered a new manager, also when the
// user said yes long ago. So this keeps one manager and asks it again for a moment.
#pragma once
#import <CoreLocation/CoreLocation.h>
#import "LX1Quit.h"

static inline CLAuthorizationStatus LX1LocationAccess(double seconds) {
    CLLocationManager *manager = [CLLocationManager new];
    NSTimeInterval end = NSProcessInfo.processInfo.systemUptime + seconds;
    while (YES) {
        CLAuthorizationStatus access = manager.authorizationStatus;
        if (access != kCLAuthorizationStatusNotDetermined || LX1Quits || NSProcessInfo.processInfo.systemUptime >= end) return access;
        [NSThread sleepForTimeInterval:0.02];
    }
}
