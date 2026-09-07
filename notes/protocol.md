# Protocol

## The question

How much of what an AI assistant cites is decided by its retrieval, and how much
by its selection? Those are two different steps and "we were not cited" covers
both without saying which one happened.

## Design

| | |
|---|---|
| Queries | 50 B2B-SaaS buyer questions across four intents |
| Runs | 3 per query, separate requests |
| Requests | 150 |
| Model | `claude-sonnet-5` |
| Tool | `web_search_20260209`, `allowed_callers: ["direct"]`, `max_uses: 4` |
| Location | US / America/New_York, pinned |
| Extended thinking | off |
| Delivery | Batch API |
| Collected | 7 September 2026 |
| Cost | $6.05, including the re-run described in `defect-record.md` |

The first twelve queries were carried over unchanged from an earlier round on
other engines, so those twelve can be compared across studies.

Intent split: recommendation 19, comparison 13, alternatives 10, how-to 8.
Selection rule: a question a B2B software buyer would actually type. At most four
queries per category, so no single vertical dominates. Brand names appear only in
comparison and alternatives queries.

## The two stages

Calling the tool directly means the response carries the search result blocks
alongside the answer, so each request yields two lists:

1. **Retrieved** - every URL in the `web_search_tool_result` blocks. This is what
   the search handed to the model. A domain that is not here cannot be cited.
2. **Cited** - every URL in the answer's `citations`. This is what the model chose.

Keeping them apart is the method. A single overlap percentage collapses the two
and loses the distinction the study exists to measure.

## The brand-retrieval measurement

Twenty-three of the fifty queries name a brand in the query text. For those, the
brand under discussion is fixed by the query and needs no extraction from the
answer, which removes the largest source of judgement from this measurement.

Each brand was given its set of known domains, deliberately generous: Freshdesk
maps to both `freshdesk.com` and `freshworks.com`, WooCommerce to `woocommerce.com`,
`woo.com`, `wordpress.org` and `automattic.com`, and so on. A brand counts as
retrieved if any retrieved host matches one of its domains or a subdomain of one.
The generous map returns exactly the same figure as a one-domain-per-brand map,
28.7%, which is the check that the result is not an artefact of the mapping.

The per-pair rows are published in `data/brand-retrieval.csv` with the domain set
used for each brand, so any individual mapping can be disputed and the figure
recomputed.

An earlier attempt measured this by extracting product names from the answer text
and matching them against retrieved domains. That approach moved between 86.5%
and 80.5% depending on how loosely names were matched, which meant the matching
rule rather than the data was setting the number. It was abandoned in favour of
the query-named subset above. It is described here because the discarded method
is part of what a reader needs in order to judge the surviving one.

## What this round does not measure

1. **No comparison against an underlying search index.** The top results of any
   web search engine were not collected for these 50 queries, so nothing here
   tests whether an assistant inherits the rankings of the index beneath it.
2. **The surface is the Claude API's web search tool, not claude.ai.** Whether
   the two use the same search provider is not documented by Anthropic. Do not
   generalize these figures to the consumer product.
3. **One model, one language, one vertical.** `claude-sonnet-5`, English,
   B2B-SaaS buyer questions.
4. **Location pinned to the US**, search capped at `max_uses: 4`. The highest
   search count observed in any run was 3, so the cap did not bind in practice.
5. **Twenty runs were re-run about twenty minutes after the first pass** (see
   `defect-record.md`). The index may have moved in between. Given that the same
   query run twice overlaps at Jaccard 0.506 anyway, no weight should be put on
   any single domain's presence or absence; the aggregate figures are what this
   study supports.

## Runs where no search happened

Runs in which the model did not search are kept, recorded with nothing retrieved
and nothing cited. They are not discarded, because they are the finding on how-to
queries rather than missing data.
