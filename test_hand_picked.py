"""python -m unittest"""
import unittest
from datetime import datetime, timezone
from unittest.mock import patch

from discord_post import post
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

    @patch("discord_post.requests.post")
    def test_the_text_and_picture_sent_to_discord_are_what_gets_saved(self, send):
        pick = choose([story("https://a.com/x", "2026-12-26", summary="<p>What it says.</p> <a>Continue reading...</a>", image="https://a.com/x.jpg")], {"posted": []}, NOW)[0]
        self.assertEqual(post("https://hook", pick), {"summary": "What it says.", "image": "https://a.com/x.jpg"})
        self.assertEqual(send.call_args.kwargs["json"]["embeds"][0]["description"], "What it says.")

    @patch("pictures.requests.get")
    @patch("discord_post.requests.post")
    def test_a_story_with_no_text_or_picture_uses_the_ones_on_its_page(self, send, page):
        page.return_value.text = """<meta property="og:image" content="/x.jpg"><meta name="twitter:image" content="https://a.com/x.jpg?a=1&amp;b=2">
            <meta content="It's what the page says." property="og:description">"""
        pick = choose([story("https://a.com/x", "2026-12-26")], {"posted": []}, NOW)[0]
        self.assertEqual(post("https://hook", pick), {"summary": "It's what the page says.", "image": "https://a.com/x.jpg?a=1&b=2"})


if __name__ == "__main__":
    unittest.main()
