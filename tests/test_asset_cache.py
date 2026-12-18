#!/usr/bin/env python3
"""Tests for the on-demand asset cache and SHA-256 verification."""

import hashlib
import os
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

import WinIso.core as core  # noqa: E402


class AssetCacheTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.cache = os.path.join(self.temp.name, "cache")

        self.source = os.path.join(self.temp.name, "source.img")
        self.content = b"UEFI-NTFS-TEST-DATA"
        with open(self.source, "wb") as handle:
            handle.write(self.content)
        self.digest = hashlib.sha256(self.content).hexdigest()
        self.url = pathlib.Path(self.source).as_uri()

    def tearDown(self):
        self.temp.cleanup()

    def test_cache_directory_uses_xdg_cache_home_on_linux(self):
        home = os.path.join(self.temp.name, "home")
        with mock.patch.dict(os.environ, {"HOME": home}, clear=True):
            self.assertEqual(core.cache_directory(), os.path.join(home, ".cache", "winiso"))

    def test_fetch_downloads_verifies_and_reuses_cache(self):
        logs = []
        path = core.fetch_cached_asset("uefi-ntfs.img", self.url, self.digest,
                                       cache_dir=self.cache, log=logs.append)
        self.assertEqual(path, os.path.join(self.cache, "uefi-ntfs.img"))
        with open(path, "rb") as handle:
            self.assertEqual(handle.read(), self.content)
        self.assertTrue(any("Downloading" in line for line in logs))

        # A second call must use the cache and work without the source file.
        os.remove(self.source)
        logs.clear()
        path_again = core.fetch_cached_asset("uefi-ntfs.img", self.url, self.digest,
                                             cache_dir=self.cache, log=logs.append)
        self.assertEqual(path_again, path)
        self.assertTrue(any("Using cached" in line for line in logs))

    def test_fetch_rejects_wrong_sha256_and_removes_partial_file(self):
        with self.assertRaises(RuntimeError):
            core.fetch_cached_asset("uefi-ntfs.img", self.url, "0" * 64, cache_dir=self.cache)

        self.assertFalse(os.path.exists(os.path.join(self.cache, "uefi-ntfs.img")))
        self.assertFalse(os.path.exists(os.path.join(self.cache, "uefi-ntfs.img.part")))

    def test_fetch_redownloads_when_cached_file_is_corrupted(self):
        os.makedirs(self.cache, exist_ok=True)
        target = os.path.join(self.cache, "uefi-ntfs.img")
        with open(target, "wb") as handle:
            handle.write(b"corrupted")

        path = core.fetch_cached_asset("uefi-ntfs.img", self.url, self.digest, cache_dir=self.cache)
        with open(path, "rb") as handle:
            self.assertEqual(handle.read(), self.content)

    def test_install_uefi_ntfs_partition_copies_cached_image(self):
        target = os.path.join(self.temp.name, "partition")
        with mock.patch.object(core.utils, "check_kill_signal", return_value=None), \
                mock.patch.object(core, "fetch_cached_asset", return_value=self.source) as fetch:
            result = core.install_uefi_ntfs_support_partition(target)

        self.assertEqual(result, 0)
        fetch.assert_called_once()
        with open(target, "rb") as handle:
            self.assertEqual(handle.read(), self.content)

    def test_install_uefi_ntfs_partition_reports_download_failure(self):
        target = os.path.join(self.temp.name, "partition")
        with mock.patch.object(core.utils, "check_kill_signal", return_value=None), \
                mock.patch.object(core, "fetch_cached_asset", side_effect=RuntimeError("offline")):
            result = core.install_uefi_ntfs_support_partition(target)

        self.assertEqual(result, 1)
        self.assertFalse(os.path.exists(target))


if __name__ == "__main__":
    unittest.main()
