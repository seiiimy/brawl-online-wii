"""Brawl Online by Sarahkittyy. Independent, memory-only companion session."""
import http.client
import json
import re
import unicodedata


class AccountError(Exception):
    """Safe, local messages only."""


class Account:
    def __init__(self, *, staging=False):
        self._staging = staging
        self._clear()

    def _clear(self):
        self._token = None
        self.name = self.code = self._uid = ""
        self.record = None
        self.screen = "login"
        self.matches = []
        self.contacts = []
        self.presence = None

    def rooms(self):
        """Only retain fields intended for display from the authenticated room list."""
        self.presence = None
        if self.screen != "ready" or not self._token:
            raise AccountError("Sign in to see online players.")
        page = self._request("rooms")
        def count(n):
            if type(n) is not int or not 0 <= n <= 10000000:
                raise AccountError("Player counts unavailable. Retry later.")
            return n
        def label(s):
            if not isinstance(s, str):
                return ""
            return "".join(c for c in s[:32] if c.isprintable()).strip()
        queues = page.get("queues")
        waiting = count(queues["unranked"]) if isinstance(queues,dict) and "unranked" in queues else None
        rooms = page.get("rooms")
        if not isinstance(rooms,list):
            raise AccountError("Rooms unavailable. Retry later.")
        lines = []
        for row in rooms:
            if not isinstance(row,dict) or not re.fullmatch("[A-Z]{4}",label(row.get("code"))):
                continue
            size,players = count(row.get("openSlots")),count(row.get("players"))
            if not 1 <= players <= size <= 4:
                continue
            status = "Playing" if row.get("status")=="in-game" else (
                "Open" if row.get("joinable") is True and players<size else "Closed")
            name = label(row.get("name")) or label(row.get("host"))
            lines.append(f"{label(row['code'])}   {players}/{size}   {status}   {name}")
        self.presence = count(page.get("online")),waiting,lines

    def _request(self, path, body=None):
        # Fixed destinations. Never follow redirects with a token or password.
        conn = (http.client.HTTPConnection("127.0.0.1", 18184, timeout=15) if self._staging
                else http.client.HTTPSConnection("brawlonline.net", timeout=15))
        headers = {"Content-Type": "application/json", "User-Agent": "BrawlWiiSetup/preview"}
        if self._token:
            headers["Authorization"] = "Bearer " + self._token
        try:
            conn.request("GET" if body is None else "POST", "/v1/" + path,
                         None if body is None else json.dumps(body), headers)
            response = conn.getresponse()
            if response.status == 401:
                expired = bool(self._token)
                self._clear()
                raise AccountError("Sign in again." if expired else "Check your email and password.")
            if response.status == 429:
                raise AccountError("Too many attempts. Wait before trying again.")
            if path.startswith("friends/") and response.status in (400, 404, 409):
                raise AccountError("Check the code or refresh your friends and requests.")
            if response.status not in (200, 201, 204):
                raise AccountError({
                    "auth/signup": "Check your email, password and display name or try signing in.",
                    "me/netplay": "Check email verification and try another code prefix.",
                }.get(path, "The accounts service declined the request. Try again later."))
            data = response.read(1048577)
            if len(data) > 1048576:
                raise ValueError
            result = json.loads(data) if data else {}
            if not isinstance(result, dict):
                raise ValueError
            return result
        except (OSError, http.client.HTTPException, ValueError):
            raise AccountError("Could not reach Brawl Online. Check your connection and retry.") from None
        finally:
            conn.close()

    def _profile(self, user):
        # Discard unrelated profile data, including the play key.
        if not isinstance(user, dict) or not isinstance(user.get("displayName"), str):
            raise AccountError("Could not read your profile. Try Refresh.")
        self.name = user["displayName"]
        self._uid = user.get("uid") or ""
        self.code = user.get("connectCode") or ""
        if user.get("emailVerificationRequired", True) and not user.get("emailVerified"):
            self.screen = "verify"
        else:
            self.screen = "ready" if self.code else "code"

    def sign_in(self, email, password, name=None):
        if self._token:
            raise AccountError("Sign out before switching accounts.")
        body = {"email": email.strip(), "password": password}
        if not body["email"] or not password:
            raise AccountError("Enter your email and password.")
        if name is not None:
            body["displayName"] = name.strip()
            if not 1 <= len(body["displayName"]) <= 15:
                raise AccountError("Choose a display name of 1 to 15 characters.")
        result = self._request("auth/signup" if name is not None else "auth/login", body)
        token = result.get("sessionToken")
        if not isinstance(token, str) or not token:
            raise AccountError("Brawl Online did not return a session. Try again.")
        self._token = token
        self.screen = "verify"
        self._profile(result.get("user"))
        self._history()

    def game_identity(self):
        """Fetch a fresh identity only after explicit sign-in and verification."""
        if self.screen!="ready" or not self._token or not self._uid or not self.code:
            raise AccountError("Verify your account and set up a connect code first.")
        data=self._request("me/user-json")
        def bounded(field,limit):
            value=data.get(field)
            return (isinstance(value,str) and 0<len(value)<=limit and
                    value.isascii() and value.isprintable())
        if (data.get("uid")!=self._uid or data.get("connectCode")!=self.code or
                not bounded("uid",63) or not bounded("connectCode",8) or not bounded("playKey",255)):
            raise AccountError("Game account changed or is incompatible. Sign in again.")
        return {name:data[name] for name in ("uid","connectCode","displayName","playKey","latestVersion")
                if name in data}

    def refresh(self):
        self.matches = []
        self.record = None
        self._profile(self._request("me"))
        self._history()

    def _history(self):
        self.matches = []
        self.record = None
        if self.screen != "ready":
            return
        page = self._request("me/matches")
        rows = page.get("matches")
        if not isinstance(rows, list) or not isinstance(self._uid, str) or not self._uid:
            raise AccountError("Could not read recent results. Try Refresh.")
        recent = []
        wins = losses = 0
        for match in rows:
            if not isinstance(match, dict) or match.get("mode") not in ("direct", "unranked") or match.get("ranked"):
                continue
            players = match.get("players")
            if not isinstance(players, list) or len(players) != 2:
                continue
            if any(not isinstance(p, dict) or not isinstance(p.get("displayName"), str)
                   or not isinstance(p.get("uid"), str) or not p["uid"]
                   or type(p.get("wins")) is not int or p["wins"] < 0 for p in players):
                continue
            seats = [i for i, p in enumerate(players) if p["uid"] == self._uid]
            if len(seats) != 1:
                continue
            seat = seats[0]
            wins += players[seat]["wins"]
            losses += players[1-seat]["wins"]
            names = [(p["displayName"] or "Deleted player") +
                     (" [Wii]" if p.get("platform") == "wii" else "") for p in players]
            recent.append(f"{match['mode'].title()}    {names[0]}  {players[0]['wins']} - "
                          f"{players[1]['wins']}  {names[1]}")
            if len(recent) == 5:
                break
        self.matches = recent
        self.record = (wins, losses)

    def friends(self, action="refresh", target=""):
        if self.screen != "ready":
            raise AccountError("Sign in and activate your connect code first.")
        if action == "refresh":
            page = self._request("friends")
        elif action == "send":
            # Follow Sarahkittyy's common/src/codes.rs, including full-width keys.
            raw = unicodedata.normalize("NFKC", target).strip()
            valid = re.fullmatch(r"([a-zA-Z]{2,4})#([0-9]{1,4})", raw)
            if not valid or not int(valid[2]):
                raise AccountError("Enter a connect code such as ABCD#7.")
            code = f"{valid[1].upper()}#{int(valid[2])}"
            if len(code) > 8 or code == self.code:
                raise AccountError("Enter another player's connect code, including the number.")
            page = self._request("friends/requests", {"to": code})
        elif action in ("accept", "decline"):
            if not any(group == "Incoming" and uid == target for group, uid, _, _ in self.contacts):
                raise AccountError("Select an incoming request.")
            page = self._request(f"friends/requests/{target}/{action}", {})
        else:
            raise AccountError("Unknown friend action.")
        contacts = []
        for group in ("incoming", "friends", "outgoing"):
            rows = page.get(group)
            if not isinstance(rows, list):
                raise AccountError("Could not read friends. Refresh to retry.")
            for row in rows:
                if not isinstance(row, dict) or not re.fullmatch(
                        r"[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}", str(row.get("uid"))):
                    raise AccountError("Could not read friends. Refresh to retry.")
                contacts.append((group.title(), row["uid"], str(row.get("displayName") or ""),
                                 str(row.get("connectCode") or "")))
        self.contacts = contacts

    def resend(self):
        self._request("auth/verify-email/resend", {})

    def activate(self, prefix):
        if self.screen != "code" or not re.fullmatch("[A-Za-z]{2,4}", prefix.strip()):
            raise AccountError("Choose 2 to 4 English letters after email verification.")
        self._profile(self._request("me/netplay", {"codeStart": prefix.strip().upper()}))
        self._history()

    def logout(self):
        if self._token:
            self._request("auth/logout", {})
        self._clear()
