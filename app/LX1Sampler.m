// The colour picker of macOS, for an extension that the user asked for a colour. macOS keeps the picture of the screen:
// only the one colour that the user clicked comes here. Blood calls this on the main thread.
#import <AppKit/AppKit.h>

@interface LX1Sampler : NSObject
+ (void)startSampling;
+ (NSString *)takeSample;
@end

static NSColorSampler *LX1SamplerOpen;
static NSString *LX1SamplerHex;
static NSUInteger LX1SamplerRound;

// Empty for no colour, as after Esc, and for one that has no red, green and blue.
static NSString *LX1SampledHex(NSColor *color) {
    NSColor *plain = [color colorUsingColorSpace:NSColorSpace.sRGBColorSpace];
    if (!plain) return @"";
    CGFloat parts[3] = {plain.redComponent, plain.greenComponent, plain.blueComponent};
    int bytes[3];
    // A colour of a wide screen can lie outside sRGB.
    for (int i = 0; i < 3; i++) bytes[i] = (int)lround(fmin(fmax(parts[i], 0), 1) * 255);
    return [NSString stringWithFormat:@"#%02X%02X%02X", bytes[0], bytes[1], bytes[2]];
}

static void LX1TakeColor(NSUInteger round, NSColor *color) {
    if (round != LX1SamplerRound) return;
    LX1SamplerHex = LX1SampledHex(color);
    LX1SamplerOpen = nil;
}

@implementation LX1Sampler

+ (void)startSampling {
    NSUInteger round = ++LX1SamplerRound;
    LX1SamplerHex = nil;
    LX1SamplerOpen = [NSColorSampler new];
    [LX1SamplerOpen showSamplerWithSelectionHandler:^(NSColor *color) {
        if (NSThread.isMainThread) LX1TakeColor(round, color);
        else dispatch_async(dispatch_get_main_queue(), ^{ LX1TakeColor(round, color); });
    }];
}

// The answer once, or nil while the user still looks for a colour.
+ (NSString *)takeSample {
    NSString *hex = LX1SamplerHex;
    LX1SamplerHex = nil;
    return hex;
}

@end
