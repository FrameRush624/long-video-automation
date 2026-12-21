
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parent.parent
PRODUCTION_FILE = ROOT_DIR / "memory" / "productions.json"


PRODUCTION_STAGES = [
    "topic_selected",
    "researching",
    "script_ready",
    "voice_ready",
    "visuals_ready",
    "rendering",
    "quality_check",
    "ready_to_publish",
    "published",
    "failed"
]


ALLOWED_TRANSITIONS = {
    "topic_selected": ["researching", "failed"],
    "researching": ["script_ready", "failed"],
    "script_ready": ["voice_ready", "failed"],
    "voice_ready": ["visuals_ready", "failed"],
    "visuals_ready": ["rendering", "failed"],
    "rendering": ["quality_check", "failed"],
    "quality_check": ["ready_to_publish", "failed"],
    "ready_to_publish": ["published", "failed"],
    "published": [],
    "failed": []
}


def now_utc():
    return datetime.now(timezone.utc).isoformat()


def load_productions():
    """Üretim kayıtlarını dosyadan yükler."""

    if not PRODUCTION_FILE.exists():
        return {
            "version": 1,
            "productions": []
        }

    with PRODUCTION_FILE.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, dict):
        raise ValueError("Uretim dosyasi JSON nesnesi olmali.")

    if not isinstance(data.get("productions"), list):
        raise ValueError("productions alani liste olmali.")

    return data


def save_productions(data):
    """Üretim kayıtlarını güvenli biçimde kaydeder."""

    PRODUCTION_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    temporary_file = PRODUCTION_FILE.with_suffix(".tmp")

    with temporary_file.open("w", encoding="utf-8") as file:
        json.dump(
            data,
            file,
            ensure_ascii=False,
            indent=2
        )

    temporary_file.replace(PRODUCTION_FILE)


def create_production(title, topic_id=None):
    """Yeni video üretim kaydı oluşturur."""

    if not isinstance(title, str) or not title.strip():
        raise ValueError("Video basligi bos olamaz.")

    data = load_productions()

    production = {
        "id": str(uuid.uuid4()),
        "title": title.strip(),
        "topic_id": topic_id,
        "stage": "topic_selected",
        "created_at": now_utc(),
        "updated_at": now_utc(),
        "history": [
            {
                "stage": "topic_selected",
                "timestamp": now_utc()
            }
        ],
        "error": None
    }

    data["productions"].append(production)
    save_productions(data)

    return production


def get_production(production_id):
    """ID üzerinden üretim kaydını bulur."""

    data = load_productions()

    for production in data["productions"]:
        if production.get("id") == production_id:
            return production

    return None


def update_stage(production_id, new_stage):
    """Üretim aşamasını kurallara göre günceller."""

    if new_stage not in PRODUCTION_STAGES:
        raise ValueError("Gecersiz uretim asamasi.")

    data = load_productions()

    for production in data["productions"]:
        if production.get("id") != production_id:
            continue

        current_stage = production["stage"]

        allowed = ALLOWED_TRANSITIONS.get(
            current_stage,
            []
        )

        if new_stage not in allowed:
            raise ValueError(
                f"Gecersiz gecis: {current_stage} -> {new_stage}"
            )

        timestamp = now_utc()

        production["stage"] = new_stage
        production["updated_at"] = timestamp

        production["history"].append({
            "stage": new_stage,
            "timestamp": timestamp
        })

        save_productions(data)

        return production

    raise ValueError("Uretim kaydi bulunamadi.")


def mark_failed(production_id, error_message):
    """Başarısız üretimi hata bilgisiyle işaretler."""

    if not isinstance(error_message, str) or not error_message.strip():
        raise ValueError("Hata mesaji bos olamaz.")

    data = load_productions()

    for production in data["productions"]:
        if production.get("id") != production_id:
            continue

        if production["stage"] in ["published", "failed"]:
            raise ValueError("Bu kayit artik degistirilemez.")

        timestamp = now_utc()

        production["stage"] = "failed"
        production["error"] = error_message.strip()
        production["updated_at"] = timestamp

        production["history"].append({
            "stage": "failed",
            "timestamp": timestamp
        })

        save_productions(data)

        return production

    raise ValueError("Uretim kaydi bulunamadi.")


def list_productions(stage=None):
    """Tüm üretimleri veya belirli aşamadakileri listeler."""

    data = load_productions()

    if stage is None:
        return data["productions"]

    if stage not in PRODUCTION_STAGES:
        raise ValueError("Gecersiz uretim asamasi.")

    return [
        production
        for production in data["productions"]
        if production.get("stage") == stage
    ]
    
