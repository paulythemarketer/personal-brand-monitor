# Personal brand monitor

Buyers check people before they check companies. They look up the founder before a first call and the salesperson before a demo. Most teams have no idea what those searches turn up: who quotes their CEO, which podcasts their head of sales has been on, whether anyone besides the person themselves ever mentions them.

This is a weekly dashboard for that. It tracks named people (founders, executives, sales, experts) and separates what they publish themselves from what others say about them.

**[See the demo →](https://paulythemarketer.github.io/personal-brand-monitor/)** (two fictional people at a fictional company)

![Dashboard](docs/cover.png)

## What it shows

For each person:

- **Mentions and share by others.** A name that only appears in its owner's posts isn't a brand yet. The share written by other people is the number to grow.
- **Per week, own vs others.** Whether talks, podcasts and posts actually lead to people talking about them.
- **What kind.** Podcasts, events and talks, interviews, quotes in articles, lists and awards, directory profiles, social posts.
- **Who amplifies them.** The authors and sites that mention the person most. Usually the first people to thank, and the first to pitch next time.
- **Social reactions** on posts by and about the person.

Below that, a feed of every mention with filters by person, author (own or others) and kind.

## How it works

```
Apify tasks (Google, LinkedIn, X)  →  scripts/fetch.py  →  data/raw/mentions.json
                                                             ↓
config/people.json (names, namesake rules, kinds)  →  scripts/build.py  →  docs/data.json  →  docs/index.html (GitHub Pages)
```

- **Schedule:** a GitHub Action runs weekly, pulls the latest Apify runs, rebuilds the data and commits it. The page updates by itself.
- **Namesakes:** most names belong to more than one person. A web page counts only if it has the person's name and a context word, usually the company. Social posts are kept on the exact name. The demo includes a realtor, a dentist and a chess player with the same names, all filtered out.
- **Own vs others:** "own" means the person wrote it or it's on one of their own domains.
- **Kinds:** plain regular expressions in `config/people.json`. Cheap, repeatable and easy to check.
- **No Apify token yet?** The build falls back to demo data, so the page always works.

## Set it up

Full walkthrough in [SETUP.md](SETUP.md). Short version:

1. Use this repo as a template (or fork it).
2. Edit `config/people.json`: company, names, context words, own domains.
3. In Apify, create tasks for Google search, LinkedIn post search and (optionally) X search with the queries from the config, and schedule them weekly.
4. Add repo secrets: `APIFY_TOKEN`, `TASK_GOOGLE`, `TASK_LINKEDIN`, `TASK_X`.
5. Turn on GitHub Pages from `main` / `docs`, then run the workflow once by hand.

Cost: two people, weekly, stays within a few dollars of Apify credit a month.

Keep the repo private if the people you track would rather their dashboard wasn't public. GitHub Pages on private repos needs a paid GitHub plan; otherwise run the scripts locally and open `docs/index.html`.

## Run locally

```bash
python3 scripts/make_demo.py     # demo data
python3 scripts/build.py         # writes docs/data.json
cd docs && python3 -m http.server 8000   # open http://localhost:8000
python3 -m unittest discover -s tests
```

Python 3.8+, no dependencies.

## Limits

- Search finds public pages and posts only. Private groups, newsletters behind sign-up and most podcasts' audio aren't covered unless a page mentions the name.
- LinkedIn post search finds posts that mention the name; a person's own posts show up when their name is in the post or as its author.
- Kinds and the own/others split are rule-based. Check a few rows when you add a new person.

## Related

- [social-listening-monitor](https://github.com/paulythemarketer/social-listening-monitor): the same setup for a brand, with market pain threads, reviews and AI visibility.

## License

MIT
