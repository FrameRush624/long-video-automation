
import json
import re
from difflib import SequenceMatcher
from datetime import datetime, timezone
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parent.parent
MEMORY_FILE = ROOT_DIR / "memory" / "topics.json"


def normalize_text(text):
    """Metni benzerlik kontrolü için standart hale getirir."""

    if not isinstance(text, str):
        return ""

    # Türkçe karakterleri küçük harfe çevirmeden önce düzenle.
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
    """Konu hafızasını JSON dosyasından okur."""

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

    return data


def compare_similarity(first, second):
    """İki konu başlığı arasındaki metinsel benzerliği hesaplar."""

    first = normalize_text(first)
    second = normalize_text(second)

    if not first or not second:
        return 0.0

    return SequenceMatcher(
        None,
        first,
        second
    ).ratio()


def check_topic(new_topic, threshold=0.72):
    """Yeni konuyu geçmiş başlıklarla karşılaştırır."""

    memory = load_memory()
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
    status="planned"
):
    """Yeni konuyu hafızaya kaydeder."""

    if not isinstance(title, str) or not title.strip():
        raise ValueError("Konu basligi bos olamaz.")

    if not isinstance(description, str):
        raise TypeError("description metin olmalidir.")

    if not isinstance(series, str):
        raise TypeError("series metin olmalidir.")

    if not isinstance(status, str):
        raise TypeError("status metin olmalidir.")

    result = check_topic(title)

    if result["is_similar"]:
        return {
            "success": False,
            "reason": "Benzer bir konu hafizada mevcut.",
            "matches": result["matches"]
        }

    memory = load_memory()
    now = datetime.now(timezone.utc).isoformat()

    topic = {
        "title": title.strip(),
        "description": description.strip(),
        "series": series.strip(),
        "status": status,
        "created_at": now
    }

    memory["topics"].append(topic)
    memory["last_updated"] = now

    temporary_file = MEMORY_FILE.with_suffix(".tmp")

    with temporary_file.open("w", encoding="utf-8") as file:
        json.dump(
            memory,
            file,
            ensure_ascii=False,
            indent=2
        )

    temporary_file.replace(MEMORY_FILE)

    return {
        "success": True,
        "topic": topic
    }
    
