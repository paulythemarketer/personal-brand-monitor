import json, os, sys, unittest
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import build

def row(**kw):
    base = {"run_date": "2026-01-05", "source": "Web", "title": "", "text": "", "url": "https://news.example/a", "posted": "2026-01-05", "author": "", "reactions": 0}
    return {**base, **kw}

class Tagging(unittest.TestCase):
    def test_namesake_dropped_without_context(self):
        self.assertEqual(build.tag(row(title="Maya Stone wins chess open")), [])

    def test_web_kept_with_context(self):
        t = build.tag(row(title="Episode 3: Maya Stone of Acme Cloud on pricing", url="https://pod.example/ep-3"))
        self.assertEqual((t[0]["person"], t[0]["kind"], t[0]["own"]), ("Maya Stone", "Podcast", False))

    def test_own_post_and_own_domain(self):
        t = build.tag(row(source="LinkedIn", text="We crossed 1,000 teams", author="Maya Stone", reactions=50))
        self.assertTrue(t[0]["own"]); self.assertEqual(t[0]["kind"], "Own post")
        t = build.tag(row(title="Maya Stone on shipping", text="Acme Cloud blog", url="https://acmecloud.example/blog/x"))
        self.assertTrue(t[0]["own"])

    def test_social_kept_on_exact_name(self):
        t = build.tag(row(source="LinkedIn", text="Great talk by Leo Park today", author="Dana Whitfield"))
        self.assertEqual((t[0]["person"], t[0]["own"], t[0]["kind"]), ("Leo Park", False, "LinkedIn post"))

    def test_noise_dropped(self):
        self.assertEqual(build.tag(row(title="Leo Park, DDS", text="Acme Cloud")), [])

class Summary(unittest.TestCase):
    def test_counts(self):
        rows = build.tag(row(source="LinkedIn", text="x", author="Maya Stone", reactions=10)) + \
               build.tag(row(source="LinkedIn", text="thanks Maya Stone", author="Omar Haddad", reactions=5, posted="2026-01-13"))
        s = build.summarize(rows, build.PEOPLE[0])
        self.assertEqual((s["total"], s["third"], s["third_share"], s["reactions"], s["new_this_week"]), (2, 1, 50, 15, 1))

if __name__ == "__main__":
    unittest.main()
