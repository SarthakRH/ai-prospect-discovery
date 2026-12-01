<h1 align="center">Prospect Finder</h1>
<p align="center">Find public profiles and published contact details from an audience and a location.</p>
<p align="center"><a href="#quick-start">Quick start</a> · <a href="#api">API</a> · <a href="#how-discovery-works">How discovery works</a> · <a href="#tests">Tests</a></p>

<p align="center"><img src="docs/screenshots/search-demo.gif" alt="The search radar sweeps, progress advances, and prospect cards appear" width="880"></p>

The demo and screenshots use fictional example records. The search interface, animations, filters and exports are captured from the running app.

## What it does

- Turns a query such as `Restaurant owners in Dubai UAE` into a structured audience and location.
- Searches public listings, indexed social profiles and YouTube channels. It checks selected businesses’ own websites for published contact links.
- Groups links for the same prospect and shows the evidence behind each strong or partial match.
- Filters by platform or contact availability and exports the currently visible results as CSV.
- Includes dark and light themes, animated search progress, a scanning radar, staggered result cards and reduced-motion support.

## Screenshots

| Search | Search in progress |
| --- | --- |
| ![Dark-mode search screen with radar and example queries](docs/screenshots/01-landing.png) | ![Search progress and current stage](docs/screenshots/02-search-progress.png) |

| Results in dark mode | Results in light mode |
| --- | --- |
| ![Result cards with platform filters and match evidence](docs/screenshots/03-results-dark.png) | ![The same results in the light theme](docs/screenshots/04-results-light.png) |

<details>
<summary>Mobile view</summary>
<img src="docs/screenshots/05-mobile.png" width="360" alt="Search page on a narrow mobile screen">
</details>

## Quick start

Use Docker with Compose, or Python 3.12 for a local install. Run the commands from the repository root.

```bash
git clone https://github.com/SarthakRH/ai-prospect-discovery.git
cd ai-prospect-discovery
cp .env.example .env
```

On PowerShell, use `Copy-Item .env.example .env`.

### Configure live search

| Environment variable | Purpose |
| --- | --- |
| `SERPER_API_KEY` | Web and business listing search |
| `YOUTUBE_API_KEY` | YouTube Data API v3 channel search |
| `OPENROUTER_API_KEY` | Authenticates model requests when using the gateway configured in the example |
| `PRIMARY_PROVIDER`, `PRIMARY_MODEL` | Select the configured provider and a model ID that supports tool calls or schema-constrained JSON |
| `FALLBACK_PROVIDER`, `FALLBACK_MODEL` | Optional fallback when the primary model fails |
| `MAX_SERP_CALLS`, `MAX_SITE_FETCHES`, `RATE_LIMIT` | Set per-request budgets and request limits |

Use the model ID shown in your provider account. Fill in the matching API key and leave `FALLBACK_MODEL` blank to skip fallback. `.env.example` lists the remaining settings and defaults. Keep credentials in your local `.env`.

```bash
docker compose up --build -d
docker compose run --rm api python -m scripts.check_keys
```

Open [the web app](http://localhost:4000/), [Swagger UI](http://localhost:4000/docs), or [the health endpoint](http://localhost:4000/health). The UI and API documentation load without keys. Live query parsing requires a configured model, and each search integration needs its own key.

### Run locally

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 4000
```

On Windows, replace the activation command with `.\.venv\Scripts\Activate.ps1`.

## API

| Method and route | Purpose |
| --- | --- |
| `GET /` | Search interface |
| `GET /health` | Process status and configuration flags |
| `GET /docs` | Interactive API documentation |
| `POST /prospect-discovery` | Run a discovery query of 3–200 characters |

```bash
curl -X POST 'http://localhost:4000/prospect-discovery?include_evidence=true&include_possible=true' \
  -H 'Content-Type: application/json' \
  -d '{"query":"Restaurant owners in Dubai UAE"}'
```

The default response includes `success`, `query`, `total_prospects` and `prospects`. Each prospect has a name, any available location and a list of `{platform, link}` entries.

- `include_evidence=true` adds match signals and source records, interpreted intent, per-platform status and request metadata.
- `include_possible=true` includes partial matches alongside strong matches.
- Structured errors use `success: false` and an `error` object. Invalid input, rate limiting and model unavailability can return `422`, `429` and `503`, respectively.

## How discovery works

```mermaid
flowchart LR
    A[Audience and location] --> B[Structured intent]
    B --> C[Query templates]
    C --> D[Parallel source adapters]
    D --> E[Profile and website enrichment]
    E --> F[Identity resolution]
    F --> G[Evidence and ranking]
    G --> H[Web cards, JSON and CSV]
```

1. **Interpret.** Extract the audience, interests, location aliases and exclusions into a validated schema.
2. **Search.** Build source-specific queries from templates and run adapters in parallel within request budgets.
3. **Enrich.** Canonicalize profile URLs and extract links from eligible owned websites, subject to robots rules and fetch limits. Email, phone and WhatsApp entries come from published sources.
4. **Group.** Merge records using strong identity signals such as a shared canonical URL, published contact or verified cross-link.
5. **Rank.** Check topic and location evidence, verify quoted text against source content, and return strong matches by default.

| Source | How it is used |
| --- | --- |
| Google listings and websites | Serper business listings and web search |
| LinkedIn, Instagram, Facebook, X and Threads | Profile URLs surfaced by the public search index |
| YouTube | Channel search through the YouTube Data API |
| Email, phone and WhatsApp | Published links or contact details extracted from accessible sources |

Public index coverage and freshness vary by platform. Broad hobby searches can return few strong matches. Evidence helps you review relevance, and source status identifies skipped, unconfigured or unavailable integrations. The app does not send messages.

## Project layout

```text
app/main.py        FastAPI routes and error handling
app/platforms/     Source adapters
app/services/      Intent, search, enrichment, grouping and ranking
app/utils/         Fetching, normalization, validation and cache
app/static/       Search interface
scripts/          Setup, key checks and smoke tests
tests/            Offline unit and API tests
```

## Tests

```bash
python -m pytest
# or
docker compose run --rm api python -m pytest
```

The offline suite mocks external services and covers API responses, URL and contact validation, duplicate detection, extraction and relevance. `python -m scripts.check_keys` makes live provider requests and needs the credentials you intend to verify.
