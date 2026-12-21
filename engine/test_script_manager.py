
import tempfile
import unittest
from pathlib import Path

from engine import script_manager


class ScriptManagerTests(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.original_script_dir = script_manager.SCRIPT_DIR
        script_manager.SCRIPT_DIR = Path(self.temp_dir.name)

    def tearDown(self):
        script_manager.SCRIPT_DIR = self.original_script_dir
        self.temp_dir.cleanup()

    def test_clean_text(self):
        self.assertEqual(
            script_manager.clean_text("  Merhaba   dünya  "),
            "Merhaba dünya"
        )

    def test_count_words(self):
        self.assertEqual(
            script_manager.count_words("Bir iki üç dört"),
            4
        )

    def test_estimate_duration(self):
        text = " ".join(["kelime"] * 260)
        self.assertEqual(
            script_manager.estimate_duration(text),
            2.0
        )

    def test_invalid_words_per_minute(self):
        with self.assertRaises(ValueError):
            script_manager.estimate_duration("Merhaba", 0)

    def test_create_script(self):
        script = script_manager.create_script(
            "Test video",
            "Giriş metni.",
            "Gelişme metni.",
            "Sonuç metni.",
            scenes=[{
                "narration": "Bu sahne anlatımıdır.",
                "visual_description": "Harita animasyonu."
            }]
        )

        self.assertEqual(script["status"], "draft")
        self.assertEqual(script["statistics"]["scene_count"], 1)
        self.assertEqual(script["scenes"][0]["scene_number"], 1)

    def test_empty_section_is_rejected(self):
        with self.assertRaises(ValueError):
            script_manager.create_script(
                "Test", "Giriş", "", "Sonuç"
            )

    def test_save_and_load_script(self):
        script = script_manager.create_script(
            "Test video",
            "Giriş metni.",
            "Gelişme metni.",
            "Sonuç metni."
        )

        script_manager.save_script(script)
        loaded = script_manager.load_script(script["id"])

        self.assertEqual(loaded["title"], "Test video")

    def test_update_script_status(self):
        script = script_manager.create_script(
            "Test video",
            "Giriş metni.",
            "Gelişme metni.",
            "Sonuç metni."
        )

        script_manager.save_script(script)

        updated = script_manager.update_script_status(
            script["id"], "approved"
        )

        self.assertEqual(updated["status"], "approved")

    def test_invalid_script_status(self):
        with self.assertRaises(ValueError):
            script_manager.update_script_status(
                "fake-id", "unknown"
            )


if __name__ == "__main__":
    unittest.main()
    
