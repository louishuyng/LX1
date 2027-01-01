// The logo in Finder follows the mascot, and the signature check of the updater still passes. Uses an invented app:
// clang -fobjc-arc -framework AppKit tools/test-logo.m -o build/test-logo && build/test-logo
#import "../app/MuoiLogo.m"
#include <assert.h>
#include <sys/stat.h>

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
static long changed(void) {
    struct stat info;
    assert(stat([app stringByAppendingPathComponent:@"Icon\r"].fileSystemRepresentation, &info) == 0);
    return info.st_ctimespec.tv_sec * 1000000000L + info.st_ctimespec.tv_nsec;
}

int main(void) {
    @autoreleasepool {
        NSFileManager *files = NSFileManager.defaultManager;
        NSString *root = [NSTemporaryDirectory() stringByAppendingPathComponent:NSUUID.UUID.UUIDString];
        app = [root stringByAppendingPathComponent:@"Invented.app"];
        NSString *program = [app stringByAppendingPathComponent:@"Contents/MacOS/Invented"];
        assert([files createDirectoryAtPath:program.stringByDeletingLastPathComponent withIntermediateDirectories:YES attributes:nil error:nil]);
        assert([files copyItemAtPath:@"/usr/bin/true" toPath:program error:nil]);
        NSDictionary *about = @{@"CFBundleIdentifier": @"invented.logo", @"CFBundleExecutable": @"Invented", @"CFBundlePackageType": @"APPL"};
        assert([about writeToFile:[app stringByAppendingPathComponent:@"Contents/Info.plist"] atomically:YES]);
        assert(run(@[@"/usr/bin/codesign", @"--force", @"--sign", @"-", app]) == 0 && sealed());

        NSString *swamp = @"art/punk/M69-app.svg", *vein = @"art/punk/M68-app.svg";
        for (NSString *name in @[@"M66", @"M67", @"M68", @"M69", @"M70"]) {
            NSImage *logo = MuoiLogoImage([NSString stringWithFormat:@"art/punk/%@-app.svg", name]);
            assert(logo.representations.count == 10);
            NSUInteger ground[4], corner[4];
            NSBitmapImageRep *large = (NSBitmapImageRep *)logo.representations.lastObject;
            [large getPixel:ground atX:512 y:140];
            [large getPixel:corner atX:4 y:4];
            assert(large.pixelsWide == 1024 && ground[0] == 0x14 && ground[1] == 0x14 && ground[2] == 0x14 && ground[3] == 255 && corner[3] == 0);
        }

        // Blood has the logo of the bundle, and nothing is written.
        assert(!MuoiWear(@"", app, @"") && !custom() && !MuoiLogoWorn(app));
        assert(MuoiWear(swamp, app, @"M69 1") && custom() && sealed() && [MuoiLogoWorn(app) isEqual:@"M69 1"]);
        long first = changed();
        assert(!MuoiWear(swamp, app, @"M69 1") && changed() == first);
        assert(MuoiWear(vein, app, @"M68 1") && changed() != first && sealed());
        // A start that a quit cut short is done again.
        assert(setxattr(app.fileSystemRepresentation, MuoiLogoMark, "-", 1, 0, 0) == 0 && MuoiWear(vein, app, @"M68 1"));
        assert(!MuoiWear(@"art/punk/none.svg", app, @"M1 1") && [MuoiLogoWorn(app) isEqual:@"M68 1"]);
        assert(MuoiWear(@"", app, @"") && !custom() && !MuoiLogoWorn(app));
        assert(run(@[@"/usr/bin/codesign", @"--verify", @"--strict", @"--deep", app]) == 0);

        // The user's own icon stays.
        assert([NSWorkspace.sharedWorkspace setIcon:MuoiLogoImage(vein) forFile:app options:0]);
        first = changed();
        assert(!MuoiWear(swamp, app, @"M69 1") && !MuoiWear(@"", app, @"") && changed() == first);
        assert([NSWorkspace.sharedWorkspace setIcon:nil forFile:app options:0]);

        // Of several quick choices only the last one is drawn.
        [MuoiLogo wearLogo:vein on:app mark:@"M68 1"];
        [MuoiLogo wearLogo:swamp on:app mark:@"M69 1"];
        assert(![MuoiLogo logoChanged]);
        for (int i = 0; i < 100 && ![MuoiLogo logoChanged]; i++) usleep(50000);
        assert([MuoiLogoWorn(app) isEqual:@"M69 1"] && ![MuoiLogo logoChanged]);

        // An app that this user may not change keeps its logo.
        assert(MuoiWear(@"", app, @"") && chmod(app.fileSystemRepresentation, 0555) == 0);
        assert(!MuoiWear(swamp, app, @"M69 1") && !custom() && !MuoiLogoWorn(app));
        chmod(app.fileSystemRepresentation, 0755);
        assert([files removeItemAtPath:root error:nil]);
        puts("logo: ok");
    }
    return 0;
}
