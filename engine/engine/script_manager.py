
import json
import uuid
import re
from datetime import datetime, timezone
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parent.parent
SCRIPT_DIR = ROOT_DIR / "output" / "scripts"


def now_utc():
    return datetime.now(timezone.utc).isoformat()


def clean_text(text):
    """Metindeki gereksiz boşlukları temizler."""

    if not isinstance(text, str):
        raise TypeError("Metin bir yazi olmalidir.")

    return re.sub(r"\s+", " ", text).strip()


def count_words(text):
    """Metindeki kelime sayısını hesaplar."""

    text = clean_text(text)

    if not text:
        return 0

    return len(text.split())


def estimate_duration(text, words_per_minute=130):
    """Kelime sayısına göre tahmini konuşma süresini hesaplar."""

    if not isinstance(words_per_minute, (int, float)):
        raise TypeError("Konusma hizi sayisal olmalidir.")

    if words_per_minute <= 0:
        raise ValueError("Konusma hizi sifirdan buyuk olmalidir.")

    words = count_words(text)

    return round(words / words_per_minute, 2)


def create_script(
    title,
    introduction,
    development,
    conclusion,
    scenes=None,
    words_per_minute=130
):
    """Yeni video senaryosu oluşturur."""

    if not isinstance(title, str) or not title.strip():
        raise ValueError("Senaryo basligi bos olamaz.")

    sections = {
        "introduction": clean_text(introduction),
        "development": clean_text(development),
        "conclusion": clean_text(conclusion)
    }

    if not all(sections.values()):
        raise ValueError("Tum senaryo bolumleri doldurulmalidir.")

    if scenes is None:
        scenes = []

    if not isinstance(scenes, list):
        raise TypeError("Sahneler liste formatinda olmalidir.")

    validated_scenes = []

    for index, scene in enumerate(scenes, start=1):
        if not isinstance(scene, dict):
            raise TypeError("Her sahne bir sozluk olmalidir.")

        narration = clean_text(scene.get("narration", ""))
        visual_description = clean_text(
            scene.get("visual_description", "")
        )

        if not narration:
            raise ValueError(
                f"{index}. sahnenin anlatimi bos olamaz."
            )

        validated_scenes.append({
            "scene_number": index,
            "narration": narration,
            "visual_description": visual_description,
            "duration_minutes": estimate_duration(
                narration,
                words_per_minute
            )
        })

    full_text = " ".join(sections.values())

    total_words = count_words(full_text)

    return {
        "id": str(uuid.uuid4()),
        "title": title.strip(),
        "status": "draft",
        "created_at": now_utc(),
        "updated_at": now_utc(),
        "sections": sections,
        "scenes": validated_scenes,
        "statistics": {
            "total_words": total_words,
            "estimated_duration_minutes": estimate_duration(
                full_text,
                words_per_minute
            ),
            "scene_count": len(validated_scenes),
            "words_per_minute": words_per_minute
        }
    }


def save_script(script):
    """Senaryoyu JSON dosyası olarak kaydeder."""

    if not isinstance(script, dict):
        raise TypeError("Senaryo sozluk formatinda olmalidir.")

    if not script.get("id"):
        raise ValueError("Senaryo ID bilgisi bulunamadi.")

    SCRIPT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    script_path = SCRIPT_DIR / f"{script['id']}.json"
    temporary_path = script_path.with_suffix(".tmp")

    with temporary_path.open("w", encoding="utf-8") as file:
        json.dump(
            script,
            file,
            ensure_ascii=False,
            indent=2
        )

    temporary_path.replace(script_path)

    return str(script_path)


def load_script(script_id):
    """Kayıtlı senaryoyu ID ile yükler."""

    if not isinstance(script_id, str) or not script_id.strip():
        raise ValueError("Gecerli senaryo ID gerekli.")

    script_path = SCRIPT_DIR / f"{script_id}.json"

    if not script_path.exists():
        raise FileNotFoundError("Senaryo bulunamadi.")

    with script_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def update_script_status(script_id, new_status):
    """Senaryo durumunu günceller."""

    allowed_statuses = [
        "draft",
        "review",
        "approved",
        "rejected"
    ]

    if new_status not in allowed_statuses:
        raise ValueError("Gecersiz senaryo durumu.")

    script = load_script(script_id)

    script["status"] = new_status
    script["updated_at"] = now_utc()

    save_script(script)

    return script
    
