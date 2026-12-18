import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

import card
import guided


def locked(code=32):
    exc=OSError("private-filename")
    exc.winerror=code
    return exc


class Retry(unittest.TestCase):
    def test_failure_survives_close_without_paths(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(guided.check,"BASE",Path(folder)/"check"):
            try:
                raise locked(1117)
            except OSError as exc:
                path=guided.record_failure("Installing and checking files",exc)
            guided.record_failure("Checking card",locked(32))
            data=path.read_text(encoding="utf8")
            self.assertIn("winerror=1117",data)
            self.assertIn("Checking card",data)
            self.assertIn("test_failure_survives_close",data)
            self.assertNotIn("private-filename",data)
            self.assertEqual(len(data.splitlines()),2)

    def test_retry_uses_original_volume(self):
        guide=guided.Guide.__new__(guided.Guide)
        guide.usb=True
        guide.connect=Mock()
        volume=SimpleNamespace(root="D:/")
        with patch.object(guided,"validate_target",side_effect=ValueError("changed")), \
             patch.object(guided,"record_failure"),patch.object(guided.messagebox,"showerror"):
            guide.begin_volume(volume,True)
        guide.connect.assert_not_called()

    def setUp(self):
        self.enterContext(patch.object(card.time,"sleep"))
        self.guard=self.enterContext(patch.object(card,"guard_destination"))
        self.verify=self.enterContext(patch.object(card,"check_file",return_value=True))
        self.part=Mock()

    def publish(self):
        card.publish_windows("root",self.part,"dest","original","entry")

    def test_transient_lock_then_success(self):
        self.part.rename.side_effect=[locked(),None]
        self.publish()
        self.assertEqual(self.part.rename.call_count,2)
        self.verify.assert_called_once_with(self.part,"entry")
        self.guard.assert_called_with("root","dest","original")

    def test_stop_on_io_failure(self):
        self.part.rename.side_effect=locked(1117)
        with self.assertRaises(OSError): self.publish()
        self.part.rename.assert_called_once()

    def test_bounded_lock_retry(self):
        self.part.rename.side_effect=locked(33)
        with self.assertRaises(OSError): self.publish()
        self.assertEqual(self.part.rename.call_count,4)

    def test_swap_during_lock(self):
        self.part.rename.side_effect=locked()
        self.guard.side_effect=ValueError("drive changed")
        with self.assertRaises(ValueError): self.publish()
        self.part.rename.assert_called_once()

    def test_changed_temp_during_lock(self):
        self.part.rename.side_effect=locked()
        self.verify.return_value=False
        with self.assertRaisesRegex(OSError,"Temporary file changed"): self.publish()
        self.part.rename.assert_called_once()
