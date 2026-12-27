"""python -m unittest"""
import unittest
from datetime import datetime, timezone

from feeds import published
from hand_picked import choose
from pictures import feed_image

NOW = datetime(2026, 12, 26, 14, tzinfo=timezone.utc)


def story(url, date, **more):
    return {"url": url, "date": date, "title": url, "source": "Us", **more}


class HandPicked(unittest.TestCase):
    def test_only_recent_stories_that_were_not_posted_newest_first(self):
        picks = choose([
            story("https://a.com/old", "2026-11-20"),
            story("https://a.com/posted", "2026-12-25"),
            story("https://a.com/first", "2026-12-01"),
            story("https://a.com/newest", "2026-12-26"),
            story("https://a.com/not-yet", "2026-12-27"),
        ], {"posted": [{"url": "http://www.a.com/posted/?utm=1"}]}, NOW)
        self.assertEqual([c["entry"].link for c in picks], ["https://a.com/newest", "https://a.com/first"])

    def test_a_picture_on_the_website_gets_a_full_link(self):
        entry = choose([story("https://a.com/x", "2026-12-26", image="src/news_src/x.jpg")], {"posted": []}, NOW)[0]["entry"]
        self.assertEqual(feed_image(entry), "https://ubsoco.com/src/news_src/x.jpg")
        self.assertEqual(published(entry).date().isoformat(), "2026-12-26")


if __name__ == "__main__":
    unittest.main()
