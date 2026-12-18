#!/usr/bin/env python3
"""Tests for image detection and automatic UI mode selection."""

import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

import WinIso.core as core  # noqa: E402


def make_listing(entries):
    """Build `7z l -slt` output from (path, size) pairs."""
    lines = []
    for path, size in entries:
        lines.append("Path = " + path)
        lines.append("Size = " + str(size))
    return "\n".join(lines).encode("utf-8")


class ImageDetectionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.image = os.path.join(self.temp.name, "image.iso")

    def tearDown(self):
        self.temp.cleanup()

    def write_image(self, hybrid_mbr=False, iso9660=False, udf=False):
        with open(self.image, "wb") as handle:
            if hybrid_mbr:
                mbr = bytearray(512)
                mbr[446] = 0x80
                mbr[450] = 0x17
                mbr[510:512] = b"\x55\xaa"
                handle.write(mbr)
            handle.seek(0x8000)
            if iso9660:
                handle.write(b"\x00CD001\x01")
            elif udf:
                handle.write(b"BEA01\x01")

    def inspect(self, listing_entries=None, **header):
        self.write_image(**header)
        if listing_entries is None:
            listing = b""
        else:
            listing = make_listing(listing_entries)

        result = mock.Mock(stdout=listing)
        with mock.patch.object(core.utils, "find_7z_command", return_value="7z"), \
                mock.patch.object(core.subprocess, "run", return_value=result):
            return core.inspect_image(self.image)

    def test_linux_hybrid_iso_selects_dd_and_locks_format_controls(self):
        info = self.inspect(
            [
                ("live/vmlinuz", 1000),
                ("isolinux/isolinux.cfg", 10),
                ("EFI/boot/bootx64.efi", 1000),
            ],
            hybrid_mbr=True, iso9660=True)

        self.assertTrue(info["is_linux_hybrid"])
        self.assertFalse(info["is_windows"])
        self.assertTrue(info["has_efi_boot"])
        self.assertIn("live", info["linux_markers"])

        plan = core.plan_for_image(info)
        self.assertEqual(plan["image_option"], core.IMAGE_OPTION_DD)
        self.assertTrue(plan["format_locked"])
        self.assertEqual(plan["filesystem_display"], core.FILESYSTEM_RAW_DD)
        self.assertEqual(plan["filesystem_display"], "ISO9660 / Hybrid (DD)")

    def test_linux_hybrid_is_detected_from_header_without_7z(self):
        self.write_image(hybrid_mbr=True, iso9660=True)
        with mock.patch.object(core.utils, "find_7z_command", return_value=None):
            info = core.inspect_image(self.image)

        self.assertTrue(info["is_linux_hybrid"])
        self.assertEqual(core.plan_for_image(info)["image_option"], core.IMAGE_OPTION_DD)

    def test_windows_wim_up_to_4gib_uses_fat32_gpt_uefi(self):
        info = self.inspect(
            [("sources/install.wim", 1024),
             ("bootmgr", 400),
             ("EFI/boot/bootx64.efi", 1000)],
            udf=True)

        self.assertTrue(info["is_windows"])
        self.assertEqual(info["install_image"], "wim")
        plan = core.plan_for_image(info, wimlib_available=False)
        self.assertEqual(plan["image_option"], core.IMAGE_OPTION_STANDARD)
        self.assertEqual(plan["partition_scheme"], "GPT")
        self.assertEqual(plan["target_system"], "UEFI")
        self.assertEqual(plan["filesystem"], "FAT")
        self.assertFalse(plan["split_wim"])
        self.assertFalse(plan["uefi_ntfs"])
        self.assertFalse(plan["format_locked"])

    def test_windows_wim_over_4gib_uses_fat32_split_when_wimlib_exists(self):
        info = self.inspect([("sources/install.wim", core.FAT32_MAX_FILE_SIZE + 1)], udf=True)
        plan = core.plan_for_image(info, wimlib_available=True)

        self.assertEqual(plan["filesystem"], "FAT")
        self.assertTrue(plan["split_wim"])
        self.assertFalse(plan["uefi_ntfs"])

    def test_windows_wim_over_4gib_uses_ntfs_when_wimlib_is_missing(self):
        info = self.inspect([("sources/install.wim", core.FAT32_MAX_FILE_SIZE + 1)], udf=True)
        plan = core.plan_for_image(info, wimlib_available=False)

        self.assertEqual(plan["filesystem"], "NTFS")
        self.assertFalse(plan["split_wim"])
        self.assertTrue(plan["uefi_ntfs"])

    def test_windows_esd_over_4gib_uses_ntfs_and_uefi_ntfs(self):
        info = self.inspect([("sources/install.esd", core.FAT32_MAX_FILE_SIZE + 1)], udf=True)

        self.assertEqual(info["install_image"], "esd")
        plan = core.plan_for_image(info, wimlib_available=True)
        self.assertEqual(plan["filesystem"], "NTFS")
        self.assertFalse(plan["split_wim"])
        self.assertTrue(plan["uefi_ntfs"])

    def test_windows_esd_up_to_4gib_uses_fat32(self):
        info = self.inspect([("sources/install.esd", 1024)], udf=True)
        plan = core.plan_for_image(info, wimlib_available=False)

        self.assertEqual(plan["filesystem"], "FAT")
        self.assertFalse(plan["split_wim"])
        self.assertFalse(plan["uefi_ntfs"])

    def test_dd_mode_controls_show_raw_label_and_lock_format_fields(self):
        raw = core.format_controls_for_mode(True)
        self.assertTrue(raw["format_locked"])
        self.assertEqual(raw["filesystem_display"], "ISO9660 / Hybrid (DD)")

        standard = core.format_controls_for_mode(False)
        self.assertFalse(standard["format_locked"])
        self.assertIsNone(standard["filesystem_display"])

    def test_unknown_image_keeps_current_settings(self):
        info = self.inspect([], udf=True)
        plan = core.plan_for_image(info)
        self.assertIsNone(plan["image_option"])
        self.assertFalse(plan["format_locked"])


if __name__ == "__main__":
    unittest.main()
