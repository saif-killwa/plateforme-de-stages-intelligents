"""Script pour ré-analyser les posts existants et remplir les champs de sentiment.
Usage:
    python reanalyze_posts.py
"""
from database.database import get_db_context
from database.models import Post
from services.sentiment_service import SentimentAnalyzer
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

analyzer = SentimentAnalyzer()

with get_db_context() as db:
    posts = db.query(Post).filter((Post.sentiment_label == None) | (Post.sentiment_label == "")).all()
    logger.info(f"Found {len(posts)} posts missing sentiment")
    for p in posts:
        try:
            logger.info(f"Analyzing post id={p.id}: {p.content[:60]}")
            result = analyzer.analyze_text(p.content)
            p.sentiment_label = result.get('sentiment', 'neutral')
            p.sentiment_score = result.get('score', 0.0)
            p.sentiment_confidence = result.get('confidence', 0.0)
            p.original_label = result.get('original_label', '')
            db.flush()
            logger.info(f"Updated post id={p.id} -> {p.sentiment_label}")
        except Exception as e:
            logger.error(f"Failed to analyze post id={p.id}: {e}")

logger.info("Done")
