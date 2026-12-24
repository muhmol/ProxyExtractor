"""Extract Telegram proxy links from one post of a public channel.

Usage:
    python extract_proxies.py                     asks for the address
    python extract_proxies.py "CHANNEL_ADDRESS"   newest post with proxies
    python extract_proxies.py "POST_ADDRESS"      one chosen post
"""
import sys
import traceback
from html import unescape
from urllib.parse import parse_qs, urlparse

import requests
from bs4 import BeautifulSoup

OUTPUT_FILE = "proxies.txt"


def parse_proxy(link):
    """Return (server, port, secret), or None if this is not a proxy link."""
    url = urlparse(link)
    is_web = url.netloc in ("t.me", "telegram.me") and url.path == "/proxy"
    is_app = url.scheme == "tg" and url.netloc == "proxy"
    if not (is_web or is_app):
        return None

    # keep "+" in secrets from turning into a space
    query = parse_qs(url.query.replace("+", "%2B"))
    try:
        return query["server"][0], int(query["port"][0]), query["secret"][0]
    except (KeyError, ValueError):
        return None


def parse_address(address):
    """Return (channel, post_id) from the address. post_id may be None."""
    address = address.strip()
    if address.startswith("@"):
        address = "t.me/" + address[1:]
    if "://" not in address:
        address = "https://" + address

    url = urlparse(address)
    parts = [part for part in url.path.split("/") if part]
    if parts[:1] == ["s"]:  # web page form: t.me/s/channel
        parts = parts[1:]

    if url.netloc not in ("t.me", "telegram.me") or len(parts) not in (1, 2):
        return None, None
    if len(parts) == 2 and not parts[1].isdigit():
        return None, None
    return parts[0], parts[1] if len(parts) == 2 else None


def proxies_in_post(post):
    """Return the proxy links of one post, without duplicates."""
    found = {}
    for tag in post.find_all("a", href=True):
        link = unescape(tag["href"])  # some pages give "&amp;" instead of "&"
        key = parse_proxy(link)
        if key:
            found.setdefault(key, link)
    return list(found.values())


def find_proxies(html, post_id=None):
    """Return (post name, links) for the chosen post, or the newest with proxies."""
    soup = BeautifulSoup(html, "html.parser")
    posts = soup.select("div.tgme_widget_message[data-post]")

    for post in reversed(posts):  # the newest post is last on the page
        name = post["data-post"]
        if post_id and name.split("/")[-1] != post_id:
            continue
        links = proxies_in_post(post)
        if links:
            return name, links
    return None, []


def main():
    if len(sys.argv) > 2:
        sys.exit(f'Usage: python {sys.argv[0]} "CHANNEL_ADDRESS"')

    if len(sys.argv) == 2:
        address = sys.argv[1]
    else:
        address = input("Paste the channel or post address: ").strip().strip("\"'")

    channel, post_id = parse_address(address)
    if not channel:
        sys.exit("That is not a Telegram channel or post address.")

    page = f"https://t.me/s/{channel}"
    if post_id:
        page += f"?before={int(post_id) + 1}"  # a page that ends at this post

    try:
        response = requests.get(page, timeout=20)
        response.raise_for_status()
    except requests.RequestException as error:
        sys.exit(f"Could not open {page}\nCheck your VPN or connection.\n{error}")

    name, links = find_proxies(response.text, post_id)
    if not links:
        sys.exit("No proxy links found. Check the channel name and the post link.")

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        file.write("\n".join(links) + "\n")

    print("\n".join(links))
    print(f"\n{len(links)} proxies from {name} saved to {OUTPUT_FILE}")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        main()
    else:  # no address given, for example after a double-click
        try:
            main()
        except SystemExit as error:
            print(error.code)  # show the message before the window closes
        except Exception:
            traceback.print_exc()
        input("\nPress Enter to close...")