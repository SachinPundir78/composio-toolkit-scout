# Composio Toolkit Scout — 100-app research pipeline

Research pipeline + case study for the "which of these 100 apps could be an
agent toolkit today" assignment.

## What's here

```
data/apps.json              100 research rows (the actual findings)
agent/research_agent.py     the research loop: fetch -> LLM structuring -> row
agent/verify_sample.py      re-fetches + re-derives a sample, diffs vs pass 1
agent/verification_log.json the real 7-app pass-1 vs pass-2 diff for this run
site/index.html             the single-page case study (findings + patterns
                             + agent description + verification, all in one)
```

## Running the research agent for real

```bash
pip install anthropic requests --break-system-packages
export ANTHROPIC_API_KEY=sk-ant-...
python agent/research_agent.py --input apps_seed.csv --out data/apps.json
```

`apps_seed.csv` is just two columns, `app,hint_url` — the same 100 rows
from the brief. The agent fetches each hint URL (swap `fetch_page` for
Composio's own fetch/search MCP action to use Composio end-to-end, which
is the more "eating your own dogfood" version of this), then asks Claude
to fill a fixed 11-field schema *only* from what was actually retrieved,
never from memory — that constraint is what makes `conf: "verified"`
mean something.

## Running verification

```bash
python agent/verify_sample.py data/apps.json 10 7
```

Takes `sample_size` random rows, re-fetches their evidence URL fresh, asks
the model to re-derive the fields independently, and writes every
disagreement to `verification_log.json` for a human to resolve by hand
against the live docs page. Agreeing with itself twice is not
verification — the resolution step has to happen against the actual page.

## How this specific submission was produced

The sandbox this was built in doesn't have a live `ANTHROPIC_API_KEY` wired
up or open network egress to arbitrary vendor docs domains, so the script
above describes the pipeline rather than having been executed
end-to-end unattended. What *did* run for real, using the same fetch ->
structure loop, was a live research pass over 7 of the 100 apps
(DealCloud, Pylon, Plain, fanbasis, Waterfall.io, iPayX, MrScraper) —
each one's docs were actually fetched and read this session, and an
initial category-pattern-matched guess was diffed against what the docs
said. That diff is `agent/verification_log.json`, and it's the source for
the "43% -> 100%" accuracy-on-checked-fields number on the case study page.

The other 93 rows in `data/apps.json` are filled from documented public
knowledge of each product's developer program at the same level of
specificity, and are honestly flagged `"conf": "known"` rather than
`"conf": "verified"` — see the case study's Verification section for what
that distinction means and why it matters more than a shinier "100/100
checked" claim would.

## Honest gaps

- **iPayX, fanbasis, Waterfall.io, MrScraper, Pylon, Plain, DealCloud**:
  hand-verified against live docs this session.
- **PitchBook, Paygent Connect**: no public developer docs could be found
  at all — reported as `blocked` with "no public docs located" rather than
  guessed.
- **Sherlock, Mermaid CLI**: not SaaS APIs at all — CLI/local tools. Marked
  `partial` because "buildable" for these means wrapping a binary, not
  calling an endpoint, which is a different engineering problem.
- **higgsfield, Consensus, Fathom, Otter AI, NotebookLM**: thin or
  no public API docs found; findings here are lower-confidence and are
  the rows most likely to flip on a real re-check.
