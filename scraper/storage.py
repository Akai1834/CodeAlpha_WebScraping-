import os
import json
import sqlite3
import pandas as pd

def save_to_csv(books_list, filepath):
    """
    Saves the list of books to a CSV file using Pandas.
    """
    # Create target directory if it does not exist
    directory = os.path.dirname(os.path.abspath(filepath))
    if directory:
        os.makedirs(directory, exist_ok=True)
        
    df = pd.DataFrame(books_list)
    df.to_csv(filepath, index=False, encoding="utf-8")

def save_to_json(books_list, filepath):
    """
    Saves the list of books to a JSON file.
    """
    # Create target directory if it does not exist
    directory = os.path.dirname(os.path.abspath(filepath))
    if directory:
        os.makedirs(directory, exist_ok=True)
        
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(books_list, f, indent=4, ensure_ascii=False)

def save_to_sqlite(books_list, db_filepath):
    """
    Saves the list of books to a SQLite database.
    Creates the table if it doesn't exist and performs an upsert on unique book URLs.
    """
    # Create target directory if it does not exist
    directory = os.path.dirname(os.path.abspath(db_filepath))
    if directory:
        os.makedirs(directory, exist_ok=True)
        
    conn = sqlite3.connect(db_filepath)
    cursor = conn.cursor()
    
    # Create table with unique constraint on URL to prevent duplicates on repeat runs
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            price REAL,
            rating INTEGER,
            availability TEXT,
            category TEXT,
            url TEXT UNIQUE,
            scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Upsert data using SQL REPLACE
    query = """
        INSERT OR REPLACE INTO books (title, price, rating, availability, category, url)
        VALUES (?, ?, ?, ?, ?, ?)
    """
    
    data_tuples = [
        (
            book["title"],
            book["price"],
            book["rating"],
            book["availability"],
            book["category"],
            book["url"]
        )
        for book in books_list
    ]
    
    cursor.executemany(query, data_tuples)
    conn.commit()
    conn.close()
