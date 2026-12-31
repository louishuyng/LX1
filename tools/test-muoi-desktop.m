// clang -std=c23 -fobjc-arc -framework AppKit -framework Foundation -framework CoreServices -framework CoreBluetooth -framework CoreLocation tools/test-muoi-desktop.m -o "$TMPDIR/test-muoi-desktop"
#import <AppKit/AppKit.h>
#import <CoreBluetooth/CoreBluetooth.h>
#import <CoreLocation/CoreLocation.h>
#import <CoreServices/CoreServices.h>
#import "../app/MuoiQuit.h"
#include <assert.h>
#include <fcntl.h>
#include <unistd.h>

static OSStatus permission;
static BOOL on, ignoreWrite;
static int reads, writes, tasks;
static NSString *output;
static NSArray *arguments;
static OSType property;

static OSStatus sendFixture(const AppleEvent *event, AppleEvent *reply, AESendMode mode, SInt32 ticks) {
    assert((mode & kAEDoNotPromptForUserConsent) && (mode & kAENeverInteract));
    assert(ticks > 0 && ticks <= 600);
    AppleEvent copy;
    assert(AEDuplicateDesc(event, &copy) == noErr);
    NSAppleEventDescriptor *request = [[NSAppleEventDescriptor alloc] initWithAEDescNoCopy:&copy];
    NSAppleEventDescriptor *object = [request paramDescriptorForKeyword:keyDirectObject];
    property = [object descriptorForKeyword:keyAEKeyData].typeCodeValue;
    assert(property == 'thme' || property == 'dahd' || property == 'dahm');
    NSAppleEventDescriptor *container = [object descriptorForKeyword:keyAEContainer];
    assert([container descriptorForKeyword:keyAEKeyData].typeCodeValue == (property == 'thme' ? 'aprp' : 'dpas'));
    if (permission) return permission;
    NSAppleEventDescriptor *response = [NSAppleEventDescriptor appleEventWithEventClass:kCoreEventClass
        eventID:kAEAnswer targetDescriptor:nil returnID:kAutoGenerateReturnID transactionID:kAnyTransactionID];
    if (request.eventID == kAESetData) {
        writes++;
        if (!ignoreWrite) on = [request paramDescriptorForKeyword:keyAEData].booleanValue;
    } else {
        assert(request.eventID == kAEGetData);
        reads++;
        [response setParamDescriptor:[NSAppleEventDescriptor descriptorWithBoolean:on] forKeyword:keyDirectObject];
    }
    return AEDuplicateDesc(response.aeDesc, reply);
}

static int launches;
static BOOL quitDuringLaunch;
static NSError *launchError;
static void (^lateReply)(NSRunningApplication *, NSError *);

@interface WorkspaceFixture : NSObject
@end

@implementation WorkspaceFixture
+ (instancetype)sharedWorkspace { return [self new]; }
- (void)openApplicationAtURL:(NSURL *)url configuration:(NSWorkspaceOpenConfiguration *)config
           completionHandler:(void (^)(NSRunningApplication *, NSError *))reply {
    assert(url.isFileURL && [url.path isEqual:@"/System/Library/CoreServices/Finder.app/Contents/Applications/AirDrop.app"]);
    assert(!config.promptsUserIfNeeded && !config.allowsRunningApplicationSubstitution);
    launches++;
    if (quitDuringLaunch) {
        lateReply = reply;
        MuoiQuits = YES;
        return;
    }
    dispatch_async(dispatch_get_global_queue(0, 0), ^{
        reply(launchError ? nil : (id)[NSObject new], launchError);
    });
}
@end

static CBManagerAuthorization bluetooth;
static CLAuthorizationStatus location;
// How often a new manager still says "not determined", as macOS does until it has registered it.
static int unregistered;
static BOOL diskAccess, diskOpen, rejectPane;

@interface PermissionFixture : NSObject
@end

@implementation PermissionFixture
+ (CBManagerAuthorization)authorization { return bluetooth; }
- (CLAuthorizationStatus)authorizationStatus { return unregistered-- > 0 ? kCLAuthorizationStatusNotDetermined : location; }
@end

static int openFixture(const char *path, int flags) {
    assert(!strcmp(path, "/Users/test/Library/Application Support/com.apple.TCC"));
    assert(flags == (O_RDONLY | O_DIRECTORY | O_NOFOLLOW_ANY | O_CLOEXEC));
    assert(!diskOpen);
    diskOpen = diskAccess;
    return diskOpen ? 42 : -1;
}

static int closeFixture(int fd) {
    assert(diskOpen && fd == 42);
    diskOpen = NO;
    return 0;
}

#define NSHomeDirectory() @"/Users/test"
#define open(path, flags) openFixture(path, flags)
#define close(fd) closeFixture(fd)
#define CBManager PermissionFixture
#define CLLocationManager PermissionFixture
#define NSWorkspace WorkspaceFixture
#define AESendMessage sendFixture
#import "../app/MuoiDesktop.m"
#undef AESendMessage
#undef NSWorkspace
#undef CLLocationManager
#undef CBManager
#undef close
#undef open
#undef NSHomeDirectory

@interface DesktopFixture : MuoiDesktop
@end

@implementation DesktopFixture
+ (NSString *)run:(NSString *)path arguments:(NSArray *)args timeout:(int)seconds {
    assert(seconds == 10 || seconds == 120);
    assert(([@[@"/usr/bin/open", @"/usr/bin/pmset", @"/usr/bin/osascript"] containsObject:path]));
    tasks++;
    arguments = args;
    if ([args.firstObject hasPrefix:@"x-apple.systempreferences:"]) {
        assert([path isEqual:@"/usr/bin/open"] && seconds == 10 && args.count == 1);
        if (rejectPane) return nil;
    }
    return output;
}
@end

static NSDictionary *perform(NSString *command, NSString *op, NSString *token) {
    return [DesktopFixture perform:command operation:op token:token];
}

static void permissions(void) {
    int started = tasks, sent = writes, asked = reads;
    NSDictionary *panes = @{
        @"bluetooth-privacy": @"Privacy_Bluetooth", @"location": @"Privacy_LocationServices",
        @"automation": @"Privacy_Automation", @"full-disk": @"Privacy_AllFiles"
    };
    for (NSString *token in panes) {
        assert(perform(@"settings", @"open", token)[@"error"]);
        assert(perform(@"permission", @"apply", token)[@"error"]);
    }
    for (NSString *token in @[@"", @"wifi", @"bluetooth", @"file:///"]) {
        assert(perform(@"permission", @"guide", token)[@"error"]);
        assert(perform(@"permission", @"allowed", token)[@"error"]);
    }
    assert([perform(@"permission", @"allowed", @"bluetooth-privacy")[@"value"] isEqual:@"no"]);
    bluetooth = CBManagerAuthorizationAllowedAlways;
    assert([perform(@"permission", @"allowed", @"bluetooth-privacy")[@"value"] isEqual:@"yes"]);
    location = kCLAuthorizationStatusDenied;
    assert([perform(@"permission", @"allowed", @"location")[@"value"] isEqual:@"no"]);
    location = kCLAuthorizationStatusAuthorized;
    assert([perform(@"permission", @"allowed", @"location")[@"value"] isEqual:@"yes"]);
    unregistered = 3;
    assert([perform(@"permission", @"allowed", @"location")[@"value"] isEqual:@"yes"]);
    location = kCLAuthorizationStatusNotDetermined;
    assert([perform(@"permission", @"allowed", @"location")[@"value"] isEqual:@"no"]);
    location = kCLAuthorizationStatusAuthorized;
    assert([perform(@"permission", @"allowed", @"full-disk")[@"value"] isEqual:@"no"]);
    diskAccess = YES;
    assert([perform(@"permission", @"allowed", @"full-disk")[@"value"] isEqual:@"yes"] && !diskOpen);
    permission = errAEEventWouldRequireUserConsent;
    assert([perform(@"permission", @"allowed", @"automation") isEqual:@{@"value": @"no"}]);
    permission = errAEEventNotPermitted;
    assert([perform(@"permission", @"allowed", @"automation") isEqual:@{@"value": @"no"}]);
    permission = noErr;
    on = NO;
    assert([perform(@"permission", @"allowed", @"automation")[@"value"] isEqual:@"yes"]);
    on = YES;
    assert([perform(@"permission", @"allowed", @"automation")[@"value"] isEqual:@"yes"]);
    assert(tasks == started && writes == sent && reads == asked + 2);

    output = @"ok";
    for (NSString *token in panes) {
        NSString *url = [@"x-apple.systempreferences:com.apple.settings.PrivacySecurity.extension?" stringByAppendingString:panes[token]];
        assert([perform(@"permission", @"guide", token)[@"value"] isEqual:@"direct"]);
        assert([arguments.firstObject isEqual:url]);
    }
    rejectPane = YES;
    int before = tasks;
    assert([perform(@"permission", @"guide", @"location")[@"value"] isEqual:@"fallback"]);
    assert(tasks == before + 2 && [arguments isEqual:@[@"/System/Applications/System Settings.app"]]);
    output = nil;
    assert(perform(@"permission", @"guide", @"automation")[@"error"] && tasks == before + 4);
    assert(writes == sent && reads == asked + 2);
}

int main(void) {
    @autoreleasepool {
        permission = errAEEventWouldRequireUserConsent;
        assert([perform(@"dark-mode", @"read", @"")[@"value"] isEqual:@"Allow access"]);
        assert([perform(@"hide-menu-bar", @"read", @"")[@"value"] isEqual:@"Allow access"]);
        permission = errAEEventNotPermitted;
        assert([perform(@"hide-dock", @"read", @"")[@"settings"] isEqual:@"automation"]);
        assert([perform(@"hide-menu-bar", @"apply", @"Off")[@"settings"] isEqual:@"automation"]);
        assert(perform(@"dark-mode", @"apply", @"Off")[@"error"]);
        assert(!tasks && !writes);

        output = @"denied";
        assert([perform(@"hide-dock", @"open", @"")[@"settings"] isEqual:@"automation"]);
        assert([arguments.lastObject containsString:@"return autohide of dock preferences"]);
        output = @"true";
        assert([perform(@"dark-mode", @"open", @"Off")[@"value"] isEqual:@"On"]);
        assert([arguments.lastObject containsString:@"return dark mode of appearance preferences"]);
        assert(![arguments.lastObject containsString:@"set dark mode"]);
        output = @"false";
        assert([perform(@"hide-menu-bar", @"open", @"")[@"value"] isEqual:@"Off"]);
        assert([arguments.lastObject containsString:@"return autohide menu bar of dock preferences"]);
        assert(tasks == 3 && !writes);

        permission = noErr;
        assert([perform(@"dark-mode", @"read", @"")[@"value"] isEqual:@"Off"] && property == 'thme');
        assert(perform(@"hide-dock", @"apply", @"On")[@"error"] && property == 'dahd');
        assert(perform(@"dark-mode", @"apply", @"Allow access")[@"error"] && !writes);
        int before = reads;
        assert([perform(@"hide-dock", @"apply", @"Off")[@"value"] isEqual:@"On"]);
        assert(writes == 1 && reads == before + 2);
        ignoreWrite = YES;
        assert(perform(@"dark-mode", @"apply", @"On")[@"error"] && writes == 2);
        ignoreWrite = NO;
        assert([perform(@"dark-mode", @"apply", @"On")[@"value"] isEqual:@"Off"] && property == 'thme');
        assert([perform(@"hide-menu-bar", @"read", @"")[@"value"] isEqual:@"Off"] && property == 'dahm');
        assert(perform(@"hide-menu-bar", @"apply", @"On")[@"error"] && writes == 3);
        before = reads;
        assert([perform(@"hide-menu-bar", @"apply", @"Off")[@"value"] isEqual:@"On"] && property == 'dahm');
        assert(writes == 4 && reads == before + 2);
        assert(perform(@"settings", @"open", @"file:///")[@"error"]);
        assert(perform(@"low-power", @"read", @"")[@"error"]);
        assert(perform(@"low-power", @"apply", @"Off")[@"error"]);
        for (NSString *token in @[@"focus", @"night-shift", @"battery", @"airdrop", @"finder", @"menu-bar"]) {
            assert(perform(@"settings", @"open", token)[@"error"]);
        }
        assert(perform(@"airdrop", @"read", @"")[@"error"]);
        assert(perform(@"airdrop", @"apply", @"")[@"error"]);
        assert(!launches && tasks == 3);
        assert([perform(@"airdrop", @"open", @"") isEqual:@{}] && launches == 1);
        launchError = [NSError errorWithDomain:NSCocoaErrorDomain code:NSFileNoSuchFileError userInfo:nil];
        assert(perform(@"airdrop", @"open", @"")[@"error"] && launches == 2);
        assert(tasks == 3);

        output = @"ok";
        NSDictionary *commands = @{@"restart": @"restart", @"shut-down": @"shut down", @"log-out": @"log out",
                                   @"screen-saver": @"start current screen saver", @"sleep-displays": @"displaysleepnow"};
        for (NSString *command in commands) {
            int count = tasks;
            perform(command, @"read", @"");
            perform(command, @"open", @"");
            assert(tasks == count);
            assert(!perform(command, @"apply", @"")[@"error"] && tasks == count + 1);
            assert([arguments.lastObject containsString:commands[command]]);
        }
        for (NSString *token in @[@"wifi", @"bluetooth"]) {
            NSString *instruction = perform(@"settings", @"open", token)[@"value"];
            assert(instruction.length > 0);
            assert([arguments.firstObject hasSuffix:@"/System Settings.app"]);
        }
        output = nil;
        assert(perform(@"settings", @"open", @"wifi")[@"error"]);
        assert(perform(@"screen-saver", @"apply", @"")[@"error"]);

        assert(perform(@"permission", @"guide", @"location")[@"error"]);
        assert(perform(@"permission", @"allowed", @"automation")[@"error"]);
        dispatch_semaphore_t done = dispatch_semaphore_create(0);
        dispatch_async(dispatch_get_global_queue(0, 0), ^{
            @autoreleasepool { permissions(); }
            dispatch_semaphore_signal(done);
        });
        assert(!dispatch_semaphore_wait(done, dispatch_time(DISPATCH_TIME_NOW, 2 * NSEC_PER_SEC)));

        // A late completion after quit must not access the worker's stack.
        quitDuringLaunch = YES;
        assert(perform(@"airdrop", @"open", @"")[@"error"] && lateReply);
        lateReply((id)[NSObject new], nil);
        lateReply = nil;
        assert(perform(@"airdrop", @"open", @"")[@"error"] && launches == 3);
        MuoiQuits = NO;

        // Quitting ends a program that waits, and asks System Events for nothing more.
        on = NO;
        NSTimeInterval began = NSProcessInfo.processInfo.systemUptime;
        dispatch_after(dispatch_time(DISPATCH_TIME_NOW, 200 * NSEC_PER_MSEC), dispatch_get_global_queue(0, 0), ^{ [MuoiDesktop quitControls]; });
        assert(![MuoiDesktop run:@"/bin/sleep" arguments:@[@"4"] timeout:120]);
        assert(NSProcessInfo.processInfo.systemUptime - began < 2);
        int asked = reads, sent = writes;
        assert(perform(@"dark-mode", @"apply", @"Off")[@"error"] && reads == asked && writes == sent);
    }
}
