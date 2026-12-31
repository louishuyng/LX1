// Called on the system commands worker. An action names both the target and the
// state shown when it was offered, so a device change invalidates the choice.
#import <Foundation/Foundation.h>
#import <CoreAudio/CoreAudio.h>

@interface MuoiSound : NSObject
+ (NSDictionary *)perform:(NSString *)command operation:(NSString *)op token:(NSString *)token;
@end

static NSDictionary *MuoiSoundChanged(void) {
    return @{@"error": @"Settings changed. Try again."};
}

static NSString *MuoiPercent(int level) {
    return [NSString stringWithFormat:@"%d%%", level];
}

// Only a matching preset from the current snapshot can request a write.
static NSDictionary *MuoiLevels(NSString *op, NSString *token, NSString *identity, float value,
                                int *target) {
    int level = (int)lroundf(value * 100);
    NSString *current = MuoiPercent(level);
    if ([op isEqual:@"read"]) return @{@"value": current};

    BOOL open = [op isEqual:@"open"];
    NSMutableArray *items = [NSMutableArray array];
    for (int n = 0; n <= 100; n += 10) {
        NSString *key = [NSString stringWithFormat:@"%@:%d:%d", identity, level, n];
        if (!open) {
            if (![token isEqual:key]) continue;
            if (level == n) return @{@"value": current};
            *target = n;
            return nil;
        }
        if (n > level && n - level < 10)
            [items addObject:@{@"title": current, @"action": @"Current"}];
        NSString *title = MuoiPercent(n);
        NSMutableDictionary *row = [@{@"title": title, @"token": key,
                                      @"action": n == level ? @"Current" : @"Use"} mutableCopy];
        if (n >= 80 && n > level)
            row[@"confirm"] = [NSString stringWithFormat:@"Raise volume to %@?", title];
        [items addObject:row];
    }
    if (!open) return MuoiSoundChanged();
    return @{@"value": current, @"items": items};
}

static AudioObjectPropertyAddress MuoiAudioProperty(AudioObjectPropertySelector selector,
                                                     AudioObjectPropertyScope scope) {
    return (AudioObjectPropertyAddress){selector, scope, kAudioObjectPropertyElementMain};
}

static BOOL MuoiAudioGet(AudioObjectID device, AudioObjectPropertyAddress property, void *data, UInt32 size) {
    UInt32 bytes = size;
    return AudioObjectGetPropertyData(device, &property, 0, NULL, &bytes, data) == noErr && bytes == size;
}

static NSString *MuoiAudioString(AudioDeviceID device, AudioObjectPropertySelector selector) {
    CFStringRef text = NULL;
    BOOL ok = MuoiAudioGet(device, MuoiAudioProperty(selector, kAudioObjectPropertyScopeGlobal), &text, sizeof text);
    NSString *value = CFBridgingRelease(text);
    return ok && value.length ? value : nil;
}

static NSString *MuoiAudioIdentity(AudioDeviceID device) {
    NSString *uid = MuoiAudioString(device, kAudioDevicePropertyDeviceUID);
    if (!uid) return nil;
    NSData *bytes = [uid dataUsingEncoding:NSUTF8StringEncoding];
    return [NSString stringWithFormat:@"%u:%@", device, [bytes base64EncodedStringWithOptions:0]];
}

static AudioDeviceID MuoiDefaultAudio(AudioObjectPropertyAddress property) {
    AudioDeviceID device = kAudioObjectUnknown;
    if (!MuoiAudioGet(kAudioObjectSystemObject, property, &device, sizeof device)) return kAudioObjectUnknown;
    return device;
}

static BOOL MuoiAudioWritable(AudioDeviceID device, AudioObjectPropertyAddress property) {
    Boolean writable = false;
    return AudioObjectIsPropertySettable(device, &property, &writable) == noErr && writable;
}

static BOOL MuoiAudioWrite(AudioDeviceID device, AudioObjectPropertyAddress property, const void *data,
                           UInt32 size, AudioObjectPropertyAddress route, AudioDeviceID expected) {
    if (!MuoiAudioWritable(device, property)) return NO;
    if (MuoiDefaultAudio(route) != expected) return NO;
    return AudioObjectSetPropertyData(device, &property, 0, NULL, size, data) == noErr;
}

static BOOL MuoiAudioAvailable(AudioDeviceID device, AudioObjectPropertyScope scope) {
    UInt32 flag;
    AudioObjectPropertyAddress alive = MuoiAudioProperty(kAudioDevicePropertyDeviceIsAlive, kAudioObjectPropertyScopeGlobal);
    AudioObjectPropertyAddress allowed = MuoiAudioProperty(kAudioDevicePropertyDeviceCanBeDefaultDevice, scope);
    return MuoiAudioGet(device, alive, &flag, sizeof flag) && flag &&
           MuoiAudioGet(device, allowed, &flag, sizeof flag) && flag;
}

static NSDictionary *MuoiAudioDevices(NSString *op, NSString *token, NSString *snapshot, AudioDeviceID current,
                                      AudioObjectPropertyAddress route, AudioObjectPropertyScope scope) {
    NSString *name = MuoiAudioString(current, kAudioObjectPropertyName);
    NSDictionary *unavailable = @{@"error": @"Can’t read sound devices."};
    if (!name) return unavailable;
    if ([op isEqual:@"read"]) return @{@"value": name};

    AudioObjectPropertyAddress all = MuoiAudioProperty(kAudioHardwarePropertyDevices, kAudioObjectPropertyScopeGlobal);
    UInt32 size = 0;
    if (AudioObjectGetPropertyDataSize(kAudioObjectSystemObject, &all, 0, NULL, &size) != noErr ||
        !size || size % sizeof(AudioDeviceID) || size > 4096 * sizeof(AudioDeviceID)) return unavailable;
    NSMutableData *buffer = [NSMutableData dataWithLength:size];
    AudioDeviceID *devices = buffer.mutableBytes;
    if (!MuoiAudioGet(kAudioObjectSystemObject, all, devices, size)) return unavailable;

    BOOL open = [op isEqual:@"open"];
    NSMutableArray *items = [NSMutableArray array];
    for (UInt32 i = 0; i < size / sizeof(AudioDeviceID); i++) {
        AudioDeviceID device = devices[i];
        if (!MuoiAudioAvailable(device, scope)) continue;
        NSString *identity = MuoiAudioIdentity(device);
        NSString *title = MuoiAudioString(device, kAudioObjectPropertyName);
        if (!identity || !title) continue;
        NSString *key = [NSString stringWithFormat:@"%@:%@", snapshot, identity];
        if (open) {
            [items addObject:@{@"title": title, @"token": key, @"action": device == current ? @"Current" : @"Use"}];
            continue;
        }
        if (![token isEqual:key]) continue;
        if (device == current) return @{@"value": name};
        if (!MuoiAudioWrite(kAudioObjectSystemObject, route, &device, sizeof device, route, current))
            return @{@"error": @"Can’t switch sound devices."};
        // Core Audio can acknowledge a change before it takes effect.
        for (int attempt = 0; attempt < 11; attempt++) {
            if (attempt) [NSThread sleepForTimeInterval:0.02];
            if (MuoiDefaultAudio(route) == device && [identity isEqual:MuoiAudioIdentity(device)])
                return @{@"value": title};
        }
        return @{@"error": @"Can’t confirm the sound device."};
    }
    if (!open) return MuoiSoundChanged();
    if (!items.count) return unavailable;
    return @{@"value": name, @"items": items};
}

static BOOL MuoiValidLevel(float value) {
    return isfinite(value) && value >= 0 && value <= 1;
}

static NSDictionary *MuoiAudioControl(NSString *op, NSString *token, NSString *snapshot, AudioDeviceID device,
                                      AudioObjectPropertyAddress route, AudioObjectPropertyScope scope, BOOL volume) {
    AudioObjectPropertyAddress property = MuoiAudioProperty(volume ? kAudioDevicePropertyVolumeScalar :
                                                            kAudioDevicePropertyMute, scope);
    NSDictionary *unavailable = @{@"value": volume ? @"Fixed volume" : @"No mute control",
                                  @"error": volume ? @"This output has no adjustable volume." : @"This device has no mute control."};
    if (![op isEqual:@"apply"] && !MuoiAudioWritable(device, property)) return unavailable;
    float scalar;
    UInt32 muted;
    int target;
    if (volume) {
        if (!MuoiAudioGet(device, property, &scalar, sizeof scalar) || !MuoiValidLevel(scalar)) return unavailable;
        NSDictionary *result = MuoiLevels(op, token, snapshot, scalar, &target);
        if (result) return result;
        scalar = target / 100.f;
        if (!MuoiAudioWrite(device, property, &scalar, sizeof scalar, route, device)) return unavailable;
    } else {
        if (!MuoiAudioGet(device, property, &muted, sizeof muted) || muted > 1) return unavailable;
        NSString *value = muted ? @"On" : @"Off";
        NSString *key = [snapshot stringByAppendingFormat:@":%@", value];
        if ([op isEqual:@"read"]) return @{@"value": value, @"token": key};
        if (![token isEqual:key]) return MuoiSoundChanged();
        muted = !muted;
        target = muted;
        if (!MuoiAudioWrite(device, property, &muted, sizeof muted, route, device)) return unavailable;
    }
    for (int attempt = 0; attempt < 11; attempt++) {
        if (attempt) [NSThread sleepForTimeInterval:0.02];
        if (MuoiDefaultAudio(route) != device) return MuoiSoundChanged();
        if (volume) {
            if (MuoiAudioGet(device, property, &scalar, sizeof scalar) && MuoiValidLevel(scalar) &&
                lroundf(scalar * 100) == target) return @{@"value": MuoiPercent(target)};
        } else if (MuoiAudioGet(device, property, &muted, sizeof muted) && muted == (UInt32)target) {
            NSString *value = muted ? @"On" : @"Off";
            return @{@"value": value, @"token": [snapshot stringByAppendingFormat:@":%@", value]};
        }
    }
    return @{@"error": volume ? @"Can’t confirm the volume." : @"Can’t confirm mute."};
}



@implementation MuoiSound
+ (NSDictionary *)perform:(NSString *)command operation:(NSString *)op token:(NSString *)token {
    NSDictionary *invalid = @{@"error": @"Command unavailable."};
    if (![op isEqual:@"read"] && ![op isEqual:@"open"] && ![op isEqual:@"apply"]) return invalid;

    BOOL picker = [command isEqual:@"audio-input"] || [command isEqual:@"audio-output"];
    BOOL volume = [command isEqual:@"volume"];
    BOOL mute = [command isEqual:@"mute-input"] || [command isEqual:@"mute-output"];
    if (!picker && !volume && !mute) return invalid;
    if (mute && [op isEqual:@"open"]) return invalid;
    BOOL input = [command isEqual:@"audio-input"] || [command isEqual:@"mute-input"];
    AudioObjectPropertyScope scope = input ? kAudioObjectPropertyScopeInput : kAudioObjectPropertyScopeOutput;
    AudioObjectPropertyAddress route = MuoiAudioProperty(input ? kAudioHardwarePropertyDefaultInputDevice :
                                                         kAudioHardwarePropertyDefaultOutputDevice,
                                                         kAudioObjectPropertyScopeGlobal);
    AudioDeviceID current = MuoiDefaultAudio(route);
    NSString *identity = current ? MuoiAudioIdentity(current) : nil;
    if (!identity) return @{@"value": input ? @"No input" : @"No output",
                            @"error": input ? @"No sound input available." : @"No sound output available."};
    NSString *snapshot = [NSString stringWithFormat:@"%@:%@", command, identity];
    if (picker) return MuoiAudioDevices(op, token, snapshot, current, route, scope);
    return MuoiAudioControl(op, token, snapshot, current, route, scope, volume);
}
@end
