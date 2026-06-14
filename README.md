# CodeAlpha - Professional Bookstore Web Scraper

[![Python Version](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](https://opensource.org/licenses/MIT)
[![Scraping Target](https://img.shields.io/badge/Target-Books%20to%20Scrape-orange.svg)](http://books.toscrape.com/)

A modular and robust Python web scraping application built to collect structured datasets from [Books to Scrape](http://books.toscrape.com/) (an e-commerce sandbox environment). The program harvests details such as book titles, prices, ratings, availability, and categories, automatically traversing page-by-page.

Results are cleaned, structured, and exported in multiple formats, including **CSV**, **JSON**, and an organized **SQLite Relational Database**.

---

## 🚀 Key Features

* **Multi-Page Traversal (Pagination)**: Automatically detects and follows "Next" page links to crawl the entire catalog.
* **Category Filtering**: Allows target scraping of specific genres (e.g., *Travel*, *Mystery*, *Science Fiction*).
* **Multi-Format Exports**: Saves data in three formats simultaneously:
  * 📊 **CSV** (via Pandas, ideal for spreadsheets & data analysis)
  * 📋 **JSON** (formatted and readable)
  * 🗄️ **SQLite DB** (structured database table using upsert statements to prevent duplicates)
* **Polite Crawler Engine**: Built-in rate limiting (`--delay`) and User-Agent spoofing to mimic real browser behavior.
* **Dual Execution Modes**:
  * 🖥️ **CLI Command Mode**: Execute instant scrapes with custom flags (great for automated scripts/cron tasks).
  * 🧙‍♂️ **Interactive Wizard**: A beautiful console interface that guides you step-by-step to customize your scrape configuration without needing any command flags.
* **Cross-Platform Console Safety**: Fully safe and crash-resistant console rendering on Windows command prompt (handles legacy encoding compatibility).

---

## 📂 Project Structure

```text
CodeAlpha_WebScrapping/
│
├── scraper/
│   ├── __init__.py
│   ├── core.py         # Main crawling engine (HTTP requests, delays, pagination)
│   ├── parser.py       # HTML parser (BeautifulSoup & Regex rules)
│   └── storage.py      # Output exporters (CSV, JSON, SQLite upserts)
│
├── output/             # Local folder where scraped datasets are saved
│   ├── scraped_books.csv
│   ├── scraped_books.json
│   └── scraped_books.db
│
├── main.py             # Script entrypoint (CLI & Interactive wizard)
├── requirements.txt    # Third-party dependencies
├── .gitignore          # Excludes temporary files and generated datasets
└── README.md           # Project documentation
```

---

## 🛠️ Setup & Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/your-username/CodeAlpha_WebScrapping.git
   cd CodeAlpha_WebScrapping
   ```

2. **Install dependencies**:
   Ensure you have Python 3.8+ installed, then run:
   ```bash
   pip install -r requirements.txt
   ```

---

## 💻 How to Use

### Option A: Interactive Wizard (Recommended)
Simply run `main.py` without any arguments, or with `--interactive`:
```bash
python main.py
```
This loads all bookstore categories dynamically and prompts you to select options using your arrow keys or numbering.

### Option B: Command Line Arguments
Run custom scraping jobs instantly using command line flags:

* **Scrape 3 pages of the global catalog and export to all formats**:
  ```bash
  python main.py --pages 3 --format all --output output/my_books
  ```

* **Scrape the "Travel" category, export ONLY to CSV, and set a polite 0.5s rate-limit delay**:
  ```bash
  python main.py --category Travel --format csv --delay 0.5
  ```

* **Help & Flag Directory**:
  ```bash
  python main.py --help
  ```

---

## 🗄️ Database Schema (SQLite)

The SQLite database (`output/scraped_books.db`) contains a `books` table with the following schema:

| Column Name | SQLite Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | Auto-incremented ID |
| `title` | `TEXT` | `NOT NULL` | The full title of the book |
| `price` | `REAL` | | The price parsed as float (GBP) |
| `rating` | `INTEGER` | | Numeric rating mapped from 1 to 5 |
| `availability` | `TEXT` | | Stock status (e.g. "In stock") |
| `category` | `TEXT` | | The genre / book category |
| `url` | `TEXT` | `UNIQUE` | Unique target URL (used for upserts) |
| `scraped_at` | `TIMESTAMP` | `DEFAULT CURRENT_TIMESTAMP` | Time of the scrape |

---

## ⚖️ Legal Disclaimer

This project was built strictly for educational purposes. The target website `books.toscrape.com` is a sandbox environment created by Scrapinghub (Zyte) specifically to help developers learn and test web scraping. It is safe, legal, and open for scrapers to practice.
