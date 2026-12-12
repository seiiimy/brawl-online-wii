#pragma once
#include "wii/lobby.h"
#include "ppom.h"
namespace wii {
// Call only after filling a fresh SS_LOBBY session with the ticket's validated
// rules and accounts. The caller owns PPOM and the scene transition.
bool stageSession(const Lobby& lobby, PPOM::Session& session);
}
