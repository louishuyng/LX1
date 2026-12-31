// The system worker calls this off the main thread, after confirming session actions.
#import <AppKit/AppKit.h>
#import <CoreBluetooth/CoreBluetooth.h>
#import <CoreLocation/CoreLocation.h>
#import <CoreServices/CoreServices.h>
#import "MuoiLocation.h"
#import "MuoiQuit.h"
#include <fcntl.h>
#include <unistd.h>

@interface MuoiDesktop : NSObject
+ (NSDictionary *)perform:(NSString *)command operation:(NSString *)op token:(NSString *)token;
+ (void)quitControls;
@end

@implementation MuoiDesktop

// The main thread says it before it waits for the worker of the system commands.
+ (void)quitControls { MuoiQuits = YES; }

+ (NSString *)run:(NSString *)path arguments:(NSArray *)args timeout:(int)seconds {
    NSTask *task = [NSTask new];
    task.executableURL = [NSURL fileURLWithPath:path];
    task.arguments = args;
    task.environment = @{};
    task.standardInput = NSFileHandle.fileHandleWithNullDevice;
    task.standardError = NSFileHandle.fileHandleWithNullDevice;
    NSPipe *pipe = [path isEqual:@"/usr/bin/osascript"] ? [NSPipe pipe] : nil;
    task.standardOutput = pipe ?: (id)NSFileHandle.fileHandleWithNullDevice;
    dispatch_semaphore_t done = dispatch_semaphore_create(0);
    task.terminationHandler = ^(NSTask *__unused child) { dispatch_semaphore_signal(done); };
    if (MuoiQuits || ![task launchAndReturnError:nil]) return nil;
    if (!MuoiWait(done, seconds)) {
        [task terminate];
        return nil;
    }
    if (task.terminationReason != NSTaskTerminationReasonExit || task.terminationStatus != 0) return nil;
    if (!pipe) return @"ok";

    // The scripts return one short word. Never wait for an inherited pipe to close.
    int fd = pipe.fileHandleForReading.fileDescriptor;
    if (fcntl(fd, F_SETFL, O_NONBLOCK) == -1) return nil;
    char bytes[32];
    ssize_t n = read(fd, bytes, sizeof bytes);
    if (n < 0 || n == sizeof bytes) return nil;
    NSString *answer = [[NSString alloc] initWithBytes:bytes length:n encoding:NSUTF8StringEncoding];
    return [answer stringByTrimmingCharactersInSet:NSCharacterSet.whitespaceAndNewlineCharacterSet];
}

+ (NSDictionary *)denied {
    return @{@"error": @"Allow Muỗi to control System Events", @"settings": @"automation"};
}

// SystemEvents.sdef: dark mode of appearance preferences; autohide and autohide menu bar of dock preferences.
+ (NSAppleEventDescriptor *)property:(OSType)code of:(NSAppleEventDescriptor *)container {
    NSAppleEventDescriptor *record = [NSAppleEventDescriptor recordDescriptor];
    [record setDescriptor:[NSAppleEventDescriptor descriptorWithTypeCode:cProperty] forKeyword:keyAEDesiredClass];
    [record setDescriptor:container forKeyword:keyAEContainer];
    [record setDescriptor:[NSAppleEventDescriptor descriptorWithEnumCode:formPropertyID] forKeyword:keyAEKeyForm];
    [record setDescriptor:[NSAppleEventDescriptor descriptorWithTypeCode:code] forKeyword:keyAEKeyData];
    return [record coerceToDescriptorType:typeObjectSpecifier];
}

+ (NSDictionary *)preference:(NSAppleEventDescriptor *)object set:(NSNumber *)value passive:(BOOL)passive {
    NSAppleEventDescriptor *target = [NSAppleEventDescriptor descriptorWithBundleIdentifier:@"com.apple.systemevents"];
    NSAppleEventDescriptor *event = [NSAppleEventDescriptor appleEventWithEventClass:kAECoreSuite
        eventID:value ? kAESetData : kAEGetData targetDescriptor:target
        returnID:kAutoGenerateReturnID transactionID:kAnyTransactionID];
    [event setParamDescriptor:object forKeyword:keyDirectObject];
    if (value) [event setParamDescriptor:[NSAppleEventDescriptor descriptorWithBoolean:value.boolValue] forKeyword:keyAEData];

    if (MuoiQuits) return @{@"error": @"System Events did not respond"};
    // Apply the no-prompt flag to the event itself, even if access changed since the row appeared.
    AppleEvent reply = {typeNull, NULL};
    OSStatus status = AESendMessage(event.aeDesc, &reply,
        kAEWaitReply | kAENeverInteract | kAEDoNotPromptForUserConsent, 3 * 60);
    NSAppleEventDescriptor *result = [[NSAppleEventDescriptor alloc] initWithAEDescNoCopy:&reply];
    if (status == noErr) status = [result paramDescriptorForKeyword:keyErrorNumber].int32Value;
    if (status == errAEEventNotPermitted || status == errAEEventWouldRequireUserConsent || status == procNotFound) {
        if (passive) {
            if (status == errAEEventNotPermitted) return @{@"value": @"Allow access", @"settings": @"automation"};
            return @{@"value": @"Allow access"};
        }
        if (status == errAEEventNotPermitted) return [self denied];
        return @{@"value": @"Allow access", @"error": @"Open the command to check access"};
    }
    if (status != noErr) return @{@"error": @"System Events did not respond"};
    if (value) return @{};
    NSAppleEventDescriptor *state = [[result paramDescriptorForKeyword:keyDirectObject] coerceToDescriptorType:typeBoolean];
    if (!state) return @{@"error": @"Could not read the setting"};
    return @{@"value": state.booleanValue ? @"On" : @"Off"};
}

+ (NSDictionary *)toggle:(OSType)code expected:(NSString *)expected {
    NSAppleEventDescriptor *group = [self property:code == 'thme' ? 'aprp' : 'dpas' of:NSAppleEventDescriptor.nullDescriptor];
    NSAppleEventDescriptor *object = [self property:code of:group];
    NSDictionary *current = [self preference:object set:nil passive:!expected];
    if (!expected || current[@"error"]) return current;
    if (![expected isEqual:current[@"value"]]) {
        return @{@"value": current[@"value"], @"error": @"The setting changed. Try again"};
    }
    BOOL enable = [expected isEqual:@"Off"];
    NSDictionary *change = [self preference:object set:@(enable) passive:NO];
    if (change[@"error"]) return change;
    NSDictionary *actual = [self preference:object set:nil passive:NO];
    if (actual[@"error"]) return actual;
    if (![actual[@"value"] isEqual:enable ? @"On" : @"Off"]) {
        return @{@"value": actual[@"value"], @"error": @"The setting did not change"};
    }
    return actual;
}

// Only an explicit open or a confirmed command may ask for Automation.
+ (NSDictionary *)systemEvents:(NSString *)statement reading:(BOOL)reading {
    NSString *script = [NSString stringWithFormat:
        @"try\n tell application id \"com.apple.systemevents\"\n  %@\n end tell\n"
         " return \"ok\"\non error number n\n if n is -1743 then return \"denied\"\n error number n\nend try", statement];
    NSString *answer = [self run:@"/usr/bin/osascript" arguments:@[@"-e", script] timeout:120];
    if ([answer isEqual:@"denied"]) return [self denied];
    if (reading) {
        if ([answer isEqual:@"true"]) return @{@"value": @"On"};
        if ([answer isEqual:@"false"]) return @{@"value": @"Off"};
    } else if ([answer isEqual:@"ok"]) return @{};
    return @{@"error": @"System Events could not complete the command"};
}

+ (NSDictionary *)openAirDrop {
    NSDictionary *failure = @{@"error": @"Could not open AirDrop"};
    if (MuoiQuits) return failure;
    NSURL *url = [NSURL fileURLWithPath:@"/System/Library/CoreServices/Finder.app/Contents/Applications/AirDrop.app" isDirectory:YES];
    NSWorkspaceOpenConfiguration *config = NSWorkspaceOpenConfiguration.configuration;
    config.promptsUserIfNeeded = NO;
    config.allowsRunningApplicationSubstitution = NO;
    dispatch_semaphore_t done = dispatch_semaphore_create(0);
    __block BOOL opened = NO;
    [NSWorkspace.sharedWorkspace openApplicationAtURL:url configuration:config completionHandler:^(NSRunningApplication *app, NSError *error) {
        opened = app != nil && !error;
        dispatch_semaphore_signal(done);
    }];
    return MuoiWait(done, 10) && opened ? @{} : failure;
}

+ (NSDictionary *)openSettings:(NSString *)value {
    if (![self run:@"/usr/bin/open" arguments:@[@"/System/Applications/System Settings.app"] timeout:10]) {
        return @{@"error": @"Could not open System Settings"};
    }
    return @{@"value": value};
}

+ (BOOL)allowed:(NSString *)token {
    if ([token isEqual:@"bluetooth-privacy"]) return CBManager.authorization == CBManagerAuthorizationAllowedAlways;
    if ([token isEqual:@"location"]) return MuoiLocationAccess(0.5) == kCLAuthorizationStatusAuthorized;
    if ([token isEqual:@"automation"]) {
        // A passive read never requests consent. Both On and Off prove access.
        NSString *value = [self toggle:'thme' expected:nil][@"value"];
        return [value isEqual:@"On"] || [value isEqual:@"Off"];
    }
    if ([token isEqual:@"full-disk"]) {
        // Match Storage's has_full_access: open the directory, never its contents.
        NSString *path = [NSHomeDirectory() stringByAppendingPathComponent:@"Library/Application Support/com.apple.TCC"];
        int fd = open(path.fileSystemRepresentation, O_RDONLY | O_DIRECTORY | O_NOFOLLOW_ANY | O_CLOEXEC);
        if (fd < 0) return NO;
        close(fd);
        return YES;
    }
    return NO;
}

+ (NSDictionary *)permission:(NSString *)token operation:(NSString *)op {
    NSString *pane = @{
        @"bluetooth-privacy": @"Privacy_Bluetooth",
        @"location": @"Privacy_LocationServices",
        @"automation": @"Privacy_Automation",
        @"full-disk": @"Privacy_AllFiles"
    }[token];
    if (!pane) return @{@"error": @"Unknown setting"};
    if (NSThread.isMainThread || MuoiQuits) return @{@"error": @"Command unavailable"};
    if ([op isEqual:@"allowed"]) return @{@"value": [self allowed:token] ? @"yes" : @"no"};
    if (![op isEqual:@"guide"]) return @{@"error": @"Command unavailable"};
    NSString *url = [@"x-apple.systempreferences:com.apple.settings.PrivacySecurity.extension?" stringByAppendingString:pane];
    if ([self run:@"/usr/bin/open" arguments:@[url] timeout:10]) return @{@"value": @"direct"};
    return [self openSettings:@"fallback"];
}

+ (NSDictionary *)perform:(NSString *)command operation:(NSString *)op token:(NSString *)token {
    BOOL read = [op isEqual:@"read"], open = [op isEqual:@"open"], apply = [op isEqual:@"apply"];
    OSType code = 0;
    if ([command isEqual:@"dark-mode"]) code = 'thme';
    if ([command isEqual:@"hide-dock"]) code = 'dahd';
    if ([command isEqual:@"hide-menu-bar"]) code = 'dahm';
    if (code) {
        if (open) {
            if (code == 'thme') return [self systemEvents:@"return dark mode of appearance preferences" reading:YES];
            if (code == 'dahm') return [self systemEvents:@"return autohide menu bar of dock preferences" reading:YES];
            return [self systemEvents:@"return autohide of dock preferences" reading:YES];
        }
        if (read) return [self toggle:code expected:nil];
        if (apply && ([token isEqual:@"On"] || [token isEqual:@"Off"])) return [self toggle:code expected:token];
        return @{@"error": @"Check the setting first"};
    }
    if (open && [command isEqual:@"airdrop"]) return [self openAirDrop];
    if ([command isEqual:@"permission"] && token.length) return [self permission:token operation:op];
    if (open && [command isEqual:@"settings"] && token.length) {
        NSString *instruction = @{@"wifi": @"Choose Wi-Fi", @"bluetooth": @"Choose Bluetooth"}[token];
        return instruction ? [self openSettings:instruction] : @{@"error": @"Unknown setting"};
    }
    if (apply && [command isEqual:@"sleep-displays"]) {
        if ([self run:@"/usr/bin/pmset" arguments:@[@"displaysleepnow"] timeout:10]) return @{};
        return @{@"error": @"Could not put the displays to sleep"};
    }
    if (apply && command.length) {
        NSString *statement = @{@"screen-saver": @"start current screen saver", @"restart": @"restart",
                                @"shut-down": @"shut down", @"log-out": @"log out"}[command];
        if (statement) return [self systemEvents:statement reading:NO];
    }
    return @{@"error": @"Command unavailable"};
}
@end
