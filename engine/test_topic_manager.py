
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
            "version": 2,
            "project": "Ya Boyle Olsaydi - Long Video",
            "language": "tr",
            "topics": [],
            "series": [],
            "metadata": {
                "created_at": None,
                "last_updated": None,
                "total_topics": 0,
                "total_series": 0
            },
            "settings": {
                "similarity_threshold": 0.72,
                "allow_duplicate_topics": False,
                "default_topic_status": "planned",
                "allowed_topic_statuses": [
                    "planned",
                    "researching",
                    "scripted",
                    "produced",
                    "published",
                    "rejected"
                ]
            }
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
        topic_manager.add_topic(
            "Napolyon günümüzde yaşasaydı",
            series="Tarihi Kişiler"
        )

        memory = topic_manager.load_memory()

        self.assertEqual(len(memory["topics"]), 1)
        self.assertEqual(len(memory["series"]), 1)
        self.assertEqual(memory["metadata"]["total_topics"], 1)
        self.assertEqual(memory["metadata"]["total_series"], 1)

    def test_topic_status_can_be_updated(self):
        topic_manager.add_topic(
            "Napolyon günümüzde yaşasaydı"
        )

        result = topic_manager.update_topic_status(
            "Napolyon günümüzde yaşasaydı",
            "researching"
        )

        self.assertTrue(result["success"])
        self.assertEqual(
            result["topic"]["status"],
            "researching"
        )

    def test_invalid_status_is_rejected(self):
        with self.assertRaises(ValueError):
            topic_manager.add_topic(
                "Yeni bir konu",
                status="invalid"
            )


if __name__ == "__main__":
    unittest.main()
    
