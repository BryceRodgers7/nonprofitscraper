"""
Reddit Scraper
A Python script for scraping data from Reddit.
"""

import requests
import json
from typing import Dict, List, Optional


class RedditScraper:
    """A simple Reddit scraper using the Reddit API."""
    
    def __init__(self, user_agent: str = "RedditScraper/1.0"):
        """
        Initialize the Reddit scraper.
        
        Args:
            user_agent: User agent string for API requests
        """
        self.user_agent = user_agent
        self.base_url = "https://www.reddit.com"
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": user_agent})
    
    def get_subreddit_posts(self, subreddit: str, limit: int = 25, sort: str = "hot") -> List[Dict]:
        """
        Fetch posts from a subreddit.
        
        Args:
            subreddit: Name of the subreddit (without r/)
            limit: Number of posts to fetch (max 100)
            sort: Sort method ('hot', 'new', 'top', 'rising')
        
        Returns:
            List of post dictionaries
        """
        url = f"{self.base_url}/r/{subreddit}/{sort}.json"
        params = {"limit": min(limit, 100)}
        
        try:
            response = self.session.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            
            posts = []
            for child in data.get("data", {}).get("children", []):
                post_data = child.get("data", {})
                posts.append({
                    "title": post_data.get("title"),
                    "author": post_data.get("author"),
                    "score": post_data.get("score"),
                    "url": post_data.get("url"),
                    "permalink": f"{self.base_url}{post_data.get('permalink')}",
                    "created_utc": post_data.get("created_utc"),
                    "num_comments": post_data.get("num_comments"),
                    "subreddit": post_data.get("subreddit"),
                })
            
            return posts
        except requests.exceptions.RequestException as e:
            print(f"Error fetching posts: {e}")
            return []
    
    def save_posts_to_json(self, posts: List[Dict], filename: str = "reddit_posts.json"):
        """
        Save posts to a JSON file.
        
        Args:
            posts: List of post dictionaries
            filename: Output filename
        """
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(posts, f, indent=2, ensure_ascii=False)
        print(f"Saved {len(posts)} posts to {filename}")


def main():
    """Example usage of the Reddit scraper."""
    scraper = RedditScraper()
    
    # Example: Scrape posts from a subreddit
    subreddit = "python"
    print(f"Fetching posts from r/{subreddit}...")
    posts = scraper.get_subreddit_posts(subreddit, limit=10)
    
    if posts:
        print(f"\nFound {len(posts)} posts:")
        for i, post in enumerate(posts, 1):
            print(f"{i}. {post['title']} (Score: {post['score']})")
        
        # Save to JSON file
        scraper.save_posts_to_json(posts, "reddit_posts.json")
    else:
        print("No posts found or error occurred.")


if __name__ == "__main__":
    main()

