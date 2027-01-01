// Synthetic interfaces only. No calls to a radio or a permission manager.
#import "../app/MuoiWireless.m"
#include <assert.h>

@interface TestRadio : NSObject
@property (nonatomic) BOOL powerOn;
@property BOOL requireAdministratorForPower, requireAdministratorForAssociation;
@property BOOL joined, connected, paired, silent;
@property BOOL failWrite, skipReadback;
// What the network wants, or nil for an open one.
@property NSString *wanted;
// The next answers to `powerOn`, each with whether the radio answers at all. After the last one it is itself again.
@property NSMutableArray<NSNumber *> *moods;
@property NSInteger writes;
@property NSString *bssid, *addressString, *name;
@property NSData *ssidData;
@end

@implementation TestRadio
// 1: on, 0: off, -1: it could not be asked.
- (BOOL)powerOn {
    if (self.moods.count) {
        NSInteger mood = self.moods[0].integerValue;
        [self.moods removeObjectAtIndex:0];
        self.silent = mood < 0;
        return mood > 0;
    }
    return _powerOn;
}
- (id)configuration { return self.silent ? nil : self; }
- (BOOL)setPower:(BOOL)on error:(NSError **)error {
    self.writes++;
    if (self.failWrite) return NO;
    self.powerOn = on;
    return YES;
}
- (BOOL)associateToNetwork:(CWNetwork *)network password:(NSString *)password error:(NSError **)error {
    assert(!self.wanted == !password);
    if (self.failWrite || (self.wanted && ![self.wanted isEqual:password])) return NO;
    self.joined = YES;
    if (self.skipReadback) return YES;
    self.ssidData = network.ssidData;
    self.bssid = network.bssid;
    return YES;
}
- (BOOL)isConnected { return self.connected; }
- (BOOL)isPaired { return self.paired; }
- (IOReturn)openConnection:(id)target withPageTimeout:(BluetoothHCIPageTimeout)timeout authenticationRequired:(BOOL)auth {
    assert(!target && timeout && auth);
    self.writes++;
    if (self.failWrite) return kIOReturnError;
    self.connected = !self.skipReadback;
    return kIOReturnSuccess;
}
@end

@interface TestNetwork : NSObject
@property NSString *ssid, *bssid;
@property NSInteger rssiValue;
@property BOOL secure, work, transition, owe, ibss;
@end

@implementation TestNetwork
- (NSData *)ssidData { return [self.ssid dataUsingEncoding:NSUTF8StringEncoding]; }
- (BOOL)supportsSecurity:(CWSecurity)type {
    if (self.transition && type == kCWSecurityOWETransition) return YES;
    if (self.owe && type == kCWSecurityOWE) return YES;
    return type == (self.work ? kCWSecurityWPA2Enterprise : self.secure ? kCWSecurityWPA2Personal : kCWSecurityNone);
}
@end

@interface TestAccess : MuoiWireless
@property NSInteger prompts;
@end

@implementation TestAccess
- (void)requestAccessForWiFi:(BOOL)wifi {
    self.prompts++;
    if (wifi) self.location = (id)[TestRadio new];
    else self.bluetooth = (id)[TestRadio new];
}
@end

static void permissionLifetime(void) {
    TestAccess *access = [TestAccess new];
    assert(![access accessForWiFi:YES operation:@"waiting"].count && !access.prompts);
    assert([access accessForWiFi:YES operation:@"ask"][@"pending"]);
    assert([access accessForWiFi:YES operation:@"ask"][@"pending"] && access.prompts == 1);
    assert(![access accessForWiFi:YES operation:@"cancel"].count && !access.location);
    assert([access accessForWiFi:NO operation:@"ask"][@"pending"]);
    assert(![access accessForWiFi:YES operation:@"cancel"].count);
    assert([access accessForWiFi:NO operation:@"waiting"][@"pending"] && access.prompts == 2);
    assert(![access accessForWiFi:NO operation:@"cancel"].count && !access.bluetooth);
}

// Answers as slowly as a scan for networks.
@interface SlowWireless : MuoiWireless
@end

@implementation SlowWireless
+ (NSDictionary *)wifi:(NSString *)command operation:(NSString *)op token:(NSString *)token deadline:(NSTimeInterval)deadline {
    [NSThread sleepForTimeInterval:4];
    return @{};
}
@end

static void quitWhileItWaits(void) {
    dispatch_semaphore_t done = dispatch_semaphore_create(0);
    dispatch_async(dispatch_get_global_queue(0, 0), ^{
        [SlowWireless perform:@"wifi-networks" operation:@"open" token:@""];
        dispatch_semaphore_signal(done);
    });
    [NSThread sleepForTimeInterval:0.2];
    MuoiQuits = YES;
    assert(!dispatch_semaphore_wait(done, dispatch_time(DISPATCH_TIME_NOW, NSEC_PER_SEC)));
}

static void errorOnly(NSDictionary *answer) {
    assert([answer[@"error"] length] && !answer[@"value"] && !answer[@"settings"]);
}

static void securedRow(TestRadio *radio, NSSet *scan) {
    NSDictionary *row = MuoiNetworks((id)radio, scan, nil, nil, INFINITY)[@"items"][0];
    assert([row[@"action"] isEqual:@"Secured"] && [row[@"detail"] isEqual:@"Secured · Join in Wi-Fi settings"]);
    assert(!row[@"confirm"] && !row[@"settings"] && !row[@"token"]);
}

int main(void) {
    @autoreleasepool {
        permissionLifetime();
        assert([MuoiLocationError(kCLAuthorizationStatusDenied)[@"settings"] isEqual:@"location"]);
        assert([MuoiLocationError(kCLAuthorizationStatusRestricted)[@"settings"] isEqual:@"location"]);
        errorOnly(MuoiLocationError(kCLAuthorizationStatusNotDetermined));
        for (NSString *op in @[@"read", @"apply"]) {
            NSDictionary *removed = [MuoiWireless perform:@"bluetooth-power" operation:op token:@"On"];
            errorOnly(removed);
            assert([removed[@"error"] isEqual:@"This action is unavailable."]);
        }
        for (NSString *picker in @[@"wifi-networks", @"bluetooth-devices"]) {
            assert(![MuoiWireless perform:picker operation:@"read" token:nil].count);
            assert([MuoiWireless perform:picker operation:@"apply" token:@""][@"error"]);
        }
        TestRadio *radio = [TestRadio new];
        assert([MuoiWiFiPower((id)radio, NO, nil, INFINITY)[@"value"] isEqual:@"Off"]);
        assert(MuoiWiFiPower((id)radio, YES, @"On", INFINITY)[@"error"]);
        radio.requireAdministratorForPower = YES;
        NSDictionary *policy = MuoiWiFiPower((id)radio, YES, @"Off", INFINITY);
        assert([policy[@"error"] containsString:@"administrator"] && [policy[@"settings"] isEqual:@"wifi"]);
        assert(!radio.writes);
        radio.requireAdministratorForPower = NO;
        assert([MuoiWiFiPower((id)radio, YES, @"Off", INFINITY)[@"value"] isEqual:@"On"]);
        assert(radio.writes == 1);

        // CoreWLAN also says no when it could not ask. Only with its settings at hand is that an answer.
        TestRadio *lost = [TestRadio new];
        lost.silent = YES;
        assert(!MuoiWiFiPower((id)lost, NO, nil, INFINITY)[@"value"]);
        assert([MuoiWiFiPower((id)lost, NO, nil, INFINITY)[@"error"] containsString:@"Could not read"]);
        assert(MuoiWiFiPower((id)lost, YES, @"Off", INFINITY)[@"error"] && !lost.writes);
        lost.powerOn = YES;
        assert([MuoiWiFiPower((id)lost, NO, nil, INFINITY)[@"value"] isEqual:@"On"]);
        errorOnly(MuoiWiFiPower((id)lost, YES, @"On", INFINITY));
        assert(!lost.writes);
        lost.silent = NO;
        lost.failWrite = YES;
        errorOnly(MuoiWiFiPower((id)lost, YES, @"On", INFINITY));
        assert(lost.writes == 1);

        // A radio that says something else each time. One answer decides, and a change counts only when it can be read.
        struct { int first, next; NSString *token, *value; NSInteger writes; } asks[] = {
            { 0, 1, nil, @"Off", 0 }, { 1, 0, nil, @"On", 0 }, { -1, 1, nil, nil, 0 }, { -1, 1, @"Off", nil, 0 },
            { 1, -1, @"On", nil, 1 }, { 0, -1, @"Off", nil, 1 }, { 1, 1, @"On", nil, 1 }, { 1, 0, @"On", @"Off", 1 }, { 0, 1, @"Off", @"On", 1 },
        };
        for (size_t i = 0; i < sizeof asks / sizeof *asks; i++) {
            TestRadio *moody = [TestRadio new];
            moody.moods = [@[@(asks[i].first), @(asks[i].next)] mutableCopy];
            NSDictionary *said = MuoiWiFiPower((id)moody, asks[i].token != nil, asks[i].token, INFINITY);
            assert(!said[@"settings"]);
            assert(moody.writes == asks[i].writes && (asks[i].value ? [said[@"value"] isEqual:asks[i].value] : !said[@"value"] && [said[@"error"] length]));
        }

        TestNetwork *ap = [TestNetwork new];
        ap.ssid = @"Cà phê";
        ap.bssid = @"02:00:00:00:00:01";
        ap.rssiValue = -46;
        NSSet *scan = [NSSet setWithObject:ap];
        NSDictionary *open = MuoiNetworks((id)radio, scan, nil, nil, INFINITY)[@"items"][0];
        assert([open[@"action"] isEqual:@"Join"] && [open[@"confirm"] length]);
        assert([open[@"title"] isEqual:ap.ssid] && [open[@"detail"] containsString:@"Open"]);
        ap.transition = YES;
        securedRow(radio, scan);
        errorOnly(MuoiNetworks((id)radio, scan, open[@"token"], nil, INFINITY));
        ap.transition = NO;
        ap.owe = YES;
        securedRow(radio, scan);
        errorOnly(MuoiNetworks((id)radio, scan, open[@"token"], nil, INFINITY));
        ap.owe = NO;
        ap.work = YES;
        securedRow(radio, scan);
        errorOnly(MuoiNetworks((id)radio, scan, open[@"token"], @"invented words", INFINITY));
        ap.work = NO;
        ap.secure = YES;
        NSDictionary *keyed = MuoiNetworks((id)radio, scan, nil, nil, INFINITY)[@"items"][0];
        assert([keyed[@"action"] isEqual:@"Connect"] && [keyed[@"detail"] isEqual:@"Secured"] && [keyed[@"token"] length]);
        assert(!keyed[@"confirm"] && ![keyed[@"token"] containsString:@"\n"]);
        errorOnly(MuoiNetworks((id)radio, scan, open[@"token"], nil, INFINITY));
        // Without a password nothing is asked of the radio, and a wrong one joins nothing.
        errorOnly(MuoiNetworks((id)radio, scan, keyed[@"token"], nil, INFINITY));
        errorOnly(MuoiNetworks((id)radio, scan, keyed[@"token"], @"", INFINITY));
        radio.wanted = @"invented words";
        NSDictionary *wrong = MuoiNetworks((id)radio, scan, keyed[@"token"], @"more words", INFINITY);
        errorOnly(wrong);
        assert([wrong[@"error"] containsString:@"password"] && !radio.joined);
        TestRadio *home = [TestRadio new];
        home.wanted = @"invented words";
        assert([MuoiNetworks((id)home, scan, keyed[@"token"], @"invented words", INFINITY)[@"value"] isEqual:@"Connected"]);
        assert(home.joined);
        radio.wanted = nil;
        NSString *old = MuoiWirelessToken(ap.bssid, ap.ssidData, @"Open settings");
        errorOnly(MuoiNetworks((id)radio, scan, old, nil, INFINITY));
        ap.secure = NO;
        errorOnly(MuoiNetworks((id)radio, scan, old, nil, INFINITY));
        errorOnly(MuoiNetworks((id)radio, [NSSet setWithObject:[TestNetwork new]], nil, nil, INFINITY));
        radio.requireAdministratorForAssociation = YES;
        policy = MuoiNetworks((id)radio, scan, open[@"token"], nil, INFINITY);
        assert([policy[@"error"] containsString:@"administrator"] && [policy[@"settings"] isEqual:@"wifi"]);
        radio.requireAdministratorForAssociation = NO;
        radio.silent = YES;
        errorOnly(MuoiNetworks((id)radio, scan, open[@"token"], nil, INFINITY));
        radio.silent = NO;
        assert(MuoiNetworks((id)radio, scan, open[@"token"], nil, 0)[@"error"]);
        assert(!radio.joined);
        radio.failWrite = YES;
        errorOnly(MuoiNetworks((id)radio, scan, open[@"token"], nil, INFINITY));
        radio.failWrite = NO;
        radio.skipReadback = YES;
        errorOnly(MuoiNetworks((id)radio, scan, open[@"token"], nil, INFINITY));
        radio.skipReadback = NO;
        assert([MuoiNetworks((id)radio, scan, open[@"token"], nil, INFINITY)[@"value"] isEqual:@"Connected"]);
        assert(radio.joined);
        NSDictionary *current = MuoiNetworks((id)radio, scan, nil, nil, INFINITY)[@"items"][0];
        assert([current[@"action"] isEqual:@"Current"] && !current[@"confirm"]);
        ap.secure = YES;
        current = MuoiNetworks((id)radio, scan, nil, nil, INFINITY)[@"items"][0];
        assert([current[@"action"] isEqual:@"Current"] && [current[@"detail"] isEqual:@"Secured"]);
        ap.secure = NO;
        TestNetwork *stronger = [TestNetwork new];
        stronger.ssid = ap.ssid;
        stronger.bssid = @"02:00:00:00:00:03";
        stronger.rssiValue = -30;
        NSSet *mixed = [NSSet setWithObjects:ap, stronger, [TestNetwork new], nil];
        NSArray *rows = MuoiNetworks((id)radio, mixed, nil, nil, INFINITY)[@"items"];
        assert(rows.count == 1 && [rows[0][@"action"] isEqual:@"Current"]);
        assert(MuoiNetworks((id)radio, mixed, open[@"token"], nil, INFINITY)[@"error"]);
        stronger.secure = YES;
        assert([MuoiNetworks((id)radio, mixed, nil, nil, INFINITY)[@"items"] count] == 2);

        radio.name = @"Headphones";
        radio.addressString = @"02-00-00-00-00-02";
        radio.paired = YES;
        NSDictionary *device = MuoiDevices(@[radio], nil, INFINITY)[@"items"][0];
        assert([device[@"action"] isEqual:@"Connect"]);
        radio.paired = NO;
        assert(MuoiDevices(@[radio], device[@"token"], INFINITY)[@"error"]);
        radio.paired = YES;
        radio.connected = YES;
        assert(MuoiDevices(@[radio], device[@"token"], INFINITY)[@"error"]);
        assert(radio.writes == 1);
        radio.connected = NO;
        radio.failWrite = YES;
        errorOnly(MuoiDevices(@[radio], device[@"token"], INFINITY));
        radio.failWrite = NO;
        radio.skipReadback = YES;
        errorOnly(MuoiDevices(@[radio], device[@"token"], INFINITY));
        radio.skipReadback = NO;
        assert(MuoiDevices(@[radio], device[@"token"], INFINITY)[@"value"]);
        assert(radio.connected && radio.writes == 4);
        quitWhileItWaits();
    }
}
