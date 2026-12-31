// Link with Foundation alone, with ARC enabled.
#import <Foundation/Foundation.h>
#import <CoreAudio/CoreAudio.h>

static UInt32 input = 11, output = 22, muted, writes, lists;
static float volume = .35f;
static BOOL writable = YES, ignoreWrite, changeRoute;
static AudioDeviceID devices[] = {11, 22, 33};

static OSStatus get(AudioObjectID device, const AudioObjectPropertyAddress *p, UInt32 *size, void *out) {
    assert(p->mElement == kAudioObjectPropertyElementMain);
    switch (p->mSelector) {
        case kAudioHardwarePropertyDevices:
            assert(*size == sizeof devices);
            memcpy(out, devices, sizeof devices);
            lists++;
            break;
        case kAudioHardwarePropertyDefaultInputDevice: *(UInt32 *)out = input; break;
        case kAudioHardwarePropertyDefaultOutputDevice: *(UInt32 *)out = output; break;
        case kAudioDevicePropertyDeviceIsAlive: *(UInt32 *)out = 1; break;
        case kAudioDevicePropertyDeviceCanBeDefaultDevice:
            *(UInt32 *)out = (p->mScope == kAudioObjectPropertyScopeInput) == (device == 11);
            break;
        case kAudioDevicePropertyDeviceUID:
        case kAudioObjectPropertyName:
            *(CFStringRef *)out = CFBridgingRetain([NSString stringWithFormat:@"Device %u", device]);
            break;
        case kAudioDevicePropertyMute:
            assert(device == (p->mScope == kAudioObjectPropertyScopeInput ? input : output));
            *(UInt32 *)out = muted;
            break;
        case kAudioDevicePropertyVolumeScalar:
            assert(device == output && p->mScope == kAudioObjectPropertyScopeOutput);
            *(float *)out = volume;
            break;
        default: abort();
    }
    return noErr;
}

static OSStatus set(AudioObjectID device, const AudioObjectPropertyAddress *p, const void *data) {
    writes++;
    assert(writable && p->mElement == kAudioObjectPropertyElementMain);
    if (ignoreWrite) return noErr;
    switch (p->mSelector) {
        case kAudioHardwarePropertyDefaultOutputDevice:
            assert(device == kAudioObjectSystemObject);
            output = *(const UInt32 *)data;
            break;
        case kAudioDevicePropertyMute:
            assert(device == input && p->mScope == kAudioObjectPropertyScopeInput);
            muted = *(const UInt32 *)data;
            break;
        case kAudioDevicePropertyVolumeScalar:
            assert(device == output && p->mScope == kAudioObjectPropertyScopeOutput);
            volume = *(const float *)data;
            break;
        default: abort();
    }
    return noErr;
}

// Replace every hardware entry point. The test links only Foundation.
static OSStatus settable(Boolean *allowed) {
    if (changeRoute) output = 22;
    *allowed = writable;
    return noErr;
}

#define AudioObjectGetPropertyData(d,p,q,b,s,v) get(d,p,s,v)
#define AudioObjectGetPropertyDataSize(d,p,q,b,s) (*(s) = sizeof devices, noErr)
#define AudioObjectIsPropertySettable(d,p,s) settable(s)
#define AudioObjectSetPropertyData(d,p,q,b,s,v) (assert((s) == 4), set(d,p,v))
#import "../app/MuoiSound.m"

static NSDictionary *run(NSString *command, NSString *op, NSString *token) {
    return [MuoiSound perform:command operation:op token:token];
}

static NSDictionary *choice(NSString *command, NSString *title) {
    for (NSDictionary *item in run(command, @"open", nil)[@"items"])
        if ([item[@"title"] isEqual:title]) return item;
    abort();
}

int main(void) {
    @autoreleasepool {
        assert([run(@"audio-output", @"read", nil)[@"value"] isEqual:@"Device 22"]);
        assert(!lists);
        assert([run(@"audio-input", @"open", nil)[@"items"] count] == 1);
        assert([run(@"audio-output", @"open", nil)[@"items"] count] == 2);
        NSString *target = choice(@"audio-output", @"Device 33")[@"token"];
        NSString *mute = run(@"mute-output", @"read", nil)[@"token"];
        NSArray *levels = run(@"volume", @"open", nil)[@"items"];
        assert(levels.count == 12 && [levels[4][@"title"] isEqual:@"35%"]);
        assert([levels[4][@"action"] isEqual:@"Current"] && !levels[4][@"token"]);
        NSString *level = choice(@"volume", @"50%")[@"token"];
        assert([choice(@"volume", @"100%")[@"confirm"] length]);
        assert(!writes && run(@"audio-input", @"apply", target)[@"error"]);
        assert([run(@"audio-output", @"apply", target)[@"value"] isEqual:@"Device 33"]);
        assert(run(@"mute-output", @"apply", mute)[@"error"]);
        assert(run(@"volume", @"apply", level)[@"error"]);
        assert(run(@"volume", @"apply", @"50")[@"error"]);
        assert(writes == 1);
        mute = run(@"mute-input", @"read", nil)[@"token"];
        assert(run(@"mute-input", @"apply", @"Off")[@"error"]);
        assert([run(@"mute-input", @"apply", mute)[@"value"] isEqual:@"On"]);
        assert(run(@"mute-input", @"apply", mute)[@"error"]);
        level = choice(@"volume", @"50%")[@"token"];
        writable = NO;
        assert([run(@"volume", @"open", nil)[@"value"] isEqual:@"Fixed volume"]);
        assert(!run(@"volume", @"open", nil)[@"items"]);
        assert([run(@"mute-input", @"read", nil)[@"value"] isEqual:@"No mute control"]);
        assert(run(@"volume", @"apply", level)[@"error"]);
        assert(writes == 2);
        writable = YES;
        assert([run(@"volume", @"apply", level)[@"value"] isEqual:@"50%"]);
        assert(run(@"volume", @"apply", level)[@"error"]);
        assert([run(@"volume", @"open", nil)[@"items"] count] == 11);
        assert([choice(@"volume", @"50%")[@"action"] isEqual:@"Current"]);
        level = choice(@"volume", @"40%")[@"token"];
        changeRoute = YES;
        assert(run(@"volume", @"apply", level)[@"error"]);
        changeRoute = NO;
        volume = NAN;
        assert(run(@"volume", @"read", nil)[@"error"]);
        assert(run(@"mute-output", @"open", nil)[@"error"]);
        assert(run(@"mute-input", @"invalid", mute)[@"error"]);
        assert(writes == 3);
        ignoreWrite = YES;
        mute = run(@"mute-input", @"read", nil)[@"token"];
        assert(run(@"mute-input", @"apply", mute)[@"error"] && writes == 4);
    }
}
