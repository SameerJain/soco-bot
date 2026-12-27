"""Stories the club picked itself, in news.json on ubsoco.com. New ones go out before anything from the feeds."""
import sys
from datetime import date
from urllib.parse import urljoin

import feedparser
import requests

from feeds import url_key
from settings import HAND_PICKED_DAYS, HAND_PICKED_URL, UA


def hand_picked(state, now):
    """Recent hand-picked stories that haven't been posted, newest first, in the same shape as pick()."""
    try:
        resp = requests.get(HAND_PICKED_URL, headers={"User-Agent": UA}, timeout=20)
        resp.raise_for_status()
        return choose(resp.json(), state, now)
    except Exception as e:  # the feeds still have news when the website is down or the file has a typo
        print(f"Couldn't read the hand-picked stories: {e}", file=sys.stderr)
        return []


def choose(stories, state, now):
    posted = {url_key(p["url"]) for p in state["posted"]}
    new = [s for s in stories if url_key(s["url"]) not in posted
           and 0 <= (now.date() - date.fromisoformat(s["date"])).days <= HAND_PICKED_DAYS]
    return [{"score": 0, "source": s["source"], "points": 0, "comments": 0, "outlets": [], "entry": as_entry(s)}
            for s in sorted(new, key=lambda s: s["date"], reverse=True)]


def as_entry(story):
    """The story as if it had come from an RSS feed, so posting it needs no special case."""
    picture = story.get("image")
    return feedparser.FeedParserDict(
        link=story["url"], title=story["title"], summary=story.get("summary", ""),
        published_parsed=date.fromisoformat(story["date"]).timetuple(),
        media_content=[{"url": urljoin(HAND_PICKED_URL, picture)}] if picture else [])
