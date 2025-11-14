# Reddit Scraper Sample

An Example Python script for scraping data from Reddit using the Reddit API.

# Non Profit Scraper

A script for scraping data from Reddit using the Reddit API, searching for specific keywords & phrases, to identify non-profit ideas

## Features

- Fetch posts from any subreddit
- Support for different sorting methods (hot, new, top, rising)
- Save scraped data to JSON format
- Simple and easy to use API

## Installation

1. Clone this repository or download the files
2. Install the required dependencies:

```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

```python
from redditscraper import RedditScraper

# Create a scraper instance
scraper = RedditScraper()

# Fetch posts from a subreddit
posts = scraper.get_subreddit_posts("python", limit=10)

# Save to JSON file
scraper.save_posts_to_json(posts, "output.json")
```

### Command Line

Run the script directly to see an example:

```bash
python redditscraper.py
```

## API Reference

### RedditScraper

#### `__init__(user_agent: str = "RedditScraper/1.0")`
Initialize the Reddit scraper with a custom user agent.

#### `get_subreddit_posts(subreddit: str, limit: int = 25, sort: str = "hot") -> List[Dict]`
Fetch posts from a subreddit.

- `subreddit`: Name of the subreddit (without r/)
- `limit`: Number of posts to fetch (max 100)
- `sort`: Sort method ('hot', 'new', 'top', 'rising')

Returns a list of post dictionaries containing:
- title
- author
- score
- url
- permalink
- created_utc
- num_comments
- subreddit

#### `save_posts_to_json(posts: List[Dict], filename: str = "reddit_posts.json")`
Save posts to a JSON file.

## Notes

- This scraper uses Reddit's public JSON API, which doesn't require authentication for basic usage
- Be respectful of Reddit's API rate limits
- The Reddit API may have usage restrictions; consider using PRAW (Python Reddit API Wrapper) for more advanced features

## License

This project is open source and available for personal use.


