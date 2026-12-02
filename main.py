import json

from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from services.deduplicator import deduplicate_articles
from services.rss_generator import update_podcast_rss
from services.scraper import get_all_teresina_news
from services.summarizer import DailyBulletin, generate_structured_bulletin
from services.tts import generate_audio_mp3

TIMEZONE = ZoneInfo("America/Fortaleza")
EPISODES_DIR = Path("public/episodes")
SIMILARITY_THRESHOLD = 0.82
MAX_TOPICS = 12

app = FastAPI(title="Teresina Daily Pulse", version="2.0.0")

EPISODES_DIR.mkdir(parents=True, exist_ok=True)
app.mount("/public", StaticFiles(directory="public"), name="public")

def _save_episode_metadata(
        meta_path: Path,
        guid: str,
        published_at: datetime,
        bulletin: DailyBulletin,
        mp3_filename: str,
        mp3_path: Path,
) -> None:
    if not mp3_path.exists():
        raise FileNotFoundError(f"Arquivo de áudio não encontrado: {mp3_path}")
    
    episode_meta = {
            "guid": guid,
            "published_at": published_at.isoformat(),
            "episode_title": bulletin.episode_title,
            "mp3_filename": mp3_filename,
            "file_size_bytes": mp3_path.stat().st_size,
            "audio_script": bulletin.audio_script,
            "segments": [segment.model_dump() for segment in bulletin.segments],
        }
    meta_path.write_text(json.dumps(episode_meta, ensure_ascii=False, indent=2), encoding="utf-8")

def execute_daily_pipeline() -> dict:
    now = datetime.now(TIMEZONE)
    date_slug = now.strftime("%Y-%m-%d")
    episode_id = f"teresina-daily-{date_slug}"

    raw_news = get_all_teresina_news()
    if not raw_news:
        raise RuntimeError("Nenhuma notícia foi coletada nas fontes configuradas.")

    unique_topics = deduplicate_articles(raw_news, similarity_threshold=SIMILARITY_THRESHOLD, max_topics=MAX_TOPICS)
    bulletin = generate_structured_bulletin(unique_topics)

    mp3_filename = f"{episode_id}.mp3"
    mp3_path = EPISODES_DIR / mp3_filename
    meta_path = EPISODES_DIR / f"{episode_id}.json"

    generate_audio_mp3(bulletin.audio_script, str(mp3_path))
    _save_episode_metadata(meta_path=meta_path, guid=episode_id, published_at=now, bulletin=bulletin, mp3_filename=mp3_filename, mp3_path=mp3_path)

    feed_path = update_podcast_rss()

    return {
        "status": "success",
        "episode_title": bulletin.episode_title,
        "topics_count": len(bulletin.segments),
        "mp3_path": str(mp3_path),
        "feed_path": feed_path,
    }


@app.get("/")
def read_root():
    return {"status": "online", "service": "Teresina Daily Pulse"}


@app.post("/pipeline/run")
def run_pipeline():
    return execute_daily_pipeline()


if __name__ == "__main__":
    result = execute_daily_pipeline()
    print("\nPipeline concluído com sucesso:")
    print(json.dumps(result, indent=2, ensure_ascii=False))