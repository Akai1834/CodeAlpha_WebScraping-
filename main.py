import os
import sys
import argparse
import subprocess

# Auto-install missing dependencies
try:
    import requests
    import bs4
    import pandas
    import rich
except ImportError:
    print("Checking and installing missing required dependencies (requests, beautifulsoup4, lxml, pandas, rich)...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "requests", "beautifulsoup4", "lxml", "pandas", "rich"])
        print("\nDependencies installed successfully! Restarting script...\n")
        os.execv(sys.executable, [sys.executable] + sys.argv)
    except Exception as e:
        print(f"\n[Error] Auto-installation failed: {e}")
        print("Please manually run: pip install requests beautifulsoup4 lxml pandas rich")
        sys.exit(1)

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt, IntPrompt, FloatPrompt
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn
from scraper.core import BookScraper
from scraper.storage import save_to_csv, save_to_json, save_to_sqlite

console = Console()

def display_banner():
    console.print(Panel.fit(
        "[bold cyan]CodeAlpha - Professional Web Scraper[/bold cyan]\n"
        "[dim]Target: http://books.toscrape.com/ (E-commerce Sandbox)[/dim]\n"
        "[green]Extracts: Title, Price, Rating, Stock Status, and Category[/green]",
        title="[bold green]Web Scraper CLI v1.0.0[/bold green]",
        border_style="cyan"
    ))

def print_summary_table(books, count=10):
    if not books:
        console.print("[yellow]No books scraped to display.[/yellow]")
        return
        
    table = Table(title=f"Sample Scraped Data (Showing top {min(count, len(books))} of {len(books)} books)")
    table.add_column("Title", style="magenta", no_wrap=True)
    table.add_column("Category", style="cyan")
    table.add_column("Price (GBP)", justify="right", style="green")
    table.add_column("Rating", justify="center", style="yellow")
    table.add_column("Availability", style="blue")
    
    for book in books[:count]:
        rating_stars = f"{book['rating']}/5"
        table.add_row(
            book["title"][:30] + "..." if len(book["title"]) > 30 else book["title"],
            book["category"],
            f"GBP {book['price']:.2f}",
            rating_stars,
            book["availability"]
        )
    console.print(table)

def run_scraper(scraper, limit_pages, category, format_type, output_prefix):
    books = []
    target_desc = f"Category: [cyan]{category}[/cyan]" if category else "Global Catalogue"
    console.print(f"\n[bold green]Starting scrape...[/bold green] ({target_desc})")
    
    # Using Rich Progress Context for a gorgeous loading interface
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TaskProgressColumn(),
        console=console
    ) as progress:
        # If we don't limit pages, we show an indeterminate progress bar (total=None)
        total_steps = limit_pages if limit_pages else None
        task = progress.add_task(description="Preparing crawler...", total=total_steps)
        
        # We customize progress update by creating our custom callback inside scrape_books
        def custom_callback(page_num, url):
            progress.update(task, description=f"Scraping page {page_num}: [dim]{url}[/dim]")
            progress.advance(task, 1)
                
        try:
            books = scraper.scrape_books(
                limit_pages=limit_pages,
                category_name=category,
                progress_callback=custom_callback
            )
            progress.update(task, description="Scrape complete!")
        except Exception as e:
            console.print(f"[bold red]Error during scraping: {e}[/bold red]")
            return []
            
    if not books:
        console.print("[yellow]Scraping completed but no books were found.[/yellow]")
        return []
        
    console.print(f"\n[bold green][SUCCESS] Scraped {len(books)} books successfully![/bold green]")
    
    # Save files
    os.makedirs(os.path.dirname(os.path.abspath(output_prefix)) or ".", exist_ok=True)
    
    formats = [format_type.lower()] if format_type != "all" else ["csv", "json", "sqlite"]
    
    for fmt in formats:
        if fmt == "csv":
            path = f"{output_prefix}.csv"
            save_to_csv(books, path)
            console.print(f"  [cyan]-> Saved CSV to:[/cyan] [bold white]{path}[/bold white]")
        elif fmt == "json":
            path = f"{output_prefix}.json"
            save_to_json(books, path)
            console.print(f"  [cyan]-> Saved JSON to:[/cyan] [bold white]{path}[/bold white]")
        elif fmt == "sqlite":
            path = f"{output_prefix}.db"
            save_to_sqlite(books, path)
            console.print(f"  [cyan]-> Saved SQLite DB to:[/cyan] [bold white]{path}[/bold white]")
            
    print_summary_table(books)
    return books

def run_interactive():
    display_banner()
    scraper = BookScraper(delay=0.1)
    
    try:
        with console.status("[bold green]Fetching categories from website...[/bold green]"):
            categories = scraper.get_categories()
    except Exception as e:
        console.print(f"[bold red]Could not connect to books.toscrape.com. Please check your internet connection. Error: {e}[/bold red]")
        sys.exit(1)
        
    console.print(f"[green]Successfully loaded {len(categories)} categories.[/green]\n")
    
    # Show main menu
    console.print("[bold yellow]Choose Scrape Type:[/bold yellow]")
    console.print("  1. Scrape Entire Bookstore (All Categories)")
    console.print("  2. Scrape Specific Category")
    console.print("  3. Exit")
    
    choice = Prompt.ask("Enter option (1-3)", choices=["1", "2", "3"], default="1")
    
    if choice == "3":
        console.print("[yellow]Exiting scraper. Goodbye![/yellow]")
        sys.exit(0)
        
    category_name = None
    if choice == "2":
        cat_list = sorted(list(categories.keys()))
        console.print("\n[bold yellow]Available Categories:[/bold yellow]")
        for idx, cat in enumerate(cat_list, 1):
            console.print(f"  [green]{idx:2d}.[/green] {cat}")
            
        cat_choice = IntPrompt.ask(
            f"\nSelect a category number (1-{len(cat_list)})"
        )
        while cat_choice<1 or cat_choice>len(cat_list):
            console.print(f"[red]Invalid category number. Please try again.[/red]")
            cat_choice = IntPrompt.ask(
                f"\nSelect a category number (1-{len(cat_list)})"
            )
        category_name = cat_list[cat_choice - 1]
        
    limit_pages = IntPrompt.ask("Limit pages to scrape? (0 for all pages)", default=0)
    if limit_pages <= 0:
        limit_pages = None
        
    delay = FloatPrompt.ask("Politeness delay between requests (in seconds)", default=0.2)
    scraper.delay = delay
    
    format_type = Prompt.ask("Export Format", choices=["csv", "json", "sqlite", "all"], default="all")
    output_prefix = Prompt.ask("Output file path prefix (without extension)", default="output/scraped_books")
    
    run_scraper(scraper, limit_pages, category_name, format_type, output_prefix)

def main():
    parser = argparse.ArgumentParser(description="Professional Web Scraper for Books to Scrape")
    parser.add_argument("--interactive", action="store_true", help="Run in interactive wizard mode")
    parser.add_argument("--pages", type=int, default=None, help="Limit number of pages to scrape")
    parser.add_argument("--category", type=str, default=None, help="Category name to scrape (e.g. Travel)")
    parser.add_argument("--format", type=str, choices=["csv", "json", "sqlite", "all"], default="all", help="Output format")
    parser.add_argument("--delay", type=float, default=0.2, help="Politeness rate limiting delay in seconds")
    parser.add_argument("--output", type=str, default="output/scraped_books", help="Output file path prefix")
    
    # If no arguments provided, or if interactive flag is set, run interactive wizard
    if len(sys.argv) == 1 or "--interactive" in sys.argv:
        run_interactive()
    else:
        args = parser.parse_args()
        display_banner()
        scraper = BookScraper(delay=args.delay)
        run_scraper(scraper, args.pages, args.category, args.format, args.output)

if __name__ == "__main__":
    main()
