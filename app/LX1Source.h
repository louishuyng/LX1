// macOS changes the input source from key events that an app hands on to it, and Blood 0.0.22 keeps them for itself.
// So in a field that follows the input source, the modifier keys and the keys macOS has claimed go to macOS as well.
#pragma once
#import <Carbon/Carbon.h>
#import <Cocoa/Cocoa.h>
#include <sys/stat.h>

// `active` of a text cursor in such a field. Any other field says 1 and stays on Latin keys.
enum { LX1Follows = 2, LX1MostClaimed = 512 };

static uint64_t LX1Claimed[LX1MostClaimed];
static size_t LX1ClaimedCount;
// The list takes macOS 4 ms, so it is read again only after macOS has saved a change. `LX1ClaimsOf` is when that was.
static bool LX1HasClaims;
static struct timespec LX1ClaimsOf;
// A modifier went down and macOS knows of it.
static bool LX1ModifierTold;
// macOS left a claimed key to the view.
static bool LX1KeyLeft;

static inline uint64_t LX1KeyOf(NSEventModifierFlags flags, unsigned short code) {
    return (uint64_t)code << 32 | (flags & NSEventModifierFlagCommand ? cmdKey : 0) | (flags & NSEventModifierFlagShift ? shiftKey : 0)
        | (flags & NSEventModifierFlagOption ? optionKey : 0) | (flags & NSEventModifierFlagControl ? controlKey : 0)
        | (flags & NSEventModifierFlagFunction ? kEventKeyModifierFnMask : 0);
}

static inline struct timespec LX1ClaimsTime(void) {
    static NSString *file;
    if (!file) file = [NSHomeDirectory() stringByAppendingPathComponent:@"Library/Preferences/com.apple.symbolichotkeys.plist"];
    struct stat about;
    return stat(file.fileSystemRepresentation, &about) ? (struct timespec){ 0 } : about.st_mtimespec;
}

static inline void LX1LearnClaims(NSArray<NSDictionary *> *keys) {
    LX1ClaimedCount = 0;
    LX1HasClaims = true;
    LX1ClaimsOf = LX1ClaimsTime();
    for (NSDictionary *key in keys) {
        if (LX1ClaimedCount == LX1MostClaimed) return;
        if (![key[(__bridge NSString *)kHISymbolicHotKeyEnabled] boolValue]) continue;
        uint64_t code = [key[(__bridge NSString *)kHISymbolicHotKeyCode] unsignedShortValue];
        LX1Claimed[LX1ClaimedCount++] = code << 32 | [key[(__bridge NSString *)kHISymbolicHotKeyModifiers] unsignedIntValue];
    }
}

static inline void LX1ReadClaims(void) {
    struct timespec now = LX1ClaimsTime();
    if (LX1HasClaims && now.tv_sec == LX1ClaimsOf.tv_sec && now.tv_nsec == LX1ClaimsOf.tv_nsec) return;
    CFArrayRef list = NULL;
    if (CopySymbolicHotKeys(&list) == noErr) LX1LearnClaims(CFBridgingRelease(list));
}

// Letters with or without Shift and the arrows alone are never a shortcut of macOS.
static inline bool LX1MayBeClaimed(NSEventModifierFlags flags) {
    return flags & (NSEventModifierFlagCommand | NSEventModifierFlagOption | NSEventModifierFlagControl)
        || (flags & NSEventModifierFlagFunction && !(flags & NSEventModifierFlagNumericPad));
}

static inline bool LX1KeyGoesOn(bool follows, NSEventModifierFlags flags, unsigned short code) {
    if (!follows || !LX1MayBeClaimed(flags)) return false;
    LX1ReadClaims();
    uint64_t key = LX1KeyOf(flags, code);
    for (size_t i = 0; i < LX1ClaimedCount; i++) if (LX1Claimed[i] == key) return true;
    return false;
}

// macOS changes the source when the last modifier goes up, so it hears of that even if the field is gone by then.
static inline bool LX1ModifierGoesOn(bool follows, NSEventModifierFlags flags) {
    bool goes = follows || LX1ModifierTold;
    LX1ModifierTold = goes && flags & (NSEventModifierFlagCommand | NSEventModifierFlagShift | NSEventModifierFlagOption
                                       | NSEventModifierFlagControl | NSEventModifierFlagFunction);
    if (LX1ModifierTold && LX1MayBeClaimed(flags)) LX1ReadClaims();
    return goes;
}
