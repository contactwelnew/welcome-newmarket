"""
Scrapes and aggregates local news, municipal releases, library programs,
theatre performances, chamber of commerce events, Eventbrite listings,
Meetup groups, private venue/business events, and upcoming community
events from Georgina, ON.
"""
import csv
import html
import io
import json
import os
import re
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import urljoin
from dateutil import parser as date_parser
import feedparser
import requests
from bs4 import BeautifulSoup

from src.compiler import normalize_destination_url
from src.supabase_client import (
    fetch_approved_partner_deals,
    fetch_url_blacklist,
    is_url_blacklisted,
)
from src.vendor_scraper import get_small_vendor_events

BASE_GEORGINA_URL = "https://www.georgina.ca"

DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-CA,en-US;q=0.9,en;q=0.8",
}

BOILERPLATE_PHRASES = (
    "26557 civic centre rd",
    "adobe acrobat",
    "select the document to view",
    "communications@georgina.ca",
    "info@georgina.ca",
)

GEORGINA_LOCALITIES = {
    "georgina",
    "keswick",
    "sutton",
    "sutton west",
    "jackson's point",
    "jacksons point",
    "pefferlaw",
    "willow beach",
    "udora",
    "virginia",
    "baldwin",
    "belhaven",
}

NEARBY_LOCALITIES = {
    "mount albert",
    "east gwillimbury",
    "sharon",
    "queensville",
    "holland landing",
    "newmarket",
    "bradford",
    "bradford west gwillimbury",
    "uxbridge",
    "cannington",
    "beaverton",
    "innisfil",
}


_ACTIVE_BLACKLIST: List[Dict[str, str]] = []


def _refresh_blacklist() -> List[Dict[str, str]]:
    """Loads the active URL/domain blacklist from Supabase into module cache."""
    global _ACTIVE_BLACKLIST
    try:
        _ACTIVE_BLACKLIST = fetch_url_blacklist()
    except Exception:
        _ACTIVE_BLACKLIST = []
    return _ACTIVE_BLACKLIST


def _is_blocked(url: str, source_url: str = "", title: str = "") -> bool:
    """Returns True if url, source_url, or title matches the active blacklist."""
    if not _ACTIVE_BLACKLIST:
        return False
    return is_url_blacklisted(url, _ACTIVE_BLACKLIST, source_url=source_url, title=title)


def _truncate(text: str, max_chars: int = 240) -> str:
    cleaned = " ".join(text.split())
    if len(cleaned) > max_chars:
        return cleaned[:max_chars].rstrip() + "..."
    return cleaned


def _fetch_page_summary(url: str, fallback: str = "") -> str:
    """Fetches a Georgina.ca detail page and extracts its lead summary text."""
    if url.lower().endswith(".pdf"):
        return fallback
    try:
        resp = requests.get(url, headers=DEFAULT_HEADERS, timeout=10)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        main = soup.find("main") or soup
        article = (
            main.select_one("article .block-field-block--node--page--body")
            or main.select_one("article .field--name-body")
            or main.find("article")
            or main
        )

        collected: List[str] = []
        for p in article.find_all("p"):
            txt = " ".join(p.get_text(" ", strip=True).split())
            if not txt or len(txt) < 15:
                continue
            low = txt.lower()
            if any(bp in low for bp in BOILERPLATE_PHRASES):
                continue

            txt = re.sub(r"^Georgina,\s*ON\s*[–—-]\s*", "", txt, flags=re.IGNORECASE)
            if not txt:
                continue

            collected.append(txt)
            if len(" ".join(collected)) >= 140:
                break

        if collected:
            return _truncate(" ".join(collected))
    except Exception:
        pass
    return fallback


def get_georgina_post_feed(limit: int = 5) -> List[Dict[str, str]]:
    """Fetches stories from The Georgina Post RSS feed."""
    url = "https://georginapost.com/feed/"
    if _is_blocked(url):
        print(f"Skipping blacklisted source: {url}")
        return []
    articles: List[Dict[str, str]] = []
    try:
        response = requests.get(url, headers=DEFAULT_HEADERS, timeout=15)
        response.raise_for_status()
        feed = feedparser.parse(response.content)

        for entry in feed.entries[:limit]:
            entry_link = normalize_destination_url(entry.get("link", url).strip())
            if _is_blocked(entry_link, source_url=url):
                continue
            summary_raw = entry.get("summary", "")
            soup = BeautifulSoup(summary_raw, "html.parser")
            clean_summary = soup.get_text(separator=" ").strip()

            pub_date = ""
            if entry.get("published"):
                try:
                    dt = date_parser.parse(entry.published)
                    pub_date = dt.strftime("%b %d, %Y")
                except Exception:
                    pub_date = entry.published

            articles.append({
                "title": entry.get("title", "Untitled Update").strip(),
                "link": entry_link,
                "source_url": url,
                "source": "The Georgina Post",
                "date": pub_date,
                "category": "local_news",
                "summary": _truncate(clean_summary),
            })
    except Exception as exc:
        print(f"Warning: Georgina Post ingestion failed: {exc}")
    return articles


REDDIT_BOT_HEADERS = {
    "User-Agent": "YourCommunityBot/1.0 (https://yourdomain.ca; local community news)",
    "Accept": "application/atom+xml,application/rss+xml,application/xml,text/xml;q=0.9,*/*;q=0.8",
}

_ADULT_OR_ABUSIVE_RE = re.compile(
    r"\b(?:"
    r"nsfw|18\+|over\s*18|onlyfans|porn|porno|pornography|xxx|erotic|escort|nudity|nude|nudes|"
    r"fetish|stripper|hookup|hook\s*up|camgirl|sugar\s*daddy|"
    r"fuck(?:ing|ed|er|s)?|shit(?:ty|ting|s)?|bitch(?:es)?|cunt|asshole|whore|slut|"
    r"fag(?:got)?|nigger|nigga|retard(?:ed)?|chink|spic|kike|tranny|"
    r"rape|rapist|molest|pedophil\w*|suicide|kill\s+yourself|kys|self[-\s]?harm|"
    r"doxx(?:ing)?|cocaine|heroin|fentanyl|methamphetamine"
    r")\b",
    re.IGNORECASE,
)


def _is_safe_reddit_entry(title: str, summary: str, entry: Any) -> bool:
    """Rejects NSFW/adult, abusive, profane, or AutoModerator Reddit posts."""
    author = (entry.get("author") or "").strip().lower()
    if "automoderator" in author:
        return False
    for tag in (entry.get("tags") or []):
        term = str(tag.get("term") or tag.get("label") or "").lower()
        if any(bad in term for bad in ("nsfw", "over_18", "over18", "adult", "18+")):
            return False
    combined = f"{title} {summary}"
    if _ADULT_OR_ABUSIVE_RE.search(combined):
        return False
    return True


def _parse_reddit_feed_entries(
    feed_entries: Any,
    clean_sub: str,
    rss_url: str,
    limit: int,
    is_google_news: bool = False,
) -> List[Dict[str, str]]:
    """Parses RSS/Atom entries into safe local_news items."""
    parsed: List[tuple] = []
    sub_root_title = f"r/{clean_sub}".lower()
    for entry in feed_entries:
        title = " ".join((entry.get("title") or "").split())
        if is_google_news:
            title = re.sub(r"\s*-\s*Reddit\s*$", "", title, flags=re.IGNORECASE).strip()
        if not title or title.lower() in (sub_root_title, f"{sub_root_title} - reddit"):
            continue
        entry_link = normalize_destination_url((entry.get("link") or rss_url).strip())
        if _is_blocked(entry_link, source_url=rss_url, title=title):
            continue

        raw_content = ""
        if entry.get("content") and isinstance(entry.content, list):
            raw_content = entry.content[0].get("value", "")
        elif entry.get("summary"):
            raw_content = entry.get("summary", "")
        clean_summary = " ".join(BeautifulSoup(raw_content, "html.parser").get_text(separator=" ").split())
        clean_summary = re.sub(r"\s*submitted by\s+/u/\S+.*$", "", clean_summary, flags=re.IGNORECASE).strip()
        if is_google_news and clean_summary.lower().startswith(title.lower()):
            clean_summary = ""

        if not _is_safe_reddit_entry(title, clean_summary, entry):
            continue

        pub_date = ""
        sort_ts = 0.0
        raw_pub = entry.get("published") or entry.get("updated") or ""
        if raw_pub:
            try:
                dt = date_parser.parse(raw_pub)
                pub_date = dt.strftime("%b %d, %Y")
                sort_ts = dt.timestamp()
            except Exception:
                pub_date = raw_pub

        parsed.append((sort_ts, {
            "title": title,
            "link": entry_link,
            "source_url": rss_url,
            "source": f"Reddit r/{clean_sub}",
            "date": pub_date,
            "category": "local_news",
            "summary": _truncate(clean_summary or f"Community discussion on r/{clean_sub}"),
        }))

    if is_google_news:
        parsed.sort(key=lambda pair: pair[0], reverse=True)
    return [item for _, item in parsed[:limit]]


def get_reddit_rss_feed(subreddit: str, limit: int = 6) -> List[Dict[str, str]]:
    """Fetches safe community posts from a subreddit RSS feed (with Google News RSS fallback) as local_news."""
    clean_sub = subreddit.strip().strip("/")
    if clean_sub.lower().startswith("r/"):
        clean_sub = clean_sub[2:]
    rss_url = f"https://www.reddit.com/r/{clean_sub}/.rss"
    if _is_blocked(rss_url):
        print(f"Skipping blacklisted source: {rss_url}")
        return []

    # 1. Try direct Reddit subreddit RSS
    try:
        response = requests.get(rss_url, headers=REDDIT_BOT_HEADERS, timeout=15)
        if response.status_code == 200:
            feed = feedparser.parse(response.content)
            items = _parse_reddit_feed_entries(feed.entries, clean_sub, rss_url, limit, is_google_news=False)
            if items:
                return items
        else:
            print(f"Notice: Direct Reddit RSS returned HTTP {response.status_code} for r/{clean_sub}; trying Google News RSS fallback.")
    except Exception as exc:
        print(f"Notice: Direct Reddit RSS failed for r/{clean_sub} ({exc}); trying Google News RSS fallback.")

    # 2. Fallback: Google News RSS index for the subreddit (reliable from cloud/GitHub Actions IPs)
    gnews_url = f"https://news.google.com/rss/search?q=site:reddit.com/r/{clean_sub}&hl=en-CA&gl=CA&ceid=CA:en"
    try:
        response = requests.get(gnews_url, headers=DEFAULT_HEADERS, timeout=15)
        response.raise_for_status()
        feed = feedparser.parse(response.content)
        return _parse_reddit_feed_entries(feed.entries, clean_sub, gnews_url, limit, is_google_news=True)
    except Exception as exc:
        print(f"Warning: Reddit r/{clean_sub} fallback RSS ingestion failed: {exc}")
    return []


def get_scheduled_newsroom_rss_sources(limit_per_source: int = 5) -> List[Dict[str, str]]:
    """Crawls admin-scheduled Newsroom / RSS URLs from vendor_scrape_sources as local_news."""
    from src.supabase_client import fetch_approved_scrape_sources, mark_source_scraped

    articles: List[Dict[str, str]] = []
    for src in fetch_approved_scrape_sources():
        s_url = (src.get("scrape_url") or "").strip()
        notes = (src.get("notes") or "").lower()
        low_url = s_url.lower()
        is_news_src = ("newsroom" in notes or "local news" in notes or "rss" in notes or low_url.endswith(".rss") or "/feed" in low_url)
        if not s_url or not is_news_src or "reddit.com" in low_url:
            continue
        if _is_blocked(s_url):
            continue
        biz = (src.get("business_name") or "Local News Source").strip()
        try:
            resp = requests.get(s_url, headers=DEFAULT_HEADERS, timeout=15)
            resp.raise_for_status()
            feed = feedparser.parse(resp.content)
            if feed.entries:
                for entry in feed.entries[:limit_per_source]:
                    title = " ".join((entry.get("title") or "").split())
                    if not title:
                        continue
                    link = normalize_destination_url((entry.get("link") or s_url).strip())
                    if _is_blocked(link, source_url=s_url, title=title):
                        continue
                    raw_sum = entry.get("summary") or ""
                    clean_sum = " ".join(BeautifulSoup(raw_sum, "html.parser").get_text(separator=" ").split())
                    pub_date = ""
                    raw_pub = entry.get("published") or entry.get("updated") or ""
                    if raw_pub:
                        try:
                            pub_date = date_parser.parse(raw_pub).strftime("%b %d, %Y")
                        except Exception:
                            pub_date = raw_pub
                    articles.append({
                        "title": title,
                        "link": link,
                        "source_url": s_url,
                        "source": biz,
                        "date": pub_date,
                        "category": "local_news",
                        "summary": _truncate(clean_sum or f"Story from {biz}"),
                    })
            else:
                # HTML news index fallback (e.g. https://www.georgina.ca/news)
                soup = BeautifulSoup(resp.text, "html.parser")
                seen_links = set()
                added = 0
                for heading in soup.select("main h2, main h3, article h2, article h3, .views-row h2, .views-row h3, h2, h3"):
                    a_tag = heading.find("a", href=True)
                    if not a_tag:
                        continue
                    title = " ".join(a_tag.get_text(" ", strip=True).split())
                    if not title or len(title) < 6:
                        continue
                    low_t = title.lower()
                    if low_t in ("header menu", "main menu", "footer menu", "breadcrumb", "contact us"):
                        continue
                    link = normalize_destination_url(urljoin(s_url, a_tag["href"].strip()))
                    if link in seen_links or _is_blocked(link, source_url=s_url, title=title):
                        continue
                    seen_links.add(link)
                    container = heading.parent
                    time_el = container.find("time") if container else None
                    pub_date = ""
                    if time_el:
                        raw_dt = (time_el.get("datetime") or time_el.get_text(" ", strip=True) or "").strip()
                        if raw_dt:
                            try:
                                pub_date = date_parser.parse(raw_dt).strftime("%b %d, %Y")
                            except Exception:
                                pub_date = raw_dt
                    p_el = container.find("p") if container else None
                    sum_txt = " ".join(p_el.get_text(" ", strip=True).split()) if p_el else ""
                    articles.append({
                        "title": title,
                        "link": link,
                        "source_url": s_url,
                        "source": biz,
                        "date": pub_date,
                        "category": "local_news",
                        "summary": _truncate(sum_txt or f"Story from {biz}"),
                    })
                    added += 1
                    if added >= limit_per_source:
                        break
            if src.get("id"):
                mark_source_scraped(src["id"])
        except Exception as exc:
            print(f"Warning: Scheduled newsroom source {biz} ({s_url}) failed: {exc}")
    return articles


def get_explore_and_choose_georgina(limit_per_site: int = 3) -> List[Dict[str, str]]:
    """
    Scrapes community tourism and local business/economic development stories
    from Explore Georgina (exploregeorgina.ca/blog) and Choose Georgina
    (choosegeorgina.ca/blog).
    """
    sources = [
        ("https://www.exploregeorgina.ca", "https://www.exploregeorgina.ca/blog", "Explore Georgina"),
        ("https://www.choosegeorgina.ca", "https://www.choosegeorgina.ca/blog", "Choose Georgina • Economic Development"),
    ]
    articles: List[Dict[str, str]] = []

    for base_url, blog_url, source_label in sources:
        if _is_blocked(blog_url, source_url=base_url):
            print(f"Skipping blacklisted source: {blog_url}")
            continue
        try:
            resp = requests.get(blog_url, headers=DEFAULT_HEADERS, timeout=15)
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, "html.parser")

            seen_links = set()
            count = 0
            for post in soup.select(".view-blog .blog-post, .view-blog li, .blog-post"):
                a_tag = post.find("a", href=True)
                if not a_tag:
                    continue

                href = normalize_destination_url(urljoin(base_url, a_tag["href"].strip()))
                if href in seen_links or "/blog/" not in href or _is_blocked(href, source_url=blog_url):
                    continue

                heading = post.find(["h2", "h3", "h4"])
                title = (
                    " ".join(heading.get_text(" ", strip=True).split())
                    if heading
                    else " ".join(a_tag.get_text(" ", strip=True).split())
                )
                if not title or title.lower().startswith("read more"):
                    continue

                summary = ""
                for p in post.find_all("p"):
                    p_txt = " ".join(p.get_text(" ", strip=True).split())
                    if p_txt and p_txt != title and not p_txt.lower().startswith("read more"):
                        summary = p_txt
                        break

                if not summary:
                    raw_text = " ".join(post.get_text(" ", strip=True).split())
                    summary = raw_text.replace(title, "", 1).replace("Read more", "").strip(" -•|:")

                seen_links.add(href)
                articles.append({
                    "title": title,
                    "link": href,
                    "source_url": blog_url,
                    "source": source_label,
                    "date": "",
                    "category": "local_news",
                    "summary": _truncate(summary) if summary else f"Featured story from {source_label}.",
                })
                count += 1
                if count >= limit_per_site:
                    break
        except Exception as exc:
            print(f"Warning: {source_label} scrape failed: {exc}")

    return articles


def get_municipal_announcements(
    media_limit: int = 6,
    council_limit: int = 2,
    notices_limit: int = 2,
) -> List[Dict[str, str]]:
    """
    Scrapes official Media Releases, Council Highlights, and Town Public Notices
    from georgina.ca.
    """
    media_url = f"{BASE_GEORGINA_URL}/municipal-government/newsroom/media-releases"
    council_url = f"{BASE_GEORGINA_URL}/municipal-government/council-meetings/council-highlights"
    notices_url = (
        f"{BASE_GEORGINA_URL}/municipal-government/"
        "publications-plans-reports-and-public-notices/town-public-notices"
    )
    articles: List[Dict[str, str]] = []

    # 1. Scrape Media Releases table (.view-notices .view-content tr)
    try:
        resp = requests.get(media_url, headers=DEFAULT_HEADERS, timeout=15)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")

        rows = soup.select(".view-notices .view-content tbody tr") or soup.select(
            ".view-notices .view-content tr"
        )
        for tr in rows:
            cells = tr.find_all("td")
            if len(cells) < 2:
                continue

            date_raw = cells[0].get_text(" ", strip=True)
            date_label = date_raw
            try:
                dt = date_parser.parse(date_raw)
                date_label = dt.strftime("%b %d, %Y")
            except Exception:
                pass

            links = cells[1].find_all("a", href=True)
            if not links:
                continue

            chosen_link = links[0]
            for a in links:
                if a["href"].lower().endswith(".pdf"):
                    chosen_link = a
                    break

            title = chosen_link.get_text(" ", strip=True)
            href = urljoin(BASE_GEORGINA_URL, chosen_link["href"].strip())
            if not title:
                continue

            summary = (
                f"Official Town of Georgina media release ({date_label}): "
                f"{title}."
            )

            articles.append({
                "title": title,
                "link": href,
                "source": "Town of Georgina • Media Release",
                "date": date_label,
                "category": "local_news",
                "summary": summary,
            })
            if len(articles) >= media_limit:
                break
    except Exception as exc:
        print(f"Warning: Georgina media releases scrape failed: {exc}")

    # 2. Scrape Council Highlights table (.view-council-highlights .view-content tr)
    try:
        resp = requests.get(council_url, headers=DEFAULT_HEADERS, timeout=15)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")

        rows = soup.select(".view-council-highlights .view-content tbody tr") or soup.select(
            ".view-council-highlights .view-content tr"
        )
        council_count = 0
        for tr in rows:
            cells = tr.find_all("td")
            if len(cells) < 2:
                continue

            date_label = cells[0].get_text(" ", strip=True)
            link_tag = cells[1].find("a", href=True)
            if not link_tag:
                continue

            title = " ".join(link_tag.get_text(" ", strip=True).split())
            href = urljoin(BASE_GEORGINA_URL, link_tag["href"].strip())

            articles.append({
                "title": title,
                "link": href,
                "source": "Town of Georgina • Council Highlights",
                "date": date_label,
                "category": "local_news",
                "summary": (
                    f"Official summary of Town of Georgina Council decisions, "
                    f"reports, and motions from the {date_label} meeting."
                ),
            })
            council_count += 1
            if council_count >= council_limit:
                break
    except Exception as exc:
        print(f"Warning: Georgina council highlights scrape failed: {exc}")

    # 3. Scrape Town Public Notices (.view-notices.view-display-id-block_4)
    try:
        resp = requests.get(notices_url, headers=DEFAULT_HEADERS, timeout=15)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")

        rows = soup.select(".view-notices .view-content tbody tr") or soup.select(
            ".view-notices .view-content tr"
        )
        notice_count = 0
        for tr in rows:
            cells = tr.find_all("td")
            if len(cells) < 2:
                continue

            date_raw = cells[0].get_text(" ", strip=True)
            date_label = date_raw
            try:
                dt = date_parser.parse(date_raw)
                date_label = dt.strftime("%b %d, %Y")
            except Exception:
                pass

            link_tag = cells[1].find("a", href=True)
            if not link_tag:
                continue

            title = " ".join(link_tag.get_text(" ", strip=True).split())
            href = urljoin(BASE_GEORGINA_URL, link_tag["href"].strip())
            if not title:
                continue

            articles.append({
                "title": title,
                "link": href,
                "source": "Town of Georgina • Public Notice",
                "date": date_label,
                "category": "local_news",
                "summary": f"Official municipal public notice posted {date_label}: {title}.",
            })
            notice_count += 1
            if notice_count >= notices_limit:
                break
    except Exception as exc:
        print(f"Warning: Georgina public notices scrape failed: {exc}")

    if not articles:
        print("Using fallback seed announcement for Town of Georgina.")
        articles.append({
            "title": "Town of Georgina Council & Waterfront Planning Updates",
            "link": media_url,
            "source": "Town of Georgina",
            "date": datetime.now().strftime("%b %d, %Y"),
            "category": "local_news",
            "summary": (
                "Key council agenda motions covering recreation campus additions "
                "and local infrastructure schedules."
            ),
        })

    return articles


def get_georgina_events(
    upcoming_limit: int = 26,
    past_limit: int = 0,
    max_pages: int = 3,
) -> Dict[str, List[Dict[str, str]]]:
    """
    Scrapes upcoming events across multiple pages of the Town of Georgina
    Events Calendar (https://www.georgina.ca/living-here/events-calendar?page=0..N)
    and supplements with the embedded Drupal FullCalendar JSON feed.
    """
    calendar_url = f"{BASE_GEORGINA_URL}/living-here/events-calendar"
    upcoming_events: List[Dict[str, str]] = []
    past_events: List[Dict[str, str]] = []
    list_details: Dict[str, Dict[str, str]] = {}
    seen_upcoming_titles = set()
    first_page_soup = None

    try:
        for page_idx in range(max_pages):
            page_url = calendar_url if page_idx == 0 else f"{calendar_url}?page={page_idx}"
            resp = requests.get(page_url, headers=DEFAULT_HEADERS, timeout=15)
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, "html.parser")
            if page_idx == 0:
                first_page_soup = soup

            list_items = soup.select(
                ".view-events-calendar.view-display-id-list_view ul.display-list li"
            )
            if not list_items:
                break

            for li in list_items:
                a_tag = li.select_one("h3.views-field-title a[href]") or li.find("a", href=True)
                if not a_tag:
                    continue

                raw_path = a_tag["href"].strip()
                full_link = urljoin(BASE_GEORGINA_URL, raw_path)
                title = " ".join(a_tag.get_text(" ", strip=True).split())
                if not title:
                    continue

                location_tag = li.select_one(".views-field-field-event-location")
                location = location_tag.get_text(" ", strip=True) if location_tag else ""

                date_str = ""
                for strong in li.find_all("strong"):
                    if strong == location_tag:
                        continue
                    candidate = strong.get_text(" ", strip=True)
                    if candidate:
                        date_str = candidate
                        break

                desc_tag = li.find("p")
                desc = desc_tag.get_text(" ", strip=True) if desc_tag else ""

                detail = {
                    "title": title,
                    "link": full_link,
                    "source": "Town of Georgina • Upcoming Event",
                    "date": date_str,
                    "location": location,
                    "category": "upcoming_events",
                    "summary": _truncate(desc) if desc else f"Upcoming community event in Georgina ({date_str}).",
                }
                list_details[raw_path] = detail

                norm_title = title.lower()
                if norm_title not in seen_upcoming_titles and len(upcoming_events) < upcoming_limit:
                    seen_upcoming_titles.add(norm_title)
                    upcoming_events.append(detail)

            if len(upcoming_events) >= upcoming_limit:
                break

        if first_page_soup is not None:
            script_tag = first_page_soup.find("script", {"data-drupal-selector": "drupal-settings-json"})
            if script_tag and script_tag.string:
                settings = json.loads(script_tag.string)
                fc_views = settings.get("fullCalendarView", [])
                raw_calendar_events = []
                for view_item in fc_views:
                    opts_raw = view_item.get("calendar_options", "{}")
                    opts = json.loads(opts_raw) if isinstance(opts_raw, str) else opts_raw
                    raw_calendar_events.extend(opts.get("events", []))

                now = datetime.now()
                parsed_upcoming = []
                parsed_past = []
                seen_past_titles = set()

                for ev in raw_calendar_events:
                    start_str = ev.get("start", "")
                    raw_url = ev.get("url", "").strip()
                    title = " ".join(html.unescape(ev.get("title", "")).split())
                    if not start_str or not title or not raw_url:
                        continue

                    try:
                        start_dt = date_parser.parse(start_str).replace(tzinfo=None)
                    except Exception:
                        continue

                    full_url = urljoin(BASE_GEORGINA_URL, raw_url)
                    if start_dt >= now:
                        parsed_upcoming.append((start_dt, title, raw_url, full_url))
                    else:
                        parsed_past.append((start_dt, title, raw_url, full_url))

                parsed_upcoming.sort(key=lambda x: x[0])
                for start_dt, title, raw_url, full_url in parsed_upcoming:
                    if len(upcoming_events) >= upcoming_limit:
                        break
                    norm_title = title.lower()
                    if norm_title in seen_upcoming_titles:
                        continue

                    seen_upcoming_titles.add(norm_title)
                    rich = list_details.get(raw_url)
                    if rich:
                        upcoming_events.append(rich)
                    else:
                        date_fmt = (
                            start_dt.strftime("%a, %b %d, %Y • %I:%M %p").replace(" 0", " ")
                            if (start_dt.hour or start_dt.minute)
                            else start_dt.strftime("%a, %b %d, %Y")
                        )
                        summary = _fetch_page_summary(
                            full_url,
                            fallback=f"Upcoming Georgina community event scheduled for {date_fmt}.",
                        )
                        upcoming_events.append({
                            "title": title,
                            "link": full_url,
                            "source": "Town of Georgina • Upcoming Event",
                            "date": date_fmt,
                            "location": "",
                            "category": "upcoming_events",
                            "summary": summary,
                        })

                if past_limit > 0:
                    parsed_past.sort(key=lambda x: x[0], reverse=True)
                    for start_dt, title, raw_url, full_url in parsed_past:
                        if len(past_events) >= past_limit:
                            break
                        norm_title = title.lower()
                        if norm_title in seen_past_titles:
                            continue
                        seen_past_titles.add(norm_title)

                        date_fmt = start_dt.strftime("%b %d, %Y")
                        summary = _fetch_page_summary(
                            full_url,
                            fallback=f"Recent Georgina community event held on {date_fmt}.",
                        )
                        past_events.append({
                            "title": title,
                            "link": full_url,
                            "source": "Town of Georgina • Past Event",
                            "date": f"Held {date_fmt}",
                            "location": "",
                            "category": "past_events",
                            "summary": summary,
                        })

    except Exception as exc:
        print(f"Warning: Georgina events calendar scrape failed: {exc}")

    return {
        "upcoming": upcoming_events,
        "past": past_events,
    }


def get_stephen_leacock_theatre_events(limit: int = 12) -> List[Dict[str, str]]:
    """
    Scrapes upcoming live performances, concerts, and shows at the
    Stephen Leacock Theatre of Performing Arts (130 Gwendolyn Blvd, Keswick)
    from its official TixHub box office schedule.
    """
    box_office_url = "https://secure1.tixhub.com/georgina/online/index.asp"
    if _is_blocked(box_office_url):
        print(f"Skipping blacklisted source: {box_office_url}")
        return []
    shows: List[Dict[str, str]] = []
    seen_titles = set()

    try:
        resp = requests.get(box_office_url, headers=DEFAULT_HEADERS, timeout=15)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")

        for tr in soup.find_all("tr"):
            link_tag = tr.find("a", class_="event", href=True)
            if not link_tag:
                continue

            title = " ".join(link_tag.get_text(" ", strip=True).split())
            if not title or title.lower() == "more info":
                continue

            norm_title = title.lower()
            if norm_title in seen_titles:
                continue

            times = [t.get_text(" ", strip=True) for t in tr.find_all("time")]
            date_raw = times[0] if len(times) >= 1 else ""
            time_raw = times[1] if len(times) >= 2 else ""

            date_label = date_raw
            if date_raw:
                try:
                    dt = date_parser.parse(date_raw)
                    date_label = dt.strftime("%a, %b %d, %Y")
                except Exception:
                    date_label = date_raw

            if time_raw:
                date_label = f"{date_label} • {time_raw}" if date_label else time_raw

            full_link = urljoin(box_office_url, link_tag["href"].strip())
            seen_titles.add(norm_title)
            shows.append({
                "title": title,
                "link": full_link,
                "source": "Stephen Leacock Theatre",
                "date": date_label,
                "location": "Stephen Leacock Theatre • 130 Gwendolyn Blvd, Keswick",
                "category": "concerts_shows",
                "summary": (
                    f"Live performance at the Stephen Leacock Theatre of Performing Arts "
                    f"in Keswick ({date_label}). Tickets available online via TixHub."
                ),
            })

            if len(shows) >= limit:
                break
    except Exception as exc:
        print(f"Warning: Stephen Leacock Theatre scrape failed: {exc}")

    return shows


def get_georgina_library_events(limit: int = 10) -> List[Dict[str, str]]:
    """
    Scrapes upcoming programs, clubs, and workshops from the Georgina Public
    Library homepage feed and monthly calendar (Keswick, Sutton & Pefferlaw branches).
    """
    home_url = "https://www.georginalibrary.ca/"
    cal_base = "https://calendar.georginalibrary.ca"
    if _is_blocked(home_url) or _is_blocked(cal_base):
        print(f"Skipping blacklisted source: {home_url}")
        return []
    events: List[Dict[str, str]] = []
    seen_titles = set()

    try:
        resp = requests.get(home_url, headers=DEFAULT_HEADERS, timeout=15)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")

        for li in soup.select("ul.gs-feed-list-events li"):
            a_tag = li.select_one("a.gs-feed-list-title[href]") or li.find("a", href=True)
            if not a_tag:
                continue

            title = " ".join(a_tag.get_text(" ", strip=True).split())
            if not title:
                continue

            norm_title = title.lower()
            if norm_title in seen_titles:
                continue

            month_el = li.select_one(".gs-feed-list-month")
            day_el = li.select_one(".gs-feed-list-day")
            time_el = li.select_one(".gs-feed-list-time")

            date_parts = []
            if month_el and day_el:
                date_parts.append(f"{month_el.get_text(strip=True)} {day_el.get_text(strip=True)}")
            if time_el:
                date_parts.append(" ".join(time_el.get_text(" ", strip=True).split()))
            date_label = " • ".join(date_parts)

            full_link = urljoin(cal_base, a_tag["href"].strip())
            seen_titles.add(norm_title)
            events.append({
                "title": title,
                "link": full_link,
                "source": "Georgina Public Library",
                "date": date_label,
                "location": "Georgina Public Library (Keswick / Sutton / Pefferlaw)",
                "category": "library_events",
                "summary": f"Upcoming program at Georgina Public Library ({date_label}).",
            })
            if len(events) >= limit:
                return events
    except Exception as exc:
        print(f"Warning: Georgina Public Library home feed scrape failed: {exc}")

    try:
        now = datetime.now()
        today_prefix = now.strftime("%Y-%m-%d")
        next_month_year = now.year + (1 if now.month == 12 else 0)
        next_month = 1 if now.month == 12 else now.month + 1
        month_urls = [
            f"{cal_base}/default/Month",
            f"{cal_base}/default/Month?StartDate={next_month_year}-{next_month:02d}-01",
        ]

        for m_url in month_urls:
            resp = requests.get(m_url, headers=DEFAULT_HEADERS, timeout=15)
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, "html.parser")

            for a_tag in soup.select("a[href*='/Detail/'], a[href*='/detail/']"):
                title = " ".join(a_tag.get_text(" ", strip=True).split()).rstrip(":")
                href = a_tag["href"].strip()
                if not title or len(title) < 4:
                    continue

                m = re.search(r"/[Dd]etail/(\d{4}-\d{2}-\d{2})-(\d{4})-", href)
                if not m:
                    continue

                date_iso, time_hhmm = m.group(1), m.group(2)
                if date_iso < today_prefix:
                    continue

                norm_title = title.lower()
                if norm_title in seen_titles:
                    continue

                try:
                    dt = datetime.strptime(f"{date_iso} {time_hhmm}", "%Y-%m-%d %H%M")
                    date_label = dt.strftime("%a, %b %d, %Y • %I:%M %p").replace(" 0", " ")
                except Exception:
                    date_label = date_iso

                full_link = urljoin(cal_base, href)
                seen_titles.add(norm_title)
                events.append({
                    "title": title,
                    "link": full_link,
                    "source": "Georgina Public Library",
                    "date": date_label,
                    "location": "Georgina Public Library",
                    "category": "library_events",
                    "summary": f"Upcoming library workshop or community program scheduled for {date_label}.",
                })
                if len(events) >= limit:
                    break
            if len(events) >= limit:
                break
    except Exception as exc:
        print(f"Warning: Georgina Public Library calendar scrape failed: {exc}")

    return events


def get_chamber_of_commerce_events(limit: int = 10) -> List[Dict[str, str]]:
    """
    Scrapes upcoming business workshops, networking sessions, and community partner
    events from the Georgina Chamber of Commerce (https://www.georginachamber.com/events/).
    """
    url = "https://www.georginachamber.com/events/"
    if _is_blocked(url):
        print(f"Skipping blacklisted source: {url}")
        return []
    events: List[Dict[str, str]] = []
    seen_titles = set()

    try:
        resp = requests.get(url, headers=DEFAULT_HEADERS, timeout=15)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")

        for card in soup.select("div.card.gz-events-card"):
            title_link = card.select_one("h5.gz-card-title a[href]") or card.find("a", href=True)
            if not title_link:
                continue

            title = " ".join(title_link.get_text(" ", strip=True).split())
            href = urljoin(url, title_link["href"].strip())
            norm_title = title.lower()
            if not title or norm_title in seen_titles:
                continue

            date_span = card.select_one("li.gz-card-date span")
            date_label = " ".join(date_span.get_text(" ", strip=True).split()) if date_span else ""

            cats = [
                " ".join(c.get_text(" ", strip=True).split())
                for c in card.select(".gz-events-cat .gz-cat")
            ]
            cats = [c for c in cats if c]
            cat_str = ", ".join(cats) if cats else "Local Business & Community"

            seen_titles.add(norm_title)
            events.append({
                "title": title,
                "link": href,
                "source": "Georgina Chamber of Commerce",
                "date": date_label,
                "location": "Georgina, ON",
                "category": "chamber_events",
                "summary": (
                    f"Georgina Chamber of Commerce & community listing ({date_label}). "
                    f"Categories: {cat_str}."
                ),
            })
            if len(events) >= limit:
                break
    except Exception as exc:
        print(f"Warning: Georgina Chamber of Commerce events scrape failed: {exc}")

    return events


def get_eventbrite_events(limit: int = 8) -> List[Dict[str, str]]:
    """
    Scrapes upcoming Eventbrite events across Georgina, Keswick, Jackson's Point,
    Pefferlaw, and Sutton West directory pages using embedded JSON-LD schema.
    Prioritizes hyper-local Georgina venues first, followed by adjacent North
    York Region / Lake Simcoe towns.
    """
    urls = [
        "https://www.eventbrite.ca/d/canada--georgina/all-events/",
        "https://www.eventbrite.ca/d/canada--keswick/all-events/",
        "https://www.eventbrite.ca/d/canada--jacksons-point/all-events/",
        "https://www.eventbrite.ca/d/canada--pefferlaw/all-events/",
        "https://www.eventbrite.ca/d/canada--sutton-west/all-events/",
    ]
    today_iso = datetime.now().strftime("%Y-%m-%d")
    candidates = []
    seen_titles = set()

    for url in urls:
        if _is_blocked(url):
            print(f"Skipping blacklisted source: {url}")
            continue
        try:
            resp = requests.get(url, headers=DEFAULT_HEADERS, timeout=15)
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, "html.parser")

            for s_tag in soup.find_all("script", type="application/ld+json"):
                if not s_tag.string:
                    continue
                data = json.loads(s_tag.string)
                if not isinstance(data, dict) or "itemListElement" not in data:
                    continue

                for entry in data.get("itemListElement", []):
                    ev = entry.get("item", {}) if isinstance(entry, dict) else {}
                    if not isinstance(ev, dict) or ev.get("@type") != "Event":
                        continue

                    title = " ".join(html.unescape(ev.get("name", "")).split())
                    ev_url = ev.get("url", "").strip()
                    start_raw = ev.get("startDate", "").strip()
                    desc = " ".join(html.unescape(ev.get("description", "")).split())
                    if not title or not ev_url or not start_raw:
                        continue

                    if start_raw[:10] < today_iso:
                        continue

                    norm_title = title.lower()
                    if norm_title in seen_titles:
                        continue

                    loc = ev.get("location", {}) if isinstance(ev.get("location"), dict) else {}
                    venue_name = " ".join(loc.get("name", "").split())
                    addr = loc.get("address", {}) if isinstance(loc.get("address"), dict) else {}
                    region = addr.get("addressRegion", "").strip().upper()
                    city = " ".join(addr.get("addressLocality", "").split())
                    street = " ".join(addr.get("streetAddress", "").split())

                    if region and region != "ON":
                        continue

                    city_low = city.lower()
                    if city_low in GEORGINA_LOCALITIES:
                        tier = 1
                    elif city_low in NEARBY_LOCALITIES:
                        tier = 2
                    else:
                        continue

                    try:
                        dt = date_parser.parse(start_raw)
                        date_label = dt.strftime("%a, %b %d, %Y")
                    except Exception:
                        date_label = start_raw[:10]

                    loc_parts = [p for p in (venue_name, street, city) if p]
                    # Deduplicate identical venue_name == street
                    dedup_loc = []
                    for p in loc_parts:
                        if not dedup_loc or p.lower() != dedup_loc[-1].lower():
                            dedup_loc.append(p)
                    location_str = " • ".join(dedup_loc) if dedup_loc else f"{city}, ON"

                    seen_titles.add(norm_title)
                    candidates.append((
                        tier,
                        start_raw[:10],
                        {
                            "title": title,
                            "link": ev_url,
                            "source": f"Eventbrite • {city}" if city else "Eventbrite",
                            "date": date_label,
                            "location": location_str,
                            "category": "eventbrite_meetup",
                            "summary": _truncate(desc) if desc else f"Upcoming Eventbrite event in {city}, ON ({date_label}).",
                        },
                    ))
        except Exception as exc:
            print(f"Warning: Eventbrite scrape failed for {url}: {exc}")

    candidates.sort(key=lambda x: (x[0], x[1]))
    return [item for _, _, item in candidates[:limit]]


def get_meetup_events(limit: int = 6) -> List[Dict[str, str]]:
    """
    Scrapes upcoming Meetup group events in the Keswick / Georgina / North York Region
    corridor from Meetup's discovery page JSON-LD and Apollo state.
    """
    url = "https://www.meetup.com/find/?location=ca--on--keswick&source=EVENTS&distance=twentyFiveMiles"
    if _is_blocked(url):
        print(f"Skipping blacklisted source: {url}")
        return []
    events: List[Dict[str, str]] = []
    seen_titles = set()
    today_iso = datetime.now().strftime("%Y-%m-%d")

    try:
        resp = requests.get(url, headers=DEFAULT_HEADERS, timeout=15)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")

        # 1. Extract from JSON-LD Event array
        for s_tag in soup.find_all("script", type="application/ld+json"):
            if not s_tag.string:
                continue
            data = json.loads(s_tag.string)
            if not isinstance(data, list):
                continue

            for ev in data:
                if not isinstance(ev, dict) or ev.get("@type") != "Event":
                    continue
                title = " ".join(html.unescape(ev.get("name", "")).split())
                ev_url = ev.get("url", "").strip()
                start_raw = ev.get("startDate", "").strip()
                desc = " ".join(html.unescape(ev.get("description", "")).split())
                # Strip markdown formatting characters from Meetup descriptions
                desc = re.sub(r"[*_#`]+", "", desc).strip()

                if not title or not ev_url or (start_raw and start_raw[:10] < today_iso):
                    continue

                norm_title = title.lower()
                if norm_title in seen_titles:
                    continue

                date_label = start_raw[:10]
                if start_raw:
                    try:
                        dt = date_parser.parse(start_raw)
                        date_label = dt.strftime("%a, %b %d, %Y • %I:%M %p").replace(" 0", " ")
                    except Exception:
                        pass

                loc = ev.get("location", {}) if isinstance(ev.get("location"), dict) else {}
                venue_name = loc.get("name", "") if isinstance(loc, dict) else ""
                addr = loc.get("address", {}) if isinstance(loc.get("address"), dict) else {}
                city = addr.get("addressLocality", "") if isinstance(addr, dict) else ""
                location_str = " • ".join(p for p in (venue_name, city) if p) or "Georgina / York Region"

                seen_titles.add(norm_title)
                events.append({
                    "title": title,
                    "link": ev_url,
                    "source": "Meetup • Local Group",
                    "date": date_label,
                    "location": location_str,
                    "category": "eventbrite_meetup",
                    "summary": _truncate(desc) if desc else f"Upcoming local Meetup gathering ({date_label}).",
                })
                if len(events) >= limit:
                    return events

        # 2. Supplement from __NEXT_DATA__ Apollo State if needed
        next_tag = soup.find("script", id="__NEXT_DATA__")
        if next_tag and next_tag.string and len(events) < limit:
            nd = json.loads(next_tag.string)
            apollo = nd.get("props", {}).get("pageProps", {}).get("__APOLLO_STATE__", {})
            for key, val in apollo.items():
                if not key.startswith("Event:") or not isinstance(val, dict):
                    continue
                title = " ".join(html.unescape(val.get("title") or "").split())
                ev_url = (val.get("eventUrl") or "").strip()
                start_raw = (val.get("dateTime") or "").strip()
                desc = re.sub(r"[*_#`]+", "", " ".join(html.unescape(val.get("description") or "").split())).strip()
                if not title or not ev_url or (start_raw and start_raw[:10] < today_iso):
                    continue

                norm_title = title.lower()
                if norm_title in seen_titles:
                    continue

                date_label = start_raw[:10]
                if start_raw:
                    try:
                        dt = date_parser.parse(start_raw)
                        date_label = dt.strftime("%a, %b %d, %Y • %I:%M %p").replace(" 0", " ")
                    except Exception:
                        pass

                seen_titles.add(norm_title)
                events.append({
                    "title": title,
                    "link": ev_url,
                    "source": "Meetup • Local Group",
                    "date": date_label,
                    "location": "Georgina / York Region",
                    "category": "eventbrite_meetup",
                    "summary": _truncate(desc) if desc else f"Upcoming local Meetup gathering ({date_label}).",
                })
                if len(events) >= limit:
                    break
    except Exception as exc:
        print(f"Warning: Meetup scrape failed: {exc}")

    return events


def get_private_and_venue_events(limit: int = 18) -> List[Dict[str, str]]:
    """
    Aggregates private business events and local Georgina venue calendars:
    1. The Briars Resort & Spa (Jackson's Point) — briars.ca/briars-resort-event-calendar
    2. Hospice Georgina (Sutton) — hospicegeorgina.com/events
    3. Custom Private Business Submissions — data/private_events.json and
       optional PRIVATE_EVENTS_CSV_URL (Google Sheet CSV feed).
    """
    events: List[Dict[str, str]] = []
    seen_titles = set()
    today_iso = datetime.now().strftime("%Y-%m-%d")

    # 1. Scrape The Briars Resort & Spa Event Calendar (Jackson's Point)
    briars_url = "https://www.briars.ca/briars-resort-event-calendar"
    if not _is_blocked(briars_url):
        try:
            resp = requests.get(briars_url, headers=DEFAULT_HEADERS, timeout=15)
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, "html.parser")

            for a_tag in soup.select("a[href*='/event-details/']"):
                title = " ".join(a_tag.get_text(" ", strip=True).split())
                href = urljoin(briars_url, a_tag["href"].strip())
                if not title or len(title) < 5 or title.lower() in ("rsvp", "buy tickets", "learn more"):
                    continue

                norm_title = title.lower()
                if norm_title in seen_titles or _is_blocked(href, source_url=briars_url):
                    continue

                seen_titles.add(norm_title)
                events.append({
                    "title": title,
                    "link": href,
                    "source_url": briars_url,
                    "source": "The Briars Resort & Spa",
                    "date": "Upcoming Resort Event",
                    "location": "The Briars Resort & Spa • 55 Hedge Rd, Jackson's Point",
                    "category": "private_business_events",
                    "summary": (
                        f"Special lakeside event hosted at The Briars Resort & Spa in "
                        f"Jackson's Point: {title}."
                    ),
                })
        except Exception as exc:
            print(f"Warning: The Briars Resort event scrape failed: {exc}")

    # 2. Scrape Hospice Georgina Upcoming Community Events (Sutton)
    hospice_url = "https://www.hospicegeorgina.com/events"
    if not _is_blocked(hospice_url):
        try:
            resp = requests.get(hospice_url, headers=DEFAULT_HEADERS, timeout=15)
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, "html.parser")

            for a_tag in soup.select("a[href^='/events/']"):
                title = " ".join(a_tag.get_text(" ", strip=True).split())
                href = a_tag["href"].strip()
                if (
                    not title
                    or title.lower() in ("ics", "google calendar")
                    or "view event" in title.lower()
                    or "format=ics" in href.lower()
                ):
                    continue

                m = re.match(r"^/events/(\d{4})/(\d{1,2})/(\d{1,2})/", href)
                if not m:
                    continue
                y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
                date_iso = f"{y:04d}-{mo:02d}-{d:02d}"
                if date_iso < today_iso:
                    continue

                norm_title = title.lower()
                full_link = urljoin(hospice_url, href)
                if norm_title in seen_titles or _is_blocked(full_link, source_url=hospice_url):
                    continue

                date_label = datetime(y, mo, d).strftime("%b %d, %Y")
                seen_titles.add(norm_title)
                events.append({
                    "title": title,
                    "link": full_link,
                    "source_url": hospice_url,
                    "source": "Hospice Georgina",
                    "date": date_label,
                    "location": "The Link • 20849 Dalton Rd, Sutton",
                    "category": "private_business_events",
                    "summary": f"Upcoming Hospice Georgina community event scheduled for {date_label}.",
                })
        except Exception as exc:
            print(f"Warning: Hospice Georgina events scrape failed: {exc}")

    # 3. Small Vendor Portal Submissions, Auto-Scrape Vendor Websites & Directory Crawler
    try:
        vendor_items = get_small_vendor_events(limit=12)
        for v_item in vendor_items:
            v_title = " ".join((v_item.get("title") or "").split())
            if not v_title or v_title.lower() in seen_titles:
                continue
            seen_titles.add(v_title.lower())
            events.append(v_item)
    except Exception as exc:
        print(f"Warning: Small vendor events aggregation failed: {exc}")

    # 4. Load Custom Private Business Events from data/private_events.json
    json_path = Path(__file__).resolve().parent.parent / "data" / "private_events.json"
    if json_path.exists():
        try:
            custom_items = json.loads(json_path.read_text(encoding="utf-8"))
            for item in custom_items:
                if not isinstance(item, dict):
                    continue
                expires = item.get("expires_after", "")
                if expires and expires < today_iso:
                    continue
                title = " ".join(item.get("title", "").split())
                if not title or title.lower() in seen_titles:
                    continue
                seen_titles.add(title.lower())
                events.append({
                    "title": title,
                    "link": item.get("link", "https://yourdomain.ca/news"),
                    "source": item.get("source", "Georgina Local Business"),
                    "date": item.get("date", "Upcoming"),
                    "location": item.get("location", "Georgina, ON"),
                    "category": "private_business_events",
                    "summary": _truncate(item.get("summary", "")),
                })
        except Exception as exc:
            print(f"Warning: Failed reading data/private_events.json: {exc}")

    # 4. Optional Google Sheet / Remote CSV Feed (PRIVATE_EVENTS_CSV_URL)
    csv_url = os.environ.get("PRIVATE_EVENTS_CSV_URL", "").strip()
    if csv_url:
        try:
            resp = requests.get(csv_url, headers=DEFAULT_HEADERS, timeout=15)
            resp.raise_for_status()
            reader = csv.DictReader(io.StringIO(resp.text))
            for row in reader:
                title = " ".join((row.get("title") or "").split())
                expires = (row.get("expires_after") or "").strip()
                if not title or (expires and expires < today_iso) or title.lower() in seen_titles:
                    continue
                seen_titles.add(title.lower())
                events.append({
                    "title": title,
                    "link": (row.get("link") or "https://yourdomain.ca/news").strip(),
                    "source": (row.get("source") or "Georgina Local Business").strip(),
                    "date": (row.get("date") or "Upcoming").strip(),
                    "location": (row.get("location") or "Georgina, ON").strip(),
                    "category": "private_business_events",
                    "summary": _truncate((row.get("summary") or "").strip()),
                })
        except Exception as exc:
            print(f"Warning: Failed fetching PRIVATE_EVENTS_CSV_URL: {exc}")

    return events[:limit]


def aggregate_content() -> Tuple[List[Dict[str, str]], List[Dict[str, Any]]]:
    """
    Consolidates all scraped news, events, and partner perks into a single normalized list.
    Also returns a structured `crawl_audit` list detailing the crawl status, URL, item count,
    and timestamps for every single source crawled.
    """
    blacklist = _refresh_blacklist()
    if blacklist:
        print(f"Loaded {len(blacklist)} active URL/domain blacklist rule(s) from Supabase.")

    all_content: List[Dict[str, str]] = []
    crawl_audit: List[Dict[str, Any]] = []

    def _track(name: str, url: str, category: str, fetcher_fn):
        ts = datetime.utcnow().isoformat() + "Z"
        try:
            items = fetcher_fn() or []
            crawl_audit.append({
                "source_name": name,
                "source_url": url,
                "category": category,
                "status": "success" if items else "empty",
                "items_count": len(items),
                "crawled_at": ts,
                "notes": f"Successfully retrieved {len(items)} items" if items else "Source responded but returned 0 items",
            })
            return items
        except Exception as exc:
            crawl_audit.append({
                "source_name": name,
                "source_url": url,
                "category": category,
                "status": "error",
                "items_count": 0,
                "crawled_at": ts,
                "notes": f"Scrape error: {exc}",
            })
            return []

    # 1. Local Journalism, Community News & Tourism
    all_content.extend(_track(
        "The Georgina Post (RSS)",
        "https://georginapost.com/feed/",
        "local_news",
        lambda: get_georgina_post_feed(limit=5)
    ))
    all_content.extend(_track(
        "Reddit r/GeorginaOntario (RSS)",
        "https://www.reddit.com/r/GeorginaOntario/.rss",
        "local_news",
        lambda: get_reddit_rss_feed("GeorginaOntario", limit=6)
    ))
    all_content.extend(_track(
        "Reddit r/Keswick (RSS)",
        "https://www.reddit.com/r/Keswick/.rss",
        "local_news",
        lambda: get_reddit_rss_feed("Keswick", limit=6)
    ))
    all_content.extend(_track(
        "Admin-Scheduled Newsroom & RSS Sources",
        "https://yourdomain.ca/staff/sources.html",
        "local_news",
        lambda: get_scheduled_newsroom_rss_sources(limit_per_source=5)
    ))
    all_content.extend(_track(
        "Explore & Choose Georgina Tourism & Economic Blogs",
        "https://www.exploregeorgina.ca/blog",
        "news",
        lambda: get_explore_and_choose_georgina(limit_per_site=3)
    ))

    # 2. Town of Georgina Newsroom, Council Highlights & Public Notices
    all_content.extend(_track(
        "Town of Georgina — Newsroom & Council Highlights",
        "https://www.georgina.ca/municipal-government/newsroom/media-releases",
        "municipal_news",
        lambda: get_municipal_announcements(media_limit=6, council_limit=2, notices_limit=2)
    ))

    # 3. Town of Georgina Upcoming Community Events
    def _fetch_town_events():
        ev = get_georgina_events(upcoming_limit=26, past_limit=0, max_pages=3)
        return (ev.get("upcoming") or []) + (ev.get("past") or [])
    
    all_content.extend(_track(
        "Town of Georgina — Events Calendar",
        "https://www.georgina.ca/living-here/events-calendar",
        "upcoming_events",
        _fetch_town_events
    ))

    # 4. Stephen Leacock Theatre
    all_content.extend(_track(
        "Stephen Leacock Theatre (TixHub Box Office)",
        "https://secure1.tixhub.com/georgina/online/index.asp",
        "theatre_events",
        lambda: get_stephen_leacock_theatre_events(limit=12)
    ))

    # 5. Georgina Public Library
    all_content.extend(_track(
        "Georgina Public Library Programs & Calendar",
        "https://calendar.georginalibrary.ca/default/Month",
        "library_events",
        lambda: get_georgina_library_events(limit=10)
    ))

    # 6. Georgina Chamber of Commerce
    all_content.extend(_track(
        "Georgina Chamber of Commerce & B2B Events",
        "https://www.georginachamber.com/events/",
        "chamber_events",
        lambda: get_chamber_of_commerce_events(limit=10)
    ))

    # 7. Eventbrite & Meetup
    all_content.extend(_track(
        "Eventbrite (Keswick & Surrounding Corridors)",
        "https://www.eventbrite.ca/d/canada--keswick/events/",
        "eventbrite_meetup",
        lambda: get_eventbrite_events(limit=8)
    ))
    all_content.extend(_track(
        "Meetup (Keswick & South Lake Simcoe)",
        "https://www.meetup.com/find/?location=ca--on--keswick&source=EVENTS",
        "eventbrite_meetup",
        lambda: get_meetup_events(limit=6)
    ))

    # 8. Private Business & Local Venues (Briars Resort, Hospice, etc.)
    all_content.extend(_track(
        "The Briars Resort, Hospice Georgina & Local Venues",
        "https://www.briars.ca/briars-resort-event-calendar",
        "private_business_events",
        lambda: get_private_and_venue_events(limit=18)
    ))

    # 9. Small Vendor Portal Submissions & Curated Directories
    all_content.extend(_track(
        "Small Vendor Portal Submissions & Directory Auto-Scrapes",
        "https://yourdomain.ca/news/portal.html",
        "private_business_events",
        lambda: get_small_vendor_events(limit=16, blacklist=blacklist)
    ))

    # 10. Your Community Approved Partner Deals
    all_content.extend(_track(
        "Your Community Featured Local Perks & Partner Deals (Supabase)",
        "https://yourdomain.ca/partner",
        "partner_deals",
        lambda: fetch_approved_partner_deals(limit=12)
    ))

    # 11. Normalize every destination URL and enforce URL/domain blacklist filtering
    filtered_content: List[Dict[str, str]] = []
    blocked_count = 0
    for item in all_content:
        raw_link = item.get("link", "")
        normalized_link = normalize_destination_url(raw_link)
        source_url = item.get("source_url", "")
        if _is_blocked(normalized_link, source_url=source_url, title=item.get("title", "")) or _is_blocked(raw_link, source_url=source_url, title=item.get("title", "")):
            blocked_count += 1
            continue
        item["link"] = normalized_link
        filtered_content.append(item)

    if blocked_count > 0:
        print(f"URL Blacklist Filter: Excluded {blocked_count} article(s)/event(s) based on active blacklist rules.")

    # 12. Cross-Source RapidFuzz Deduplication
    from src.deduplication import deduplicate_events
    deduped_content, dupes_removed = deduplicate_events(filtered_content, threshold=85.0)
    if dupes_removed > 0:
        print(f"RapidFuzz Deduplication: Eliminated {dupes_removed} cross-source duplicate item(s).")

    # 13. Optional Enrichment (Text & Image Processing, gated by ENABLE_ENRICHMENT=true)
    if os.environ.get("ENABLE_ENRICHMENT", "").strip().lower() in ("1", "true", "yes"):
        from src.enrichment import deduplicate_items, enrich_text_item, load_site_config, process_item_image
        site_cfg = load_site_config()
        deduped_content = [
            process_item_image(enrich_text_item(item, site_config=site_cfg), site_config=site_cfg)
            for item in deduplicate_items(deduped_content)
        ]
        print(f"Enrichment Module: Processed {len(deduped_content)} item(s).")

    return deduped_content, crawl_audit
