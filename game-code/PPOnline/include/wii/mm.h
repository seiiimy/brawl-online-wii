#pragma once
namespace wii {
struct Identity {
    const char *uid, *playKey, *connectCode, *displayName;
    const char *version, *engineVersion, *game;
    // Optional lower-case hex Ed25519 public key. Never include the private seed.
    const char *chatKey = nullptr;
};
enum Request { Hello, Unranked, Direct };
// Encode a normalized ASCII connect code into caller-owned bytes. Zero on failure.
unsigned lookupBytes(const char* code, unsigned char* out, unsigned capacity);
// Direct takes the full-width Shift-JIS lookup bytes from the keypad.
// Returns JSON length excluding NUL, or zero. Discard the buffer on failure.
unsigned encode(char* out, unsigned capacity, const Identity& id, Request kind,
                const char* lan, const unsigned char* code, unsigned count);
}
