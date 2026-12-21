
import json
import re
from difflib import SequenceMatcher
from datetime import datetime, timezone
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parent.parent
MEMORY_FILE = ROOT_DIR / "memory" / "topics.json"


def now_utc():
    return datetime.now(timezone.utc).isoformat()


def normalize_text(text):
    """Türkçe metinleri benzerlik kontrolüne hazırlar."""

    if not isinstance(text, str):
        return ""

    text = text.replace("İ", "i")
    text = text.replace("I", "ı")
    text = text.lower().strip()

    replacements = {
        "ı": "i",
        "ğ": "g",
        "ü": "u",
        "ş": "s",
        "ö": "o",
        "ç": "c"
    }

    for old, new in replacements.items():
        text = text.replace(old, new)

    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def load_memory():
    """Konu hafızasını JSON dosyasından yükler."""

    if not MEMORY_FILE.exists():
        raise FileNotFoundError(
            f"Hafiza dosyasi bulunamadi: {MEMORY_FILE}"
        )

    with MEMORY_FILE.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, dict):
        raise ValueError("Hafiza dosyasi JSON nesnesi olmalidir.")

    if not isinstance(data.get("topics"), list):
        raise ValueError("topics alani liste olmalidir.")

    if not isinstance(data.get("series"), list):
        raise ValueError("series alani liste olmalidir.")

    return data


def save_memory(memory):
    """Hafızayı güvenli biçimde kaydeder."""

    memory["metadata"]["last_updated"] = now_utc()
    memory["metadata"]["total_topics"] = len(memory["topics"])
    memory["metadata"]["total_series"] = len(memory["series"])

    temporary_file = MEMORY_FILE.with_suffix(".tmp")

    with temporary_file.open("w", encoding="utf-8") as file:
        json.dump(
            memory,
            file,
            ensure_ascii=False,
            indent=2
        )

    temporary_file.replace(MEMORY_FILE)


def compare_similarity(first, second):
    """İki başlık arasındaki metinsel benzerliği hesaplar."""

    first = normalize_text(first)
    second = normalize_text(second)

    if not first or not second:
        return 0.0

    return SequenceMatcher(None, first, second).ratio()


def check_topic(new_topic, threshold=None):
    """Yeni konuyu kayıtlı konularla karşılaştırır."""

    memory = load_memory()

    if threshold is None:
        threshold = memory.get(
            "settings", {}
        ).get("similarity_threshold", 0.72)

    matches = []

    for item in memory["topics"]:
        if not isinstance(item, dict):
            continue

        old_title = item.get("title", "")

        similarity = compare_similarity(
            new_topic,
            old_title
        )

        if similarity >= threshold:
            matches.append({
                "title": old_title,
                "similarity": round(similarity, 3)
            })

    matches.sort(
        key=lambda item: item["similarity"],
        reverse=True
    )

    return {
        "is_similar": len(matches) > 0,
        "matches": matches
    }


def add_topic(
    title,
    description="",
    series="",
    status=None
):
    """Yeni konuyu hafızaya kaydeder."""

    if not isinstance(title, str) or not title.strip():
        raise ValueError("Konu basligi bos olamaz.")

    if not isinstance(description, str):
        raise TypeError("description metin olmalidir.")

    if not isinstance(series, str):
        raise TypeError("series metin olmalidir.")

    memory = load_memory()
    settings = memory.get("settings", {})

    if status is None:
        status = settings.get(
            "default_topic_status", "planned"
        )

    allowed_statuses = settings.get(
        "allowed_topic_statuses",
        ["planned", "researching", "scripted",
         "produced", "published", "rejected"]
    )

    if status not in allowed_statuses:
        raise ValueError(
            f"Gecersiz konu durumu: {status}"
        )

    duplicate_check = check_topic(title)

    if (
        duplicate_check["is_similar"]
        and not settings.get("allow_duplicate_topics", False)
    ):
        return {
            "success": False,
            "reason": "Benzer bir konu hafizada mevcut.",
            "matches": duplicate_check["matches"]
        }

    created_at = now_utc()

    topic = {
        "title": title.strip(),
        "description": description.strip(),
        "series": series.strip(),
        "status": status,
        "created_at": created_at,
        "updated_at": created_at
    }

    memory["topics"].append(topic)

    if series.strip():
        existing_series = [
            item.get("name")
            for item in memory["series"]
            if isinstance(item, dict)
        ]

        if series.strip() not in existing_series:
            memory["series"].append({
                "name": series.strip(),
                "created_at": created_at
            })

    save_memory(memory)

    return {
        "success": True,
        "topic": topic
    }


def update_topic_status(title, new_status):
    """Kayıtlı bir konunun üretim durumunu günceller."""

    memory = load_memory()
    settings = memory.get("settings", {})

    allowed_statuses = settings.get(
        "allowed_topic_statuses", []
    )

    if new_status not in allowed_statuses:
        raise ValueError(
            f"Gecersiz konu durumu: {new_status}"
        )

    normalized_title = normalize_text(title)

    for topic in memory["topics"]:
        if normalize_text(topic.get("title", "")) == normalized_title:
            topic["status"] = new_status
            topic["updated_at"] = now_utc()

            save_memory(memory)

            return {
                "success": True,
                "topic": topic
            }

    return {
        "success": False,
        "reason": "Konu bulunamadi."
    }
    
