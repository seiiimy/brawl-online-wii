"""Companion Direct codes against Sarahkittyy's rules. No network."""
import unittest
from unittest.mock import Mock

from accounts import Account, AccountError


class Friends(unittest.TestCase):
    def setUp(self):
        self.user = Account(staging=True)
        self.user.screen = "ready"
        self.user.code = "SELF#1"
        self.user._request = Mock(return_value=dict(friends=[], incoming=[], outgoing=[]))

    def test_normalize(self):
        for raw, expected in (("  abcd#0007 ", "ABCD#7"), ("\uff21\uff22\uff03\uff11", "AB#1"),
                              ("abc#9999", "ABC#9999")):
            self.user.friends("send", raw)
            self.user._request.assert_called_with("friends/requests", {"to": expected})

    def test_reject_without_sending(self):
        for code in ("a#1","abcde#1","abcd#1000","abc#0000","abc#00001","self#0001","aa#-1"):
            with self.assertRaises(AccountError):
                self.user.friends("send", code)
        for action in ("accept", "decline", "unknown"):
            with self.assertRaises(AccountError):
                self.user.friends(action, "missing")
        self.user._request.assert_not_called()

    def test_untrusted_response(self):
        self.user._request.return_value["incoming"].append({"uid": "../me"})
        with self.assertRaises(AccountError):
            self.user.friends()
        self.assertFalse(self.user.contacts)


if __name__ == "__main__":
    unittest.main()
