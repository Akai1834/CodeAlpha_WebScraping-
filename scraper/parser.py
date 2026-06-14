import re
from bs4 import BeautifulSoup

# Map star-rating text classes to numeric ratings
RATING_MAP = {
    "zero": 0,
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5
}

def parse_star_rating(rating_classes):
    """
    Extracts the rating integer from rating classes list.
    Example classes: ['star-rating', 'Three']
    """
    for cls in rating_classes:
        cls_lower = cls.lower()
        if cls_lower in RATING_MAP:
            return RATING_MAP[cls_lower]
    return 0

def extract_books_from_html(html_content):
    """
    Parses a single category or search result page and returns a list of books.
    """
    soup = BeautifulSoup(html_content, "lxml")
    books = []
    
    # Each book is contained in an <article class="product_pod">
    pods = soup.find_all("article", class_="product_pod")
    for pod in pods:
        try:
            # 1. Title (always fetch the full title from 'title' attribute if possible, otherwise text)
            title_tag = pod.find("h3").find("a") if pod.find("h3") else None
            title = ""
            book_url = ""
            if title_tag:
                title = title_tag.get("title") or title_tag.text.strip()
                book_url = title_tag.get("href") or ""
            
            # 2. Price
            price_tag = pod.find("p", class_="price_color")
            price_val = 0.0
            if price_tag:
                price_text = price_tag.text.strip()
                # Clean currency symbol (e.g. £ or Â£) and convert to float
                price_match = re.search(r"[\d\.]+", price_text)
                if price_match:
                    price_val = float(price_match.group(0))
            
            # 3. Rating
            rating_tag = pod.find("p", class_=re.compile(r"star-rating"))
            rating = 0
            if rating_tag:
                rating_classes = rating_tag.get("class") or []
                rating = parse_star_rating(rating_classes)
                
            # 4. Availability
            availability_tag = pod.find("p", class_="instock availability")
            availability = "Out of stock"
            if availability_tag:
                availability = availability_tag.text.strip()
                
            books.append({
                "title": title,
                "price": price_val,
                "rating": rating,
                "availability": availability,
                "url": book_url
            })
        except Exception:
            # Skip if there's an issue with a single pod to ensure stability
            continue
            
    return books

def get_next_page_url(html_content):
    """
    Checks if there is a 'next' button on the page and returns the relative URL.
    """
    soup = BeautifulSoup(html_content, "lxml")
    next_li = soup.find("li", class_="next")
    if next_li and next_li.find("a"):
        return next_li.find("a").get("href")
    return None

def extract_categories(html_content):
    """
    Extracts categories from the sidebar nav links.
    Returns a dictionary of {category_name: relative_url}
    """
    soup = BeautifulSoup(html_content, "lxml")
    categories = {}
    
    # The sidebar is under a div with class "side_categories"
    side_cats = soup.find("div", class_="side_categories")
    if side_cats:
        links = side_cats.find_all("a")
        for link in links:
            cat_name = link.text.strip()
            # Skip the root "Books" category link to avoid scraping everything under it as one category
            if cat_name.lower() == "books":
                continue
            cat_url = link.get("href")
            if cat_url:
                categories[cat_name] = cat_url
                
    return categories
