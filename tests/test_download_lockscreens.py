import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from PIL import Image


SCRIPT = Path(__file__).resolve().parents[1] / "download-lockscreens.ps1"
PACKAGE = "Microsoft.Windows.ContentDeliveryManager_cw5n1h2txyewy"


@unittest.skipUnless(os.name == "nt", "the copier uses Windows PowerShell")
class LockscreenCopierTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.profile = Path(temporary.name) / "test user"
        self.pictures = self.profile / "Pictures"
        self.pictures.mkdir(parents=True)
        self.assets = (
            self.profile / "AppData" / "Local" / "Packages" / PACKAGE / "LocalState" / "Assets"
        )

    def make_asset(self, name, size):
        self.assets.mkdir(parents=True, exist_ok=True)
        path = self.assets / name
        with Image.new("RGB", size) as image:
            image.save(path, format="JPEG")  # Spotlight assets have no extension.
        return path

    def run_copier(self, *args):
        return subprocess.run(
            [
                "powershell.exe", "-NoProfile", "-NonInteractive",
                "-ExecutionPolicy", "Bypass", "-File", str(SCRIPT), *args,
            ],
            cwd=self.profile,
            env={**os.environ, "USERPROFILE": str(self.profile)},
            capture_output=True,
            timeout=30,
        )

    def test_default_destination_classifies_wallpapers_and_skips_other_sizes(self):
        desktop = self.make_asset("landscape", (1920, 1080))
        mobile = self.make_asset("portrait", (1080, 1920))
        self.make_asset("thumbnail", (96, 96))

        result = self.run_copier()
        self.assertEqual(result.returncode, 0, result.stderr)
        output = self.pictures / "Lockscreens"
        self.assertEqual(
            {p.name for p in output.iterdir()}, {"desktop_landscape.jpg", "mobile_portrait.jpg"}
        )
        self.assertEqual((output / "desktop_landscape.jpg").read_bytes(), desktop.read_bytes())
        self.assertEqual((output / "mobile_portrait.jpg").read_bytes(), mobile.read_bytes())

    def test_custom_destination_without_trailing_separator(self):
        asset = self.make_asset("wallpaper", (1920, 1080))
        destination = self.profile / "saved wallpapers"
        destination.mkdir()

        result = self.run_copier("-destination_folder", str(destination))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual([p.name for p in destination.iterdir()], ["desktop_wallpaper.jpg"])
        self.assertEqual((destination / "desktop_wallpaper.jpg").read_bytes(), asset.read_bytes())

    def test_missing_spotlight_directory_reports_an_error(self):
        result = self.run_copier()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(b"can't find the lockscreen wallpaper path", result.stderr)
