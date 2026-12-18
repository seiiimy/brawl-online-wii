import unittest
import channel
class Channel(unittest.TestCase):
    def test_promotion(self):
        one=b"BWG1"+(1).to_bytes(4,"big")+b"v1"
        two=b"BWG1"+(2).to_bytes(4,"big")+b"v2"
        channel.validate(one,two)
        channel.validate(two,two)
        with self.assertRaises(ValueError): channel.validate(two,one)
        with self.assertRaises(ValueError): channel.validate(two,two+b"changed")
