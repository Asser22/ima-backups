import tempfile
import unittest
from pathlib import Path

from backup import copy_snapshot, verify


class BackupTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.source = self.root / "source"
        self.source.mkdir()
        self.csv = self.source / "deliverables.csv"
        self.csv.write_bytes("name,quantity\nورق,12\n".encode())
        self.snapshot = self.root / "archive"
        copy_snapshot(self.source, self.snapshot, False)

    def test_restore_matches_original(self):
        target = self.root / "restored"
        copy_snapshot(self.snapshot, target, True)
        self.assertEqual((target / self.csv.name).read_bytes(), self.csv.read_bytes())
        self.assertFalse((target / "manifest.json").exists())

    def test_tampering_blocks_restore(self):
        (self.snapshot / self.csv.name).write_bytes(b"changed")
        target = self.root / "restored"
        with self.assertRaises(ValueError):
            copy_snapshot(self.snapshot, target, True)
        self.assertFalse(target.exists())

    def test_added_or_missing_table(self):
        other = self.snapshot / "unexpected.csv"
        other.write_bytes(b"surprise")
        with self.assertRaises(ValueError):
            verify(self.snapshot)
        other.unlink()
        (self.snapshot / self.csv.name).unlink()
        with self.assertRaises(ValueError):
            verify(self.snapshot)

    def test_existing_destination_is_preserved(self):
        with self.assertRaises(ValueError):
            copy_snapshot(self.snapshot, self.source, True)

    def test_symlinks_are_rejected(self):
        (self.source / "link.csv").symlink_to(self.csv)
        with self.assertRaises(ValueError):
            copy_snapshot(self.source, self.root / "second", False)
