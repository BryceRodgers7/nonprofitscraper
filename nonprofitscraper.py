import praw
import sqlite3
import json
from dataclasses import dataclass
from typing import List, Tuple, Dict, Any
from datetime import datetime



@dataclass
class RedditPost:
    reddit_id: str
    subreddit: str
    title: str
    body: str
    author: str
    url: str
    created_utc: float

IDEA_KEYWORDS = [
    "starting a nonprofit", "starting a non-profit", "start a nonprofit",
    "new nonprofit idea", "new non-profit idea", "launching a charity",
    "build a nonprofit", "start a charity"
]

FUNDING_KEYWORDS = [
    "need funding", "looking for funding", "need donors", "looking for donors",
    "raising money", "fundraising", "seed funding", "grant funding", "sponsor",
    "seeking investors", "need capital"
]

def get_reddit_client():
    return praw.Reddit(
        client_id="YOUR_CLIENT_ID",
        client_secret="YOUR_CLIENT_SECRET",
        user_agent="nonprofit-idea-scanner/0.1 by u/YOUR_USERNAME"
    )

def search_posts(reddit, query: str, subreddits: List[str], limit: int = 50) -> List[RedditPost]:
    results: List[RedditPost] = []
    sub_filter = "+".join(subreddits)  # e.g. "nonprofit+charity+socialentrepreneurship"
    for submission in reddit.subreddit(sub_filter).search(query, sort="new", limit=limit):
        results.append(
            RedditPost(
                reddit_id=submission.id,
                subreddit=submission.subreddit.display_name,
                title=submission.title or "",
                body=submission.selftext or "",
                author=str(submission.author) if submission.author else "[deleted]",
                url=submission.permalink,
                created_utc=submission.created_utc,
            )
        )
    return results

def score_text(text: str) -> Tuple[float, Dict[str, Any]]:
    t = text.lower()
    score = 0.0
    tags = []

    idea_hits = [kw for kw in IDEA_KEYWORDS if kw in t]
    funding_hits = [kw for kw in FUNDING_KEYWORDS if kw in t]

    if idea_hits:
        score += 2.0 * len(idea_hits)
        tags.append("idea")

    if funding_hits:
        score += 2.0 * len(funding_hits)
        tags.append("needs_funding")

    if idea_hits and funding_hits:
        score += 3.0  # combo bonus
        tags.append("high_priority")

    # Bonus for explicit "starting something new" type language
    if "just started" in t or "starting from scratch" in t:
        score += 1.0
        tags.append("very_early_stage")

    meta = {
        "idea_hits": idea_hits,
        "funding_hits": funding_hits,
        "tags": list(set(tags)),  # dedupe
    }
    return score, meta

def get_db(path: str = "nonprofit_posts.db"):
    conn = sqlite3.connect(path)
    conn.execute("""
    CREATE TABLE IF NOT EXISTS posts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        reddit_id TEXT UNIQUE,
        subreddit TEXT,
        title TEXT,
        body TEXT,
        author TEXT,
        url TEXT,
        created_utc REAL,
        raw_json TEXT,
        score REAL,
        tags TEXT,
        processed_at TEXT
    )
    """)
    conn.commit()
    return conn

def save_post(conn, post: RedditPost, score: float, tags, raw_meta):
    cursor = conn.cursor()
    try:
        cursor.execute("""
        INSERT OR IGNORE INTO posts (
            reddit_id, subreddit, title, body, author, url,
            created_utc, raw_json, score, tags, processed_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            post.reddit_id,
            post.subreddit,
            post.title,
            post.body,
            post.author,
            "https://reddit.com" + post.url,
            post.created_utc,
            json.dumps(raw_meta),
            score,
            ",".join(tags),
            datetime.utcnow().isoformat()
        ))
        conn.commit()
    except Exception as e:
        print(f"Error saving post {post.reddit_id}: {e}")

def run_scan():
    reddit = get_reddit_client()
    conn = get_db()

    subreddits = [
        "nonprofit", "socialentrepreneurship", "charity",
        "crowdfunding", "startups"
    ]

    queries = [
        "\"starting a nonprofit\" OR \"starting a non-profit\"",
        "\"new nonprofit idea\"",
        "\"launching a charity\"",
        "\"need funding\" \"nonprofit\"",
        "\"looking for donors\" \"charity\"",
    ]

    all_posts: List[RedditPost] = []
    for q in queries:
        posts = search_posts(reddit, q, subreddits=subreddits, limit=50)
        all_posts.extend(posts)

    # Deduplicate by reddit_id
    unique = {p.reddit_id: p for p in all_posts}.values()

    for p in unique:
        text = f"{p.title}\n\n{p.body}"
        score, meta = score_text(text)

        # Ignore obviously low-signal posts
        if score <= 0:
            continue

        tags = meta["tags"]
        save_post(conn, p, score, tags, raw_meta=meta)

    conn.close()

if __name__ == "__main__":
    run_scan()

