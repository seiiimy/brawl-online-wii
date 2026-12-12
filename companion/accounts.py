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
        self.name = self.code = ""
        self.screen = "login"
        self.matches = []
        self.contacts = []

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

    def refresh(self):
        self._profile(self._request("me"))
        self.matches = []
        if self.screen == "ready":
            page = self._request("me/matches")
            for match in page.get("matches", []):
                if match.get("mode") not in ("direct", "unranked") or match.get("ranked"):
                    continue
                players = match.get("players", [])
                if len(players) != 2:
                    continue
                names = [p["displayName"] + (" [Wii]" if p.get("platform") == "wii" else "")
                         for p in players]
                self.matches.append(f"{match['mode'].title()}    {names[0]}  {players[0]['wins']} - "
                                    f"{players[1]['wins']}  {names[1]}")
                if len(self.matches) == 5:
                    break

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

    def logout(self):
        if self._token:
            self._request("auth/logout", {})
        self._clear()
