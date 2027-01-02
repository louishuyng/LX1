// Verify the signed bundle with and without a custom Finder icon on an invented app.
// clang -fobjc-arc -framework AppKit tools/test-logo.m -o build/test-logo && build/test-logo
#import <AppKit/AppKit.h>
#include <assert.h>

static NSString *app;

static int run(NSArray<NSString *> *words) {
    NSTask *task = [NSTask new];
    task.executableURL = [NSURL fileURLWithPath:words[0]];
    task.arguments = [words subarrayWithRange:NSMakeRange(1, words.count - 1)];
    task.standardError = NSFileHandle.fileHandleWithNullDevice;
    assert([task launchAndReturnError:nil]);
    [task waitUntilExit];
    return task.terminationStatus;
}

static BOOL custom(void) { return [NSFileManager.defaultManager fileExistsAtPath:[app stringByAppendingPathComponent:@"Icon\r"]]; }
static BOOL sealed(void) { return run(@[@"/usr/bin/codesign", @"--verify", @"--deep", app]) == 0; }

int main(void) {
    @autoreleasepool {
        NSFileManager *files = NSFileManager.defaultManager;
        NSString *root = [NSTemporaryDirectory() stringByAppendingPathComponent:NSUUID.UUID.UUIDString];
        app = [root stringByAppendingPathComponent:@"Invented.app"];
        NSString *program = [app stringByAppendingPathComponent:@"Contents/MacOS/Invented"];
        assert([files createDirectoryAtPath:program.stringByDeletingLastPathComponent withIntermediateDirectories:YES attributes:nil error:nil]);
        assert([files copyItemAtPath:@"/usr/bin/true" toPath:program error:nil]);
        NSString *resources = [app stringByAppendingPathComponent:@"Contents/Resources"];
        assert([files createDirectoryAtPath:resources withIntermediateDirectories:NO attributes:nil error:nil]);
        assert([files copyItemAtPath:@"app/AppIcon.icns" toPath:[resources stringByAppendingPathComponent:@"AppIcon.icns"] error:nil]);
        NSDictionary *about = @{@"CFBundleIdentifier": @"invented.logo", @"CFBundleExecutable": @"Invented",
                                @"CFBundlePackageType": @"APPL", @"CFBundleIconFile": @"AppIcon"};
        assert([about writeToFile:[app stringByAppendingPathComponent:@"Contents/Info.plist"] atomically:YES]);
        assert(run(@[@"/usr/bin/codesign", @"--force", @"--sign", @"-", app]) == 0 && sealed());

        assert(!custom());
        assert(run(@[@"/usr/bin/codesign", @"--verify", @"--strict", @"--deep", app]) == 0);

        // Finder stores a user icon outside the signed Contents directory.
        NSImage *icon = [NSWorkspace.sharedWorkspace iconForFile:program];
        assert(icon && [NSWorkspace.sharedWorkspace setIcon:icon forFile:app options:0] && custom() && sealed());
        assert([files removeItemAtPath:root error:nil]);
        puts("logo: ok");
    }
    return 0;
}
