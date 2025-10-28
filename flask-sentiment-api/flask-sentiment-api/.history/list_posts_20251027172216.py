from database.database import SessionLocal
from database.models import Post

s = SessionLocal()
try:
    posts = s.query(Post).all()
    print('Total posts:', len(posts))
    for p in posts:
        print('id=', p.id, 'label=', repr(p.sentiment_label), 'score=', p.sentiment_score, 'content=', (p.content or '')[:80])
finally:
    s.close()
