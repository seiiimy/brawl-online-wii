#include "wii/udp.h"
namespace wii {
bool Transport::send(const void* bytes, unsigned size) {
    Phase p = state();
    if ((p != Searching && p != Playing) || !bytes || !size || size > MaxUdp) return false;
    Packet* slot = tx.reserve();
    if (!slot) return false;
    slot->size = size;
    for (unsigned i = 0; i < size; ++i) slot->bytes[i] = ((const unsigned char*)bytes)[i];
    tx.publish();
    return true;
}

bool Transport::handoff(Endpoint opponent) {
    if (state() != Searching || !opponent.valid() || server.same(opponent)) return false;
    // No previous peer's prediction may reach a new opponent.
    __atomic_store_n(&earlyReady,0u,__ATOMIC_RELEASE);
    __atomic_store_n(&hintReady,0u,__ATOMIC_RELEASE);
    peer = opponent;
    while (rx.front()) rx.pop();
    set(Switching);
    return true;
}

const Packet* Transport::receive() {
    Phase p = state();
    if (p != Playing && p != Searching) return nullptr;
    Endpoint expected = p == Playing ? peer : server;
    while (Packet* slot = rx.front()) {
        if (slot->source.same(expected)) return slot;
        rx.pop(); // server reply published concurrently with handoff
    }
    return nullptr;
}
}
