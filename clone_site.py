# clone_site.py
"""Utility to recursively download a static website.
It fetches HTML pages and common static assets (CSS, JS, images) from the given base URL
and saves them preserving the directory structure.
Usage:
    python clone_site.py
Make sure required packages are installed: requests, beautifulsoup4
"""
import os
import re
import sys
import urllib.parse
from collections import deque

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://instantloancash.onrender.com"
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "site")

# Create output directory
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Queue for URLs to process
queue = deque([BASE_URL])
# Set to keep track of visited URLs
visited = set()

def is_same_domain(url):
    return urllib.parse.urlparse(url).netloc == urllib.parse.urlparse(BASE_URL).netloc

def url_to_path(url):
    # Remove fragment and query
    url, _ = urllib.parse.urldefrag(url)
    parsed = urllib.parse.urlparse(url)
    path = parsed.path
    # If path ends with '/' treat as directory
    if path.endswith('/') or path == "":
        path = os.path.join(path, "index.html")
    else:
        # Ensure file has an extension; if none, add .html
        if not re.search(r"\\.[a-zA-Z0-9]+$", path):
            path = path + ".html"
    # Remove leading slash
    if path.startswith('/'):
        path = path[1:]
    return os.path.join(OUTPUT_DIR, path)

def save_content(file_path, content, mode="wb"):
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    with open(file_path, mode) as f:
        f.write(content)

def fetch(url):
    try:
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        return resp
    except Exception as e:
        print(f"[WARN] Failed to fetch {url}: {e}")
        return None

while queue:
    current_url = queue.popleft()
    if current_url in visited:
        continue
    visited.add(current_url)
    resp = fetch(current_url)
    if not resp:
        continue
    content_type = resp.headers.get('Content-Type', '')
    if 'text/html' in content_type:
        # Process HTML
        soup = BeautifulSoup(resp.text, 'html.parser')
        # Find assets and links
        for tag in soup.find_all(['a', 'link', 'script', 'img']):
            attr = None
            if tag.name == 'a':
                attr = 'href'
            elif tag.name == 'link':
                attr = 'href'
            elif tag.name == 'script':
                attr = 'src'
            elif tag.name == 'img':
                attr = 'src'
            if attr:
                link = tag.get(attr)
                if not link:
                    continue
                full_url = urllib.parse.urljoin(current_url, link)
                if not is_same_domain(full_url):
                    continue
                # Enqueue any internal link that is not a static asset (css, js, images, fonts, etc.)
                if not re.search(r"\.(css|js|png|jpe?g|gif|svg|ico|webp|woff2?|ttf|eot)$", urllib.parse.urlparse(full_url).path, re.IGNORECASE):
                    if full_url not in visited:
                        queue.append(full_url)
                # Download static assets (css, js, images)
                if re.search(r"\.(css|js|png|jpe?g|gif|svg|ico|webp)$", urllib.parse.urlparse(full_url).path, re.IGNORECASE):
                    if full_url not in visited:
                        asset_resp = fetch(full_url)
                        if asset_resp:
                            asset_path = url_to_path(full_url)
                            mode = 'wb' if 'text' not in asset_resp.headers.get('Content-Type', '') else 'w'
                            save_content(asset_path, asset_resp.content if isinstance(asset_resp.content, bytes) else asset_resp.text.encode(), mode=mode)
                            visited.add(full_url)
        # Save HTML file
        file_path = url_to_path(current_url)
        save_content(file_path, resp.text.encode(), mode='wb')
    else:
        # Save other content types directly
        file_path = url_to_path(current_url)
        mode = 'wb' if isinstance(resp.content, bytes) else 'w'
        save_content(file_path, resp.content if isinstance(resp.content, bytes) else resp.text.encode(), mode=mode)
print("\nDownload complete. Files saved under the 'site' directory.")
