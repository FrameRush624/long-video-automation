
import json
import tempfile
import unittest
from pathlib import Path

from engine import topic_manager


class TopicManagerTests(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.memory_file = Path(self.temp_dir.name) / "topics.json"

        initial_data = {
            "version": 1,
            "project": "Ya Boyle Olsaydi - Long Video",
            "language": "tr",
            "topics": [],
            "series": [],
            "last_updated": None
        }

        self.memory_file.write_text(
            json.dumps(initial_data, ensure_ascii=False),
            encoding="utf-8"
        )

        self.original_memory_file = topic_manager.MEMORY_FILE
        topic_manager.MEMORY_FILE = self.memory_file

    def tearDown(self):
        topic_manager.MEMORY_FILE = self.original_memory_file
        self.temp_dir.cleanup()

    def test_turkish_character_normalization(self):
        result = topic_manager.normalize_text(
            "ÇENGİZ HAN, GÜNÜMÜZDE!"
        )
        self.assertEqual(result, "cengiz han gunumuzde")

    def test_similar_titles_are_detected(self):
        similarity = topic_manager.compare_similarity(
            "Cengiz Han günümüzde yaşasaydı",
            "Cengiz Han bugün yaşasaydı"
        )
        self.assertGreater(similarity, 0.72)

    def test_different_titles_are_not_similar(self):
        similarity = topic_manager.compare_similarity(
            "Cengiz Han günümüzde yaşasaydı",
            "Dinozorlar günümüze kadar yaşasaydı"
        )
        self.assertLess(similarity, 0.72)

    def test_add_and_detect_duplicate_topic(self):
        first = topic_manager.add_topic(
            "Cengiz Han günümüzde yaşasaydı"
        )
        self.assertTrue(first["success"])

        second = topic_manager.add_topic(
            "Cengiz Han günümüzde yaşasaydı"
        )
        self.assertFalse(second["success"])

    def test_memory_is_saved_correctly(self):
        topic_manager.add_topic("Napolyon günümüzde yaşasaydı")

        memory = topic_manager.load_memory()

        self.assertEqual(len(memory["topics"]), 1)
        self.assertEqual(
            memory["topics"][0]["title"],
            "Napolyon günümüzde yaşasaydı"
        )


if __name__ == "__main__":
    unittest.main()
  
