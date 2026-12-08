# Setup

About 30 minutes. You need a GitHub account and an Apify account (the free plan is enough to start).

## 1. Copy the repo

Click **Use this template** (or fork) on GitHub. Make it private if the dashboard shouldn't be public (see the README note about Pages on private repos).

## 2. Describe the people

Edit `config/people.json`:

| Field | What to put |
|---|---|
| `company` | Shown in the page header |
| `name` | The name exactly as it appears on LinkedIn |
| `role` | Shown under the name |
| `name_regex` | Matches the name in text, e.g. `\\bmaya\\s+stone\\b`. Add spelling variants with `\|` |
| `context_regex` | A word that must appear next to the name on web pages: the company, a product, a niche term. This is what filters out namesakes |
| `own_authors` | The person's author name on social platforms |
| `own_domains` | Sites the person controls: company site, personal blog |

Add or remove people freely; the page draws one card per person.

`kinds` and `noise.drop` are shared rules. Add a pattern to `noise.drop` when a namesake keeps getting through (their job, town or sport usually works).

## 3. Create the Apify tasks

In Apify Console, open each actor, fill the input, then **Save as a new task**.

**Google search** (`apify/google-search-scraper`)
- Queries, one per line, for each person: `"Maya Stone" "Acme Cloud"`, `"Maya Stone" podcast`, `"Maya Stone" interview`
- Results per page: 10. Date range: past month (weekly runs overlap a little; duplicates are removed).

**LinkedIn posts** (`harvestapi/linkedin-post-search`)
- Search query: the exact name in quotes, one per person. Posted limit: past week.

**X** (`xquik/x-tweet-scraper`), optional
- Search: the exact name in quotes. Limit: past week.

Schedule all tasks weekly (for example Monday morning). The GitHub workflow runs on Tuesday and picks up the latest successful run of each task.

## 4. Add secrets

Repo → Settings → Secrets and variables → Actions → New repository secret:

| Secret | Value |
|---|---|
| `APIFY_TOKEN` | Apify → Settings → API & Integrations |
| `TASK_GOOGLE` | The task ID from its URL |
| `TASK_LINKEDIN` | The task ID |
| `TASK_X` | The task ID (optional) |

A source without its secret is skipped.

## 5. Publish

1. Settings → Pages → Deploy from a branch → `main` / `docs`.
2. Actions → Weekly collection → Run workflow.
3. When it finishes, open the Pages URL. The yellow "Demo data" badge disappears once real data arrives.

## Troubleshooting

| Problem | Check |
|---|---|
| Still shows demo data | `APIFY_TOKEN` set, at least one task ID set, the task has a successful run |
| A namesake shows up | Tighten `context_regex` or add their job or town to `noise.drop` |
| A real mention is missing | The page doesn't contain the context word. Add another word to `context_regex` (`acme cloud\|acme platform`) |
| Own posts count as "others" | `own_authors` must match the author name exactly as the platform shows it |
