"""Recent results from Sarahkittyy's Brawl Online account API."""
from unittest import TestCase, main
from unittest.mock import Mock
from accounts import Account, AccountError


def row(seat, wins, losses, mode="direct"):
    players = [dict(uid="me", displayName="Sam", wins=wins, platform="wii"),
               dict(uid="them", displayName="Sam", wins=losses)]
    return dict(mode=mode, ranked=False, players=players[::-1] if seat else players)


class Recent(TestCase):
    def setUp(self):
        self.profile = dict(uid="me", displayName="Sam", connectCode="SAM#1", emailVerified=True)
        self.account = Account(staging=True)

    def login(self, rows):
        self.account._request = Mock(side_effect=[
            dict(sessionToken="local", user=self.profile), dict(matches=rows)])
        self.account.sign_in("local@example.com", "fixture")

    def test_seats_and_scores(self):
        for seat in range(2):
            for wins in range(16):
                for losses in range(16):
                    with self.subTest(seat=seat, wins=wins, losses=losses):
                        self.setUp()
                        self.login([row(seat, wins, losses), row(1-seat, 1, 0, "unranked")])
                        self.assertEqual(self.account.record, (wins+1, losses))
                        self.assertEqual(self.account.matches[0].count("[Wii]"), 1)

    def test_filtered(self):
        self.login([None, {}, row(0, 2, 3, "ranked"), row(1, 1, 1, "room"),
                    dict(row(0, 5, 0), ranked=True), row(1, True, 0), row(1, 0, -1),
                    dict(row(0, 2, 1), players=[None, None])] + [row(0, 2, 1)] * 6)
        self.assertEqual(self.account.record, (10, 5))
        self.assertEqual(len(self.account.matches), 5)
        self.account._request = Mock(return_value={})
        with self.assertRaises(AccountError):
            self.account.refresh()
        self.assertFalse(self.account.matches)
        self.assertIsNone(self.account.record)

    def test_sign_out(self):
        self.login([row(0, 1, 0)])
        self.account._request = Mock(return_value={})
        self.account.logout()
        self.assertFalse(self.account.matches)
        self.assertIsNone(self.account.record)
        self.assertFalse(self.account._uid)


if __name__ == "__main__":
    main()
