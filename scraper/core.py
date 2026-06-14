import time
import urllib.parse
import requests
from scraper.parser import extract_books_from_html, get_next_page_url, extract_categories

BASE_URL = "http://books.toscrape.com/"

class BookScraper:
    def __init__(self, delay=0.2):
        self.base_url = BASE_URL
        self.delay = delay
        self.session = requests.Session()
        # Set a professional User-Agent header to mimic a real web browser
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept-Language": "en-US,en;q=0.9",
        })
        self._categories_cache = None

    def fetch_page(self, url):
        """
        Fetches HTML content from a URL with rate limiting delay and error handling.
        """
        # Apply rate limiting politeness delay to prevent hammering the server
        if self.delay > 0:
            time.sleep(self.delay)
            
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            # Ensure correct encoding detection for characters like currency symbols
            response.encoding = response.apparent_encoding
            return response.text
        except requests.exceptions.RequestException as e:
            raise RuntimeError(f"Failed to retrieve page {url}: {e}")

    def get_categories(self):
        """
        Fetches the index page and extracts all book categories.
        """
        if self._categories_cache:
            return self._categories_cache
            
        html = self.fetch_page(self.base_url)
        raw_cats = extract_categories(html)
        
        # Convert relative URLs to absolute
        categories = {}
        for name, rel_url in raw_cats.items():
            categories[name] = urllib.parse.urljoin(self.base_url, rel_url)
            
        self._categories_cache = categories
        return categories

    def scrape_books(self, limit_pages=None, category_name=None, progress_callback=None):
        """
        Scrapes books either globally or for a specific category.
        Yields pages of scraped books or runs with a progress callback.
        """
        url = self.base_url
        
        # If filtering by category, resolve category URL
        if category_name:
            cats = self.get_categories()
            if category_name in cats:
                url = cats[category_name]
            else:
                raise ValueError(f"Category '{category_name}' not found. Available categories: {list(cats.keys())}")

        pages_scraped = 0
        all_books = []
        
        while url:
            if limit_pages and pages_scraped >= limit_pages:
                break
                
            if progress_callback:
                progress_callback(pages_scraped + 1, url)
                
            try:
                html = self.fetch_page(url)
            except RuntimeError:
                # If a page fails to load, stop gracefully and return what we have
                break
                
            # Extract books from the page HTML structure
            page_books = extract_books_from_html(html)
            
            # Convert relative book detail URLs to absolute URLs
            for book in page_books:
                book["url"] = urllib.parse.urljoin(url, book["url"])
                book["category"] = category_name if category_name else "All"
                    
            all_books.extend(page_books)
            pages_scraped += 1
            
            # Find next page url
            next_rel = get_next_page_url(html)
            if next_rel:
                url = urllib.parse.urljoin(url, next_rel)
            else:
                url = None
                
        return all_books
