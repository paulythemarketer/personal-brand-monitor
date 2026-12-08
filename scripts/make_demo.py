"""Write deterministic demo data to data/demo/mentions.json: 8 weeks of mentions for two fictional
people at a fictional company, including a few namesakes that the build should filter out.
Dates are relative to today, so the demo always looks current. Nothing here is real."""
import json
import pathlib
import random
from datetime import date, timedelta

ROOT = pathlib.Path(__file__).resolve().parent.parent
rnd = random.Random(42)
today = date.today()
start = today - timedelta(days=today.weekday()) - timedelta(weeks=7)  # Monday 7 weeks ago

OTHERS = ["Dana Whitfield", "Omar Haddad", "Julia Brandt", "Kenji Mori", "Sofia Reyes", "Tom Becker", "Aisha Bello", "Lukas Novak"]
OUTLETS = ["saasweekly.example", "builderspod.example", "growthnotes.example", "techround.example", "ops-digest.example", "b2bvoices.example"]

WEB = {
    "Maya Stone": [
        ("Episode 41: Maya Stone on pricing a product for small teams", "Acme Cloud founder Maya Stone talks pricing, churn and the first 100 customers on the Builders podcast.", "builderspod.example/ep-41"),
        ("Speakers announced for Cloud Ops Summit", "Keynote speakers include Maya Stone, founder of Acme Cloud, and four other operators.", "cloudopssummit.example/speakers"),
        ("Why small teams are leaving big suites", "\"Most teams use three features and ignore the other forty,\" said Maya Stone, CEO of Acme Cloud.", "saasweekly.example/small-teams"),
        ("40 founders to watch this year", "Maya Stone (Acme Cloud) made the list for building a profitable product with a team of twelve.", "growthnotes.example/40-founders"),
        ("In conversation with Maya Stone", "An interview with the Acme Cloud founder about hiring her first salesperson.", "techround.example/maya-stone-interview"),
        ("Maya Stone | Founder at Acme Cloud", "Profile of Maya Stone, founder and CEO at Acme Cloud.", "theorg.example/acme-cloud/maya-stone"),
        ("What we learned shipping weekly for a year", "Maya Stone writes on the Acme Cloud blog about release cadence.", "acmecloud.example/blog/shipping-weekly"),
        ("Webinar: onboarding without a CSM", "Join Maya Stone from Acme Cloud and Julia Brandt for a live session.", "ops-digest.example/webinar-onboarding"),
    ],
    "Leo Park": [
        ("How Acme Cloud built outbound from zero", "Leo Park, Head of Sales at Acme Cloud, shares the first sequences that worked.", "b2bvoices.example/acme-outbound"),
        ("Sales leaders panel: selling to ops teams", "Panelists: Leo Park (Acme Cloud), Sofia Reyes and Kenji Mori.", "salesmeetup.example/panel-ops"),
        ("Episode 12: the 15-minute discovery call", "Leo Park of Acme Cloud on keeping discovery short.", "pipelinepod.example/ep-12"),
        ("Leo Park | Head of Sales at Acme Cloud", "Profile of Leo Park at Acme Cloud.", "theorg.example/acme-cloud/leo-park"),
    ],
}
NAMESAKES = [
    ("Maya Stone, real estate agent in Portland", "Homes listed by Maya Stone, real estate agent.", "homes.example/maya-stone"),
    ("Maya Stone wins regional chess open", "Local player Maya Stone took first place on Sunday.", "citynews.example/chess"),
    ("Leo Park, DDS: family dentist", "Book an appointment with Leo Park DDS.", "smileclinic.example/leo-park"),
    ("Leo Park basketball highlights", "High school junior Leo Park scored 31 points.", "sportslocal.example/leo-park"),
]
OWN_POSTS = {
    "Maya Stone": ["We crossed 1,000 teams this week. Three things we did not expect on the way.",
                   "Hiring our second engineer for the platform team. Remote, EU time zones.",
                   "A customer asked why we don't have a free tier. Here's the honest answer.",
                   "Our pricing page went from 4 plans to 2. Conversion went up, support tickets went down.",
                   "Shipping weekly for a year: the one meeting we kept."],
    "Leo Park": ["The best discovery question I've used this quarter: what happens if you do nothing?",
                 "We stopped sending decks before the first call. Reply rates doubled.",
                 "Three things I look for when hiring an SDR."],
}
OTHER_POSTS = {
    "Maya Stone": ["Great talk by Maya Stone at Cloud Ops Summit on pricing for small teams.",
                   "Listened to Maya Stone on the Builders podcast. The part about churn is worth your 40 minutes.",
                   "Maya Stone's post on cutting plans from 4 to 2 is the clearest pricing case I've read this year.",
                   "Thanks Maya Stone for joining our webinar today, recording below."],
    "Leo Park": ["Leo Park ran the best panel of the day on selling to ops teams.",
                 "Stole Leo Park's 15-minute discovery call format. It works."],
}


def day_in(week, d=None):
    day = start + timedelta(weeks=week, days=d if d is not None else rnd.randint(0, 6))
    return min(day, today).isoformat()  # never in the future


def main():
    rows = []
    for person, items in WEB.items():
        for i, (title, text, url) in enumerate(items):
            w = min(7, i + rnd.randint(0, 2))
            rows.append({"run_date": day_in(w, 1), "source": "Web", "title": title, "text": text, "url": "https://" + url,
                         "posted": day_in(w), "author": "", "reactions": 0, "query": f"\"{person}\""})
    for i, (title, text, url) in enumerate(NAMESAKES):
        rows.append({"run_date": day_in(i * 2, 1), "source": "Web", "title": title, "text": text, "url": "https://" + url,
                     "posted": day_in(i * 2), "author": "", "reactions": 0, "query": "namesake"})
    for person, posts in OWN_POSTS.items():
        for i, text in enumerate(posts):
            w = round(i * 7 / max(len(posts) - 1, 1))
            rows.append({"run_date": day_in(w, 1), "source": "LinkedIn", "title": "", "text": text,
                         "url": f"https://linkedin.example/posts/{person.split()[0].lower()}-{i}", "posted": day_in(w),
                         "author": person, "reactions": rnd.randint(40, 320), "query": f"\"{person}\""})
    for person, posts in OTHER_POSTS.items():
        for i, text in enumerate(posts):
            w = min(7, 2 + i * 2)
            rows.append({"run_date": day_in(w, 1), "source": "LinkedIn", "title": "", "text": text,
                         "url": f"https://linkedin.example/posts/other-{person.split()[0].lower()}-{i}", "posted": day_in(w),
                         "author": OTHERS[(i + len(person)) % len(OTHERS)], "reactions": rnd.randint(8, 140), "query": f"\"{person}\""})
    rows.append({"run_date": day_in(6, 1), "source": "X", "title": "", "text": "Maya Stone's thread on pricing for small teams is a keeper.",
                 "url": "https://x.example/status/1", "posted": day_in(6), "author": "Tom Becker", "reactions": 57, "query": "\"Maya Stone\""})
    rows.sort(key=lambda r: r["posted"])
    out = ROOT / "data" / "demo" / "mentions.json"
    out.write_text(json.dumps(rows, ensure_ascii=False, indent=1))
    print(f"demo: {len(rows)} rows")


if __name__ == "__main__":
    main()
