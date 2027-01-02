// Which key events of a field go on to macOS, so that it can change the input source.
#include "../app/LX1Source.h"
#include <assert.h>

static NSDictionary *key(int code, int mods, BOOL on) {
    return @{ (__bridge NSString *)kHISymbolicHotKeyCode: @(code), (__bridge NSString *)kHISymbolicHotKeyModifiers: @(mods),
              (__bridge NSString *)kHISymbolicHotKeyEnabled: @(on) };
}

int main(void) {
    const NSEventModifierFlags cmd = NSEventModifierFlagCommand, ctrl = NSEventModifierFlagControl, opt = NSEventModifierFlagOption,
        shift = NSEventModifierFlagShift, fn = NSEventModifierFlagFunction, caps = NSEventModifierFlagCapsLock,
        pad = NSEventModifierFlagNumericPad;
    // The two that macOS starts with, two a person set, one that is off, and ↑ alone, which no list should take.
    LX1LearnClaims(@[ key(49, controlKey, YES), key(49, controlKey | optionKey, YES), key(49, cmdKey, YES), key(105, kEventKeyModifierFnMask, YES),
                      key(38, controlKey, NO), key(126, kEventKeyModifierFnMask, YES), key(65535, 0, YES) ]);
    assert(LX1ClaimedCount == 6 && LX1HasClaims);

    assert(LX1KeyGoesOn(true, ctrl, 49) && LX1KeyGoesOn(true, ctrl | opt, 49));
    assert(LX1KeyGoesOn(true, cmd, 49) && LX1KeyGoesOn(true, fn, 105));
    assert(LX1KeyGoesOn(true, ctrl | caps, 49));
    // A search and Vim commands stay on Latin keys.
    assert(!LX1KeyGoesOn(false, ctrl, 49) && !LX1KeyGoesOn(false, ctrl | opt, 49) && !LX1KeyGoesOn(false, fn, 105));
    // The keys of LX1 and what is typed go to LX1 alone: ⌃J, ⌃K, ⌘/, ⌘↵, a letter, ⇧ and a letter, ⌥ and a letter, space, arrows.
    assert(!LX1KeyGoesOn(true, ctrl, 38) && !LX1KeyGoesOn(true, ctrl, 40) && !LX1KeyGoesOn(true, cmd, 44) && !LX1KeyGoesOn(true, cmd, 36));
    assert(!LX1KeyGoesOn(true, 0, 0) && !LX1KeyGoesOn(true, shift, 0) && !LX1KeyGoesOn(true, opt, 14) && !LX1KeyGoesOn(true, 0, 49));
    assert(!LX1KeyGoesOn(true, fn | pad, 126) && !LX1KeyGoesOn(true, ctrl | shift, 49) && !LX1KeyGoesOn(true, ctrl | opt | cmd | shift, 25));

    // Modifier keys, Caps Lock and the Globe key among them, go on in such a field only.
    assert(LX1ModifierGoesOn(true, ctrl) && LX1ModifierGoesOn(true, 0) && LX1ModifierGoesOn(true, caps) && LX1ModifierGoesOn(true, fn));
    assert(LX1ModifierGoesOn(false, 0));
    assert(!LX1ModifierGoesOn(false, ctrl) && !LX1ModifierGoesOn(false, caps) && !LX1ModifierGoesOn(false, 0));
    // ⌃⌥ went down in a note that is gone before they go up. macOS hears of both, and then of nothing more.
    assert(LX1ModifierGoesOn(true, ctrl | opt) && LX1ModifierGoesOn(false, ctrl) && LX1ModifierGoesOn(false, 0) && !LX1ModifierGoesOn(false, ctrl));

    // Typing and search never wait for the list of macOS, also when it has to be read again.
    LX1HasClaims = false;
    assert(!LX1KeyGoesOn(true, 0, 0) && !LX1KeyGoesOn(true, shift, 0) && !LX1KeyGoesOn(true, fn | pad, 126));
    assert(!LX1KeyGoesOn(false, ctrl, 49) && !LX1ModifierGoesOn(false, ctrl) && LX1ModifierGoesOn(true, shift) && !LX1HasClaims);
    puts("source keys: what belongs to macOS goes on, in a field that follows the input source only");
}
