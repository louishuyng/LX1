// Wireless commands and access checks run off the panel thread. Only opening a picker can request access.
#import <Foundation/Foundation.h>
#import "MuoiLocation.h"
#import "MuoiQuit.h"
#import <CoreWLAN/CoreWLAN.h>
#import <CoreLocation/CoreLocation.h>
#import <CoreBluetooth/CoreBluetooth.h>
#import <IOBluetooth/IOBluetooth.h>
#import <CommonCrypto/CommonDigest.h>

@interface MuoiWireless : NSObject <CLLocationManagerDelegate, CBCentralManagerDelegate>
@property(nonatomic) CLLocationManager *location;
@property(nonatomic) CBCentralManager *bluetooth;
+ (NSDictionary *)perform:(NSString *)command operation:(NSString *)op token:(NSString *)token;
@end

static BOOL MuoiWirelessExpired(NSTimeInterval deadline) {
    return MuoiQuits || NSProcessInfo.processInfo.systemUptime >= deadline;
}

static NSDictionary *MuoiWirelessTimeout(void) {
    return @{@"error": @"The request timed out. Check the status before trying again."};
}

// Compare freshly enumerated identities, not row positions or display names.
static NSString *MuoiWirelessToken(NSString *address, NSData *ssid, NSString *action) {
    NSString *identity = [NSString stringWithFormat:@"%@:%@:%@", action, address.lowercaseString,
                          [ssid base64EncodedStringWithOptions:0] ?: @""];
    NSData *bytes = [identity dataUsingEncoding:NSUTF8StringEncoding];
    unsigned char digest[CC_SHA256_DIGEST_LENGTH];
    CC_SHA256(bytes.bytes, (CC_LONG)bytes.length, digest);
    return [[NSData dataWithBytes:digest length:sizeof digest] base64EncodedStringWithOptions:0];
}

static BOOL MuoiWirelessName(NSString *name) {
    return [name stringByTrimmingCharactersInSet:NSCharacterSet.whitespaceAndNewlineCharacterSet].length &&
        [name rangeOfCharacterFromSet:NSCharacterSet.controlCharacterSet].location == NSNotFound &&
        [name rangeOfCharacterFromSet:NSCharacterSet.newlineCharacterSet].location == NSNotFound;
}

typedef NS_ENUM(NSInteger, MuoiPower) { MuoiPowerUnknown, MuoiPowerOff, MuoiPowerOn };

// Each call asks once, and a decision uses one answer. `powerOn` is also NO when CoreWLAN could not ask. Then it has no
// configuration either.
static MuoiPower MuoiReadPower(CWInterface *wifi) {
    return wifi.powerOn ? MuoiPowerOn : wifi.configuration ? MuoiPowerOff : MuoiPowerUnknown;
}

static NSDictionary *MuoiWiFiPower(CWInterface *wifi, BOOL apply, NSString *token, NSTimeInterval deadline) {
    MuoiPower power = MuoiReadPower(wifi);
    if (power == MuoiPowerUnknown) return @{@"error": @"Could not read Wi-Fi power. Try again."};
    BOOL on = power == MuoiPowerOn;
    NSString *state = on ? @"On" : @"Off";
    if (!apply) return @{@"value": state};
    if (![token isEqual:state]) return @{@"error": @"Wi-Fi changed. Check its status and try again."};
    CWConfiguration *policy = wifi.configuration;
    if (!policy) return @{@"error": @"Could not check Wi-Fi permissions. Try again."};
    if (policy.requireAdministratorForPower)
        return @{@"error": @"Ask an administrator to change Wi-Fi power.", @"settings": @"wifi"};
    if (MuoiWirelessExpired(deadline)) return MuoiWirelessTimeout();
    BOOL sent = [wifi setPower:!on error:NULL];
    MuoiPower now = MuoiReadPower(wifi);
    if (sent && now == MuoiPowerUnknown)
        return @{@"error": @"Could not verify the change. Check Wi-Fi power before trying again."};
    if (!sent || now == power) return @{@"error": @"Could not change Wi-Fi power. Check its status and try again."};
    return @{@"value": on ? @"Off" : @"On"};
}

// One password opens it. A network for work or school also wants a name or a certificate, which macOS asks for.
static BOOL MuoiTakesPassword(CWNetwork *network) {
    CWSecurity kinds[] = {kCWSecurityWEP, kCWSecurityWPAPersonal, kCWSecurityWPAPersonalMixed, kCWSecurityWPA2Personal,
                          kCWSecurityPersonal, kCWSecurityWPA3Personal, kCWSecurityWPA3Transition};
    for (size_t i = 0; i < sizeof kinds / sizeof *kinds; i++) if ([network supportsSecurity:kinds[i]]) return YES;
    return NO;
}

// macOS gets `password` once. Nothing here keeps it or writes it anywhere.
static NSDictionary *MuoiJoinNetwork(CWInterface *wifi, CWNetwork *network, NSString *password, NSTimeInterval deadline) {
    CWConfiguration *policy = wifi.configuration;
    if (!policy) return @{@"error": @"Could not check Wi-Fi permissions. Try again."};
    if (policy.requireAdministratorForAssociation)
        return @{@"error": @"Ask an administrator to join this network.", @"settings": @"wifi"};
    if (MuoiWirelessExpired(deadline)) return MuoiWirelessTimeout();
    if (![wifi associateToNetwork:network password:password error:NULL])
        return @{@"error": password ? @"Could not join. Check the password and try again." : @"Could not join this network. Scan again and retry."};
    if (![wifi.ssidData isEqual:network.ssidData])
        return @{@"error": @"Could not verify the connection. Scan again to check the current network."};
    return @{@"value": @"Connected"};
}

static NSDictionary *MuoiNetworks(CWInterface *wifi, NSSet<CWNetwork *> *scan, NSString *token,
                                   NSString *password, NSTimeInterval deadline) {
    NSString *current = wifi.bssid.lowercaseString;
    NSMutableArray *items = [NSMutableArray array];
    NSMutableSet *seen = [NSMutableSet set];
    NSArray *sorted = [scan.allObjects sortedArrayUsingComparator:^NSComparisonResult(CWNetwork *a, CWNetwork *b) {
        BOOL left = [a.bssid.lowercaseString isEqual:current];
        BOOL right = [b.bssid.lowercaseString isEqual:current];
        if (left != right) return left ? NSOrderedAscending : NSOrderedDescending;
        if (a.rssiValue != b.rssiValue) return a.rssiValue > b.rssiValue ? NSOrderedAscending : NSOrderedDescending;
        return [(a.bssid ?: @"") compare:(b.bssid ?: @"")];
    }];
    for (CWNetwork *network in sorted) {
        NSString *name = network.ssid;
        NSString *address = network.bssid.lowercaseString;
        NSData *ssid = network.ssidData;
        if (!address.length || !ssid.length || !MuoiWirelessName(name) || network.ibss) continue;
        BOOL active = [address isEqual:current] && [ssid isEqual:wifi.ssidData];
        BOOL open = [network supportsSecurity:kCWSecurityNone] &&
                    ![network supportsSecurity:kCWSecurityOWETransition] &&
                    ![network supportsSecurity:kCWSecurityOWE];
        BOOL keyed = !open && MuoiTakesPassword(network);
        NSString *action = active ? @"Current" : open ? @"Join" : keyed ? @"Connect" : @"Secured";
        if (token) {
            if (active || !(open || keyed) || ![token isEqual:MuoiWirelessToken(address, ssid, action)]) continue;
            if (keyed != (password.length > 0)) return @{@"error": @"Type the password of this network first."};
            return MuoiJoinNetwork(wifi, network, password, deadline);
        }
        // Prefer the current access point, then the strongest signal per name and security.
        NSArray *group = @[ssid, @(open), @(keyed)];
        if ([seen containsObject:group]) continue;
        [seen addObject:group];
        NSMutableDictionary *row = [@{
            @"title": name, @"detail": open ? @"Open" : active || keyed ? @"Secured" : @"Secured · Join in Wi-Fi settings",
            @"value": [NSString stringWithFormat:@"%ld dBm", (long)network.rssiValue],
            @"action": action
        } mutableCopy];
        if (open || keyed || active) row[@"token"] = MuoiWirelessToken(address, ssid, action);
        if (open && !active) row[@"confirm"] = [NSString stringWithFormat:@"Join the unsecured network “%@”?", name];
        [items addObject:row];
    }
    if (token) return @{@"error": @"The network changed. Refresh the list."};
    if (!items.count && scan.count)
        return @{@"error": @"No usable Wi-Fi network names. Scan again."};
    return @{@"items": items};
}

static NSDictionary *MuoiDevices(NSArray *paired, NSString *token, NSTimeInterval deadline) {
    NSMutableArray *items = [NSMutableArray array];
    for (IOBluetoothDevice *device in paired) {
        if (!device.isPaired || !device.addressString.length) continue;
        BOOL connected = device.isConnected;
        NSString *action = connected ? @"Current" : @"Connect";
        NSString *key = MuoiWirelessToken(device.addressString, nil, action);
        if (token) {
            if (![token isEqual:key] || connected) continue;
            if (MuoiWirelessExpired(deadline)) return MuoiWirelessTimeout();
            // 8192 Bluetooth slots of 625 microseconds give a 5.12 second page timeout.
            IOReturn result = [device openConnection:nil withPageTimeout:8192 authenticationRequired:YES];
            if (result != kIOReturnSuccess || !device.isConnected)
                return @{@"error": @"Could not connect. Turn on the device, move it closer and try again."};
            return @{@"value": @"Connected"};
        }
        NSString *name = device.name;
        if (!MuoiWirelessName(name)) {
            NSString *address = device.addressString;
            NSString *suffix = address.length > 5 ? [address substringFromIndex:address.length - 5] : address;
            name = [@"Paired device " stringByAppendingString:suffix];
        }
        [items addObject:@{@"title": name, @"value": connected ? @"Connected" : @"Disconnected",
                           @"action": action, @"token": key}];
    }
    if (token) return @{@"error": @"The device changed. Refresh the list."};
    return @{@"items": items};
}

static NSDictionary *MuoiLocationError(CLAuthorizationStatus access) {
    if (access == kCLAuthorizationStatusDenied || access == kCLAuthorizationStatusRestricted)
        return @{@"error": @"Allow Location access to see Wi-Fi names.", @"settings": @"location"};
    return @{@"error": @"Reopen Wi-Fi networks to allow Location access."};
}

@implementation MuoiWireless

// Only after the panel accepts the worker's reply, so a late reply cannot raise a prompt.
- (void)requestAccessForWiFi:(BOOL)wifi {
    if (wifi) {
        self.location = [CLLocationManager new];
        self.location.delegate = self;
        [self.location requestWhenInUseAuthorization];
    } else {
        self.bluetooth = [[CBCentralManager alloc] initWithDelegate:self queue:nil
                             options:@{CBCentralManagerOptionShowPowerAlertKey: @NO}];
    }
}

- (NSDictionary *)accessForWiFi:(BOOL)wifi operation:(NSString *)op {
    if ([op isEqual:@"cancel"]) {
        if (wifi) self.location = nil;
        else self.bluetooth = nil;
    } else if ([op isEqual:@"ask"] && !MuoiQuits && !self.location && !self.bluetooth) {
        [self requestAccessForWiFi:wifi];
    }
    return (wifi ? self.location != nil : self.bluetooth != nil) ? @{@"pending": @YES} : @{};
}

// Keep the managers on a running run loop, but never wait for a TCC reply there.
+ (void)manageAccessForWiFi:(BOOL)wifi operation:(NSString *)op {
    void (^update)(void) = ^{
        static MuoiWireless *requests;
        if (!requests) requests = [MuoiWireless new];
        [requests accessForWiFi:wifi operation:op];
    };
    if (NSThread.isMainThread) update();
    else dispatch_async(dispatch_get_main_queue(), update);
}

- (void)centralManagerDidUpdateState:(CBCentralManager *)central {
    // The worker checks authorization, not the radio's power state.
}

+ (NSDictionary *)wifi:(NSString *)command operation:(NSString *)op token:(NSString *)token
              deadline:(NSTimeInterval)deadline {
    CWInterface *wifi = CWWiFiClient.sharedWiFiClient.interface;
    if (!wifi) return @{@"error": @"Wi-Fi is unavailable.", @"settings": @"wifi"};
    BOOL apply = [op isEqual:@"apply"];
    if ([command isEqual:@"wifi-power"]) return MuoiWiFiPower(wifi, apply, token, deadline);
    MuoiPower power = MuoiReadPower(wifi);
    if (power == MuoiPowerUnknown) return @{@"error": @"Could not read Wi-Fi power. Try again."};
    if (power == MuoiPowerOff) return @{@"error": @"Use Wi-Fi power to turn on Wi-Fi, then scan again."};
    CLAuthorizationStatus access = MuoiLocationAccess(0.5);
    if (access == kCLAuthorizationStatusNotDetermined && [op isEqual:@"open"]) {
        if (![NSBundle.mainBundle objectForInfoDictionaryKey:@"NSLocationWhenInUseUsageDescription"])
            return @{@"error": @"This build cannot request Location access. Update Muỗi and try again."};
        return @{@"pending": @YES};
    }
    if (access != kCLAuthorizationStatusAuthorized) return MuoiLocationError(access);
    NSSet *scan = [wifi scanForNetworksWithSSID:nil includeHidden:NO error:NULL];
    if (!scan) return @{@"error": @"Could not scan for networks. Check Wi-Fi power and scan again."};
    access = MuoiLocationAccess(0.5);
    if (access != kCLAuthorizationStatusAuthorized) return MuoiLocationError(access);
    // A token has no line break, so what comes after one is the password.
    NSRange end = [token rangeOfString:@"\n"];
    NSString *password = apply && end.location != NSNotFound ? [token substringFromIndex:NSMaxRange(end)] : nil;
    if (password) token = [token substringToIndex:end.location];
    return MuoiNetworks(wifi, scan, apply ? token : nil, password, deadline);
}

+ (NSDictionary *)bluetooth:(NSString *)op token:(NSString *)token
                   deadline:(NSTimeInterval)deadline {
    CBManagerAuthorization access = CBManager.authorization;
    if (access != CBManagerAuthorizationAllowedAlways) {
        if (access == CBManagerAuthorizationNotDetermined && [op isEqual:@"open"]) {
            if (![NSBundle.mainBundle objectForInfoDictionaryKey:@"NSBluetoothAlwaysUsageDescription"])
                return @{@"error": @"This build cannot request Bluetooth access. Update Muỗi and try again."};
            return @{@"pending": @YES};
        }
        if (access == CBManagerAuthorizationDenied || access == CBManagerAuthorizationRestricted)
            return @{@"error": @"Allow Bluetooth access to see paired devices.", @"settings": @"bluetooth-privacy"};
        return @{@"error": @"Reopen Bluetooth devices to allow Bluetooth access."};
    }
    IOBluetoothHostController *controller = IOBluetoothHostController.defaultController;
    if (!controller) return @{@"error": @"Bluetooth is unavailable.", @"settings": @"bluetooth"};
    BluetoothHCIPowerState state = controller.powerState;
    if (state == kBluetoothHCIPowerStateOFF)
        return @{@"error": @"Turn on Bluetooth to see paired devices.", @"settings": @"bluetooth"};
    if (state != kBluetoothHCIPowerStateON)
        return @{@"error": @"Could not read Bluetooth power. Refresh the device list."};
    return MuoiDevices(IOBluetoothDevice.pairedDevices, [op isEqual:@"apply"] ? token : nil, deadline);
}

+ (NSDictionary *)perform:(NSString *)command operation:(NSString *)op token:(NSString *)token {
    BOOL wifi = [command isEqual:@"wifi-power"] || [command isEqual:@"wifi-networks"];
    BOOL picker = [command isEqual:@"wifi-networks"] || [command isEqual:@"bluetooth-devices"];
    BOOL read = [op isEqual:@"read"];
    if (picker && read) return @{};
    if (picker && [op isEqual:@"cancel"]) {
        [self manageAccessForWiFi:wifi operation:op];
        return @{};
    }
    BOOL apply = [op isEqual:@"apply"] && token.length;
    BOOL list = picker && ([op isEqual:@"open"] || [op isEqual:@"refresh"]);
    BOOL access = picker && ([op isEqual:@"ask"] || [op isEqual:@"waiting"]);
    if ((!wifi && !picker) || !(read || apply || list || access))
        return @{@"error": @"This action is unavailable."};
    if (NSThread.isMainThread) return @{@"error": @"Try again."};

    // CoreWLAN's synchronous calls cannot be cancelled. Bound the caller and never queue a late write.
    static dispatch_semaphore_t wifiIdle, bluetoothIdle;
    static dispatch_once_t once;
    dispatch_once(&once, ^{
        wifiIdle = dispatch_semaphore_create(1);
        bluetoothIdle = dispatch_semaphore_create(1);
    });
    dispatch_semaphore_t idle = wifi ? wifiIdle : bluetoothIdle;
    if (dispatch_semaphore_wait(idle, DISPATCH_TIME_NOW))
        return @{@"error": @"A request is still in progress. Try again."};
    // Joining scans first, and a router may take its time to check a password.
    int seconds = read || access ? 2 : apply && [command isEqual:@"wifi-networks"] ? 30 : 15;
    NSTimeInterval deadline = NSProcessInfo.processInfo.systemUptime + seconds;
    dispatch_semaphore_t done = dispatch_semaphore_create(0);
    __block NSDictionary *result;
    dispatch_async(dispatch_get_global_queue(QOS_CLASS_USER_INITIATED, 0), ^{
        @autoreleasepool {
            if (access && !MuoiWirelessExpired(deadline)) {
                BOOL pending = wifi ? MuoiLocationAccess(0.5) == kCLAuthorizationStatusNotDetermined
                                    : CBManager.authorization == CBManagerAuthorizationNotDetermined;
                if (pending && [op isEqual:@"ask"] && !MuoiWirelessExpired(deadline))
                    [self manageAccessForWiFi:wifi operation:op];
                result = pending ? @{@"pending": @YES} : @{};
            } else if (!access && !MuoiWirelessExpired(deadline))
                result = wifi ? [self wifi:command operation:op token:token deadline:deadline]
                              : [self bluetooth:op token:token deadline:deadline];
            dispatch_semaphore_signal(idle);
            dispatch_semaphore_signal(done);
        }
    });
    if (!MuoiWait(done, seconds))
        return MuoiWirelessTimeout();
    return result ?: MuoiWirelessTimeout();
}

@end
