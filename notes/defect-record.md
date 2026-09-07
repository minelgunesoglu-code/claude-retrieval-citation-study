# Defect record

The first pass of this study reported zero failed runs. That was wrong. The
correction is published here rather than quietly folded into a re-run.

## What happened

All 140 outstanding requests were submitted as a single batch. In **20 of the 150
runs** a search request was issued but no results came back. The harvesting code
handled only the branch where `web_search_tool_result.content` is a list of
results; on failure the API returns a single error object instead, and that
branch did nothing. Those 20 runs therefore looked like runs where the model had
simply chosen not to search.

## How it was caught

The count of runs that issued a search (127) did not match the count of runs with
results (107). The billing trace settled it: those 20 runs had issued **41
searches**, of which **0 were billed**. The API does not charge for a failed
search, so a gap between searches issued and searches billed means searches
broke.

The likely cause is documented behaviour: the Batches API throttles web search
per organization, and 140 requests carrying searches went out at once.

## What was done

1. `harvest()` now records a `search_errors` field, so an error can never again
   be read as an absence of searching.
2. The 20 affected runs were deleted and re-run, in a batch of 20. All returned
   results. Cost of the re-run: $0.99.
3. Every figure published from this study is computed from the cleaned data.

## What to do differently

Split batches carrying web search into groups of about 50. After every fetch,
compare searches issued against searches billed; they should be equal. An HTTP
200 on the request says nothing about whether the searches inside it succeeded.
