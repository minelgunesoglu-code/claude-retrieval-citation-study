#!/usr/bin/env python3
"""
The Claude Retrieval and Citation Study, round one.

Puts each query in queries.tsv to the Claude API three times with the web search
server tool, and records two lists per request:

  stage 1 (retrieval) - every URL the search tool returned
  stage 2 (selection) - every URL Claude cited in its answer

The split is the point of the study. A domain cannot be cited before it has been
retrieved, so keeping the two lists apart separates "the search never returned
us" from "the search returned us and the model passed us over". A single overlap
percentage collapses them and loses the finding.

Requests go through the Batch API, which halves the token price. Results are not
immediate, which is fine for research.

  python3 run.py submit --runs 1 --limit 10   # cheap pilot: 10 requests
  python3 run.py status                       # has the batch ended
  python3 run.py fetch                        # download results, print the cost
  python3 run.py submit --runs 3              # send everything still missing

ONE THING TO GET RIGHT IF YOU REUSE THIS. The Batches API throttles web search
per organization. Sending 140 requests as a single batch made 20 of them come
back with failed searches, and because a failed search still returns HTTP 200
the failure is easy to miss. Split large batches (50 at a time is comfortable),
and check that `usage.server_tool_use.web_search_requests` matches the number of
search calls the model actually made: a failed search is not billed, so a gap
between the two means searches broke. See notes/defect-record.md.
"""
import argparse, json, pathlib, sys, time

HERE = pathlib.Path(__file__).resolve().parent
RAW = HERE.parent / "data" / "raw"
BATCHES = HERE / "batches.tsv"
ENV = pathlib.Path.home() / ".anthropic-key"   # one line: sk-ant-...

MODEL = "claude-sonnet-5"
MAX_TOKENS = 3000
TOOL = {
    "type": "web_search_20260209",
    "name": "web_search",
    # Direct call, so the search results come back in full rather than being
    # filtered inside code execution. Stage 1 needs the raw URL list.
    "allowed_callers": ["direct"],
    "max_uses": 4,
    # Location is pinned so runs stay comparable with each other and with the
    # earlier round this frame was carried over from.
    "user_location": {"type": "approximate", "country": "US",
                      "timezone": "America/New_York"},
}
# Sonnet 5 BATCH pricing (50% off) plus the flat per-search fee.
# Read from platform.claude.com/docs/en/about-claude/pricing on 2026-09-07.
PRICE_IN, PRICE_OUT, PRICE_SEARCH = 1/1e6, 5/1e6, 10/1000


def client():
    key = ENV.read_text().strip() if ENV.exists() else ""
    if not key:
        sys.exit(f"No API key. Put one line, sk-ant-..., in {ENV}")
    import anthropic
    return anthropic.Anthropic(api_key=key, base_url="https://api.anthropic.com")


def queries():
    rows = (HERE.parent / "data" / "queries.tsv").read_text().splitlines()[1:]
    return [dict(zip(("qid", "intent", "query"), r.split("\t")[:3]))
            for r in rows if r.strip()]


def pending(runs):
    return [(r, q) for r in range(1, runs + 1) for q in queries()
            if not (RAW / f"r{r}" / f"q{q['qid']}.json").exists()]


def host(url):
    return url.split("/")[2].lower().removeprefix("www.") if "://" in url else ""


def harvest(blocks):
    """Pull the stage-1 and stage-2 lists out of one response.

    A search error is not swallowed. On failure the API returns a single error
    object in place of the result list, and that goes into `errors`. The first
    version of this function only handled the list branch, which is how 20 failed
    runs came to look like runs where Claude had chosen not to search.
    """
    searched, retrieved, cited, answer, errors = [], [], [], [], []
    for b in blocks:
        t = b.get("type")
        if t == "server_tool_use" and b.get("name") == "web_search":
            searched.append(b.get("input", {}).get("query", ""))
        elif t == "web_search_tool_result":
            body = b.get("content")
            if isinstance(body, list):            # a result list, not an error
                for r in body:
                    retrieved.append({"url": r.get("url"), "title": r.get("title"),
                                      "page_age": r.get("page_age")})
            elif isinstance(body, dict):
                errors.append(body.get("error_code", "unknown"))
        elif t == "text":
            answer.append(b.get("text", ""))
            for c in (b.get("citations") or []):
                cited.append({"url": c.get("url"), "title": c.get("title"),
                              "cited_text": c.get("cited_text", "")})
    return searched, retrieved, cited, "".join(answer), errors


def cmd_submit(a):
    todo = pending(a.runs)
    if a.limit:
        todo = todo[:a.limit]
    if not todo:
        print("Nothing to send, every run is already downloaded.")
        return
    reqs = [{
        "custom_id": f"r{r}-q{q['qid']}",
        "params": {"model": MODEL, "max_tokens": MAX_TOKENS,
                   "messages": [{"role": "user", "content": q["query"]}],
                   "tools": [TOOL]},
    } for r, q in todo]

    batch = client().messages.batches.create(requests=reqs)
    with BATCHES.open("a") as f:
        f.write(f"{batch.id}\t{len(reqs)}\t{time.strftime('%Y-%m-%dT%H:%M:%S')}\n")
    print(f"Sent {len(reqs)} requests. Batch: {batch.id}\nNext: python3 run.py status")


def open_batches():
    if not BATCHES.exists():
        return []
    return [l.split("\t")[0] for l in BATCHES.read_text().splitlines() if l.strip()]


def cmd_status(a):
    c = client()
    for bid in open_batches():
        b = c.messages.batches.retrieve(bid)
        n = b.request_counts
        print(f"{bid}  {b.processing_status}  ok={n.succeeded} errored={n.errored} "
              f"canceled={n.canceled} expired={n.expired} processing={n.processing}")


def cmd_fetch(a):
    c = client()
    spent = wrote = errs = 0
    qmap = {q["qid"]: q for q in queries()}
    for bid in open_batches():
        b = c.messages.batches.retrieve(bid)
        if b.processing_status != "ended":
            print(f"{bid} has not ended ({b.processing_status}), skipped.")
            continue
        for entry in c.messages.batches.results(bid):
            run, qid = entry.custom_id.removeprefix("r").split("-q")
            if entry.result.type != "succeeded":
                errs += 1
                print(f"  FAILED {entry.custom_id}: {entry.result.type}")
                continue
            msg = entry.result.message.model_dump()
            searched, retrieved, cited, answer, errors = harvest(msg["content"])
            u = msg["usage"]
            n_search = (u.get("server_tool_use") or {}).get("web_search_requests", 0)
            cost = (u["input_tokens"] * PRICE_IN + u["output_tokens"] * PRICE_OUT
                    + n_search * PRICE_SEARCH)
            spent += cost
            wrote += 1

            out = RAW / f"r{run}" / f"q{qid}.json"
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(json.dumps({
                "run": int(run), "qid": int(qid),
                "intent": qmap[qid]["intent"], "query": qmap[qid]["query"],
                "model": MODEL, "batch": bid,
                "searched": searched,
                "retrieved": retrieved,
                "retrieved_hosts": [host(r["url"]) for r in retrieved],
                "search_errors": errors,
                "cited": cited,
                "cited_hosts": [host(x["url"]) for x in cited],
                "answer": answer,
                "usage": {"input": u["input_tokens"], "output": u["output_tokens"],
                          "searches": n_search, "cost_usd": round(cost, 4)},
            }, ensure_ascii=False, indent=1))
    if wrote:
        print(f"\nWrote {wrote} results ({errs} failed). This batch cost "
              f"${spent:.2f}, ${spent/wrote:.3f} per request.")
    else:
        print("No new results.")


def cmd_plan(a):
    n = len(queries())
    print(f"{n} queries x {a.runs} runs = {n*a.runs} requests; "
          f"{len(pending(a.runs))} still missing. Model: {MODEL} (batch).")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("submit", "status", "fetch", "plan"):
        p = sub.add_parser(name)
        p.add_argument("--runs", type=int, default=3)
        p.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    {"submit": cmd_submit, "status": cmd_status,
     "fetch": cmd_fetch, "plan": cmd_plan}[a.cmd](a)
