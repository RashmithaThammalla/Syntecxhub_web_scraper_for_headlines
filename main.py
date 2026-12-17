import requests
from bs4 import BeautifulSoup
import json
import csv
import argparse
import logging
import time
from urllib.parse import urljoin, urlparse
from urllib.robotparser import RobotFileParser

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s"
)

URL = "https://news.ycombinator.com/"

def scrape_headlines(keyword=None):
    try:
        # Check website robots.txt
        parsed = urlparse(URL)
        robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"

        rp = RobotFileParser()
        rp.set_url(robots_url)
        rp.read()

        if not rp.can_fetch("MyHeadlineBot", URL):
            logging.warning("Scraping is not allowed.")
            return []

        # Add delay before accessing the website
        time.sleep(2)

        headers = {"User-Agent": "MyHeadlineBot/1.0"}
        response = requests.get(
            URL, headers=headers, timeout=15
        )
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")
        headlines = []

        for item in soup.select(".titleline"):
            link = item.find("a")

            if not link:
                continue

            title = link.get_text(strip=True)
            article_url = urljoin(URL, link.get("href", ""))

            if keyword and keyword.lower() not in title.lower():
                continue

            time_tag = item.find_next("span", class_="age")
            published_time = (
                time_tag.get("title", "")
                if time_tag else "Not available"
            )

            headlines.append({
                "title": title,
                "url": article_url,
                "time": published_time
            })

        return headlines

    except requests.RequestException as e:
        logging.error(f"Network error: {e}")
    except Exception as e:
        logging.error(f"Error: {e}")

    return []


def save_results(data, output):
    try:
        if output.endswith(".json"):
            with open(output, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=4)

        elif output.endswith(".csv"):
            with open(output, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(
                    f, fieldnames=["title", "url", "time"]
                )
                writer.writeheader()
                writer.writerows(data)
        else:
            logging.error("Use .json or .csv output.")
            return

        logging.info(f"Saved {len(data)} headlines to {output}")

    except OSError as e:
        logging.error(f"File error: {e}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Web Scraper for Headlines"
    )
    parser.add_argument("--keyword", help="Filter headlines")
    parser.add_argument("--output", default="headlines.json")
    args = parser.parse_args()

    results = scrape_headlines(args.keyword)

    for i, news in enumerate(results, 1):
        print(f"\n{i}. {news['title']}")
        print(news["url"])
        print("Time:", news["time"])

    save_results(results, args.output)