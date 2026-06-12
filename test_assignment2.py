import os
import stat
import tempfile
import unittest
from pathlib import Path

from assignment2 import (
    VersionUpdateError,
    _VERSION_TARGETS,
    _replace_in_file,
    update_build_version,
)

SCONSTRUCT_CONTENT = (
    "config.version = Version(\n"
    "    major=15,\n"
    "    minor=0,\n"
    "    point=6,\n"
    "    patch=0,\n"
    ")\n"
)

VERSION_CONTENT = (
    "ADLMSDK_VERSION_MAJOR=15\n"
    "ADLMSDK_VERSION_MINOR=0\n"
    "ADLMSDK_VERSION_POINT=6\n"
)


class ReplaceInFileTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.path = Path(self.tmpdir.name) / "SConstruct"
        self.path.write_text(SCONSTRUCT_CONTENT, encoding="utf-8")

    def tearDown(self):
        self.tmpdir.cleanup()

    def test_replaces_point_value(self):
        _replace_in_file(self.path, _VERSION_TARGETS["SConstruct"], "123")
        result = self.path.read_text(encoding="utf-8")
        self.assertIn("point=123,", result)
        self.assertNotIn("point=6,", result)

    def test_leaves_other_fields_untouched(self):
        _replace_in_file(self.path, _VERSION_TARGETS["SConstruct"], "999")
        result = self.path.read_text(encoding="utf-8")
        self.assertIn("major=15,", result)
        self.assertIn("minor=0,", result)
        self.assertIn("patch=0,", result)

    def test_does_not_match_similarly_named_fields(self):
        self.path.write_text("viewpoint=6\npoint=6\n", encoding="utf-8")
        _replace_in_file(self.path, _VERSION_TARGETS["SConstruct"], "42")
        result = self.path.read_text(encoding="utf-8")
        self.assertIn("viewpoint=6", result)  # untouched
        self.assertIn("point=42", result)

    def test_preserves_permissions(self):
        os.chmod(self.path, 0o640)
        _replace_in_file(self.path, _VERSION_TARGETS["SConstruct"], "1")
        mode = stat.S_IMODE(self.path.stat().st_mode)
        self.assertEqual(mode, 0o640)

    def test_preserves_line_endings(self):
        self.path.write_bytes(b"point=6,\r\nmajor=15,\r\n")
        _replace_in_file(self.path, _VERSION_TARGETS["SConstruct"], "7")
        self.assertEqual(self.path.read_bytes(), b"point=7,\r\nmajor=15,\r\n")

    def test_missing_pattern_raises(self):
        self.path.write_text("nothing relevant here\n", encoding="utf-8")
        with self.assertRaises(VersionUpdateError):
            _replace_in_file(self.path, _VERSION_TARGETS["SConstruct"], "1")

    def test_missing_file_raises(self):
        missing = Path(self.tmpdir.name) / "does_not_exist"
        with self.assertRaises(VersionUpdateError):
            _replace_in_file(missing, _VERSION_TARGETS["SConstruct"], "1")


class UpdateBuildVersionTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.src_dir = Path(self.tmpdir.name) / "develop" / "global" / "src"
        self.src_dir.mkdir(parents=True)
        (self.src_dir / "SConstruct").write_text(SCONSTRUCT_CONTENT, encoding="utf-8")
        (self.src_dir / "VERSION").write_text(VERSION_CONTENT, encoding="utf-8")

    def tearDown(self):
        self.tmpdir.cleanup()

    def test_updates_both_files(self):
        update_build_version(Path(self.tmpdir.name), "456")

        sconstruct = (self.src_dir / "SConstruct").read_text(encoding="utf-8")
        version = (self.src_dir / "VERSION").read_text(encoding="utf-8")

        self.assertIn("point=456,", sconstruct)
        self.assertIn("ADLMSDK_VERSION_POINT=456", version)
        self.assertIn("ADLMSDK_VERSION_MAJOR=15", version)  # untouched

    def test_missing_sconstruct_raises_and_leaves_version_untouched(self):
        (self.src_dir / "SConstruct").unlink()
        with self.assertRaises(VersionUpdateError):
            update_build_version(Path(self.tmpdir.name), "456")

        version = (self.src_dir / "VERSION").read_text(encoding="utf-8")
        self.assertIn("ADLMSDK_VERSION_POINT=6", version)


if __name__ == "__main__":
    unittest.main()
