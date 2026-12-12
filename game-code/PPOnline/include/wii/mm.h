#pragma once
namespace wii {
struct Identity {
    const char *uid, *playKey, *connectCode, *displayName;
    const char *version, *engineVersion, *game;
};
enum Request { Hello, Unranked, Direct };
// Direct takes the full-width Shift-JIS lookup bytes from the keypad.
// Returns JSON length excluding NUL, or zero. Discard the buffer on failure.
unsigned encode(char* out, unsigned capacity, const Identity& id, Request kind,
                const char* lan, const unsigned char* code, unsigned count);
}
