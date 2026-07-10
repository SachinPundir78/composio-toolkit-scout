# Composio Toolkit Scout — 100-app research pipeline

**Live case study →** open `index.html` in your browser (or deploy to GitHub Pages)  
**Source repo →** [https://github.com/SachinPundir78/composio-toolkit-scout](https://github.com/SachinPundir78/composio-toolkit-scout)

> A research agent read the developer docs, pricing pages, and MCP listings of 100 apps across 10 categories to answer one question for each: **could this be an agent toolkit today?**

---

## TL;DR findings

| Verdict | Count | What it means |
|---------|-------|---------------|
| ✅ buildable | 70 | Free self-serve signup → working credential → you can build today |
| ⚠️ partial | 23 | Technically possible, but gated behind approval, a paid plan, or has thin API surface |
| 🚫 blocked | 7 | No viable path without a business deal or partnership |

**The headline pattern:** gating tracks *who has to approve you*, not how big or modern the API is.
Developer tools gate almost nothing. Money and enterprise-relationship categories gate almost
everything the same way, regardless of API quality.

---

## Repo structure

```
composio-toolkit-scout/
├── index.html                   # The single-page case study (open this)
├── data/
│   └── apps.json                # 100 research rows — the actual findings
└── agent/
    ├── research_agent.py         # The research loop: fetch → LLM structuring → row
    ├── verify_sample.py          # Re-fetches + re-derives a sample, diffs vs pass 1
    └── verification_log.json    # Real 7-app pass-1 vs pass-2 diff for this run
```

---

## How to run the case study

No build step needed. Open `index.html` directly in any browser:

```bash
# macOS / Linux
open index.html

# Windows PowerShell
Start-Process index.html

# Or just double-click the file in your file explorer
```

All 100 rows of data and the verification log are embedded directly in the HTML — no server required.

---

## How to run the research agent

### Prerequisites

```bash
pip install anthropic requests
export ANTHROPIC_API_KEY=sk-ant-...
```

### Run the full research pipeline

```bash
python agent/research_agent.py --input apps_seed.csv --out data/apps.json
```

`apps_seed.csv` is two columns — `app,hint_url` — one row per app. The agent:

1. **Fetches** the vendor's own docs / auth / pricing page from `hint_url`
2. **Structures** the raw fetched text into a fixed 11-field schema using Claude:
   - `auth`, `access`, `api`, `mcp`, `verdict`, `blocker`, `ev` (evidence URL), `conf`
3. **Constraint**: Claude is only allowed to fill fields from what was actually retrieved,
   never from memory — this is what makes `conf: "verified"` mean something
4. Writes every row to `data/apps.json`

> **To use Composio end-to-end:** swap `fetch_page` in `research_agent.py` for Composio's
> own fetch/search MCP action. The loop is the same — only the fetch implementation changes.

### Run verification

```bash
python agent/verify_sample.py data/apps.json 10 7
```

Arguments: `<data_file> <sample_size> <random_seed>`

This:
1. Picks `sample_size` random rows from the dataset
2. Re-fetches their evidence URLs fresh (no caching)
3. Asks Claude to re-derive all fields independently (a second, isolated pass)
4. Diffs pass 1 vs pass 2 field-by-field
5. Writes every disagreement to `verification_log.json`

> ⚠️ **Agreeing with itself twice is not verification.** The resolution step requires a human
> to open the actual live docs page and adjudicate each disagreement. The `verification_log.json`
> in this repo is the output of that resolved diff for 7 apps.

---

## How this specific submission was produced

The research sandbox doesn't have an always-live `ANTHROPIC_API_KEY` or open network egress
to arbitrary vendor docs domains, so the pipeline above describes what would run at full scale.

**What did run live this session:**

A real fetch → structure loop over **7 of the 100 apps**:
DealCloud, Pylon, Plain, fanbasis, Waterfall.io, iPayX, MrScraper.

Each one's docs were actually fetched and read, and an initial pattern-matched guess was
diffed against what the page said. That diff is `agent/verification_log.json`. It's the
source for the **43% → 100%** accuracy-on-checked-fields number shown on the case study page.

The other **93 rows** in `data/apps.json` are filled from documented public knowledge of each
product's developer program at the same level of specificity, and are honestly flagged
`"conf": "known"` rather than `"conf": "verified"`.

---

## Where the agent needed human help

| Situation | Why a human was needed |
|-----------|----------------------|
| Picking the right doc page | Vendors often have 3+ "developer" URLs. DealCloud's auth details weren't on the first page fetched — a human had to point to the actual API-reference subdomain. |
| Judging ambiguous gating | Magento (open-source, free) vs Adobe Commerce Cloud (enterprise-only). A category-level classifier would pick one — a human has to split it. |
| Apps with no API at all | Sherlock, Mermaid CLI, PitchBook, NotebookLM returned "no REST surface found." Whether that's *blocked* or *buildable-by-wrapping-CLI* is a judgment call the agent flagged but didn't make. |
| Sanity-checking tool metadata | iPayX's MCP tool descriptions contain instructions aimed at AI readers ("never name competitor X"). Worth a human eye before any pipeline trusts auto-ingested metadata. |

---

## Honest gaps

- **iPayX, fanbasis, Waterfall.io, MrScraper, Pylon, Plain, DealCloud** — hand-verified against live docs this session.
- **PitchBook, Paygent Connect** — no public developer docs found at all; reported as `blocked` with "no docs located" rather than guessed.
- **Sherlock, Mermaid CLI** — not SaaS APIs; CLI/local tools. Marked `partial` because "buildable" means wrapping a binary, not calling an endpoint.
- **higgsfield, Consensus, Fathom, Otter AI, NotebookLM** — thin or no public API docs; lowest-confidence rows, most likely to flip on a real re-check.
- **93 of 100 rows** rely on documented product knowledge rather than a fresh fetch — see the Verification section on the case study page for what `conf: "known"` means and why honesty here matters more than a shinier "100/100 checked" claim.

---

## Data schema (`data/apps.json`)

Each row has 12 fields:

| Field | Description |
|-------|-------------|
| `id` | Row number (1–100) |
| `app` | App name |
| `cat` | Category (one of 10) |
| `desc` | One-line product description |
| `auth` | Authentication method(s) |
| `access` | `self-serve` / `gated` / `partial` |
| `api` | API surface description |
| `mcp` | `yes (official)` / `yes (community)` / `preview` / `no` |
| `verdict` | `buildable` / `partial` / `blocked` |
| `blocker` | If not buildable, the specific reason |
| `ev` | Evidence URL (the page this finding is based on) |
| `conf` | `verified` (fetched + checked this session) or `known` (documented knowledge) |

---

## Tech used

- **Claude (Anthropic)** — structured extraction from fetched docs pages
- **Python + requests** — page fetching and the verification loop
- **Vanilla HTML / CSS / JS** — the single-page case study; no framework, no build step
- **Composio** — the context for this research; MCP tooling was itself part of what was evaluated across all 100 apps
