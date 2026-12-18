import unittest
from unittest.mock import Mock
from accounts import Account, AccountError

class Presence(unittest.TestCase):
    def setUp(self):
        self.account=Account(staging=True)
        self.account._request=Mock()
        self.account.screen="ready"
        self.account._token="test"

    def test_display(self):
        a=self.account
        a._request.return_value=dict(online=34,queues=dict(unranked=5), rooms=[
            dict(code="KFQB",players=2,openSlots=4,host="Red\n",joinable=True,uids=["hidden"]),
            dict(code="JQPD",players=2,openSlots=2,name="Test",status="in-game"),
            dict(code="?",players=2,openSlots=4)])
        a.rooms()
        a._request.assert_called_once_with("rooms")
        self.assertEqual(a.presence,(34,5,["KFQB   2/4   Open   Red","JQPD   2/2   Playing   Test"]))
        a._clear()
        self.assertIsNone(a.presence)
        with self.assertRaises(AccountError): a.rooms()
        self.assertEqual(a._request.call_count,1)

    def test_no_false_zero_or_stale_data(self):
        a=self.account
        a._request.return_value=dict(online=0,rooms=[])
        a.rooms()
        self.assertEqual(a.presence,(0,None,[]))
        for bad in [False,-1,None,"25",10000001]:
            a._request.return_value=dict(online=bad,rooms=[])
            with self.assertRaises(AccountError): a.rooms()
            self.assertIsNone(a.presence)
        a._request.side_effect=AccountError("offline")
        with self.assertRaises(AccountError): a.rooms()
        self.assertIsNone(a.presence)
