
import json
import tempfile
import unittest
from pathlib import Path

from engine import production_manager


class ProductionManagerTests(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()

        self.production_file = (
            Path(self.temp_dir.name) / "productions.json"
        )

        self.original_file = production_manager.PRODUCTION_FILE
        production_manager.PRODUCTION_FILE = self.production_file

    def tearDown(self):
        production_manager.PRODUCTION_FILE = self.original_file
        self.temp_dir.cleanup()

    def test_create_production(self):
        production = production_manager.create_production(
            "Cengiz Han günümüzde yaşasaydı"
        )

        self.assertTrue(production["id"])
        self.assertEqual(
            production["stage"],
            "topic_selected"
        )

    def test_production_is_saved(self):
        production_manager.create_production(
            "Napolyon günümüzde yaşasaydı"
        )

        data = production_manager.load_productions()

        self.assertEqual(len(data["productions"]), 1)

    def test_valid_stage_transition(self):
        production = production_manager.create_production(
            "Roma İmparatorluğu yıkılmasaydı"
        )

        updated = production_manager.update_stage(
            production["id"],
            "researching"
        )

        self.assertEqual(
            updated["stage"],
            "researching"
        )

    def test_invalid_stage_transition(self):
        production = production_manager.create_production(
            "Osmanlı Sanayi Devrimini başlatsaydı"
        )

        with self.assertRaises(ValueError):
            production_manager.update_stage(
                production["id"],
                "published"
            )

    def test_invalid_stage_name(self):
        production = production_manager.create_production(
            "Alternatif tarih testi"
        )

        with self.assertRaises(ValueError):
            production_manager.update_stage(
                production["id"],
                "unknown_stage"
            )

    def test_mark_production_failed(self):
        production = production_manager.create_production(
            "Test videosu"
        )

        failed = production_manager.mark_failed(
            production["id"],
            "Ses dosyası oluşturulamadı."
        )

        self.assertEqual(failed["stage"], "failed")
        self.assertEqual(
            failed["error"],
            "Ses dosyası oluşturulamadı."
        )

    def test_list_productions_by_stage(self):
        first = production_manager.create_production("Video 1")
        production_manager.create_production("Video 2")

        production_manager.update_stage(
            first["id"],
            "researching"
        )

        results = production_manager.list_productions(
            "researching"
        )

        self.assertEqual(len(results), 1)
        self.assertEqual(
            results[0]["title"],
            "Video 1"
        )

    def test_get_production(self):
        production = production_manager.create_production(
            "Test videosu"
        )

        result = production_manager.get_production(
            production["id"]
        )

        self.assertEqual(
            result["title"],
            "Test videosu"
        )

    def test_nonexistent_production(self):
        with self.assertRaises(ValueError):
            production_manager.update_stage(
                "olmayan-id",
                "researching"
            )


if __name__ == "__main__":
    unittest.main()
  
