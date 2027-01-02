// The colour of a click becomes hex, and only the last request answers. Never shows the picker:
// clang -fobjc-arc -framework AppKit tools/test-sampler.m -o build/test-sampler && build/test-sampler
#import "../app/LX1Sampler.m"
#include <assert.h>

int main(void) {
    @autoreleasepool {
        assert([LX1SampledHex([NSColor colorWithSRGBRed:0.2 green:0.4 blue:0.6 alpha:1]) isEqual:@"#336699"]);
        assert([LX1SampledHex(NSColor.whiteColor) isEqual:@"#FFFFFF"] && [LX1SampledHex(NSColor.blackColor) isEqual:@"#000000"]);
        assert([LX1SampledHex([NSColor colorWithDisplayP3Red:0 green:1 blue:0 alpha:1]) isEqual:@"#00FF00"]);
        assert([LX1SampledHex(nil) isEqual:@""]);
        assert(![LX1Sampler takeSample]);
        LX1SamplerRound = 2;
        LX1TakeColor(1, NSColor.whiteColor);
        assert(![LX1Sampler takeSample]);
        LX1TakeColor(2, nil);
        assert([[LX1Sampler takeSample] isEqual:@""] && ![LX1Sampler takeSample]);
    }
    return 0;
}
