import unittest
from unittest.mock import Mock
from accounts import Account, AccountError

class GameIdentity(unittest.TestCase):
    def setUp(self):
        self.account=Account(staging=True)
        self.profile={"uid":"a"*36,"connectCode":"GAME#1","displayName":"Test","playKey":"test-key"}
        self.account._request=Mock(return_value=self.profile)
        self.account._token="temporary"
        self.account._profile(dict(self.profile,emailVerified=True))

    def test_identity(self):
        self.assertEqual(self.account.game_identity(),self.profile)
        self.assertNotIn("playKey",vars(self.account))
        self.account.logout()
        with self.assertRaises(AccountError):
            self.account.game_identity()

    def test_gate(self):
        for screen in ("login","code","verify"):
            self.account.screen=screen
            with self.assertRaises(AccountError):
                self.account.game_identity()
        self.account._request.assert_not_called()

    def test_mismatch(self):
        for key,value in (("uid","another"),("connectCode","NOPE#2"),("playKey",""),
                         ("playKey","a"*256),("playKey","a\0b"),("playKey",None)):
            self.account._request.return_value=dict(self.profile,**{key:value})
            with self.assertRaises(AccountError):
                self.account.game_identity()

if __name__=="__main__":
    unittest.main()
