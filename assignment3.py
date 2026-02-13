import argparse
import csv
import re
from collections import Counter
from datetime import datetime
from urllib.request import urlopen


IMG_REGEX = re.compile(r"\.(jpg|gif|png)$", re.IGNORECASE)

RE_FIREFOX = re.compile(r"Firefox", re.IGNORECASE)
RE_CHROME = re.compile(r"Chrome", re.IGNORECASE)
RE_IE = re.compile(r"MSIE|Trident", re.IGNORECASE)
RE_SAFARI = re.compile(r"Safari", re.IGNORECASE)


def download_data(url):
    response = urlopen(url)
    return response.read().decode("utf-8")


def parse_rows(csv_text):
    rows = []
    lines = csv_text.splitlines()
    reader = csv.reader(lines)

    for row in reader:
        if not row:
            continue

        path = row[0].strip()
        dt_str = row[1].strip()
        user_agent = row[2].strip()

        # FIXED DATE FORMAT (this was the error)
        dt = datetime.strptime(dt_str, "%Y-%m-%d %H:%M:%S")

        rows.append((path, dt, user_agent))

    return rows


def is_image_request(path):
    return bool(IMG_REGEX.search(path))


def detect_browser(user_agent):
    if RE_FIREFOX.search(user_agent):
        return "Firefox"
    if RE_CHROME.search(user_agent):
        return "Chrome"
    if RE_IE.search(user_agent):
        return "Internet Explorer"
    if RE_SAFARI.search(user_agent) and not RE_CHROME.search(user_agent):
        return "Safari"
    return "Other"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", required=True)
    args = parser.parse_args()

    try:
        csv_text = download_data(args.url)
    except Exception as e:
        print(f"Error downloading file: {e}")
        return

    rows = parse_rows(csv_text)

    total_hits = len(rows)

    image_hits = sum(1 for path, dt, ua in rows if is_image_request(path))
    image_percent = (image_hits / total_hits) * 100
    print(f"Image requests account for {image_percent:.1f}% of all requests")

    browser_counts = Counter()

    for path, dt, ua in rows:
        browser = detect_browser(ua)
        browser_counts[browser] += 1

    most_popular = browser_counts.most_common(1)[0][0]
    print(f"The most popular browser is {most_popular}")

    hour_counts = {h: 0 for h in range(24)}

    for path, dt, ua in rows:
        hour_counts[dt.hour] += 1

    for hour, count in sorted(hour_counts.items(), key=lambda x: x[1], reverse=True):
        print(f"Hour {hour:02d} has {count} hits")


if __name__ == "__main__":
    main()
