# Read a crate download count

A package adoption report may require a public registry counter.

## Prepare the request

Use the published crate name on crates.io. Use public data only.

Send this example to `search_resources` at `https://olkot.com/mcp` or POST the same JSON to `https://olkot.com/api/v1/search`. Mark test HTTP requests with `User-Agent: OLKOT test`.

```json
{
  "q": "How many downloads are recorded for the crate jsonwebtoken on crates.io?",
  "mode": "call"
}
```

## Decide whether to proceed

Expect `get_crate_metadata`. Stop if `id` is null or the action differs. Review the proposed endpoint, permissions, freshness and arguments. OLKOT returns a plan. The provider call requires separate approval by your application.

Distinguish total downloads from recent downloads and counters for a single version. Record the date with the number. Downloads do not measure unique users.

## Reuse or switch

Use the same counter definition for each comparison.

The sample used [EndText](https://olkot.com/resources/endtext) on 2026-12-24. The plan suggested [Pipeworx Web Fetch](https://olkot.com/resources/pipeworx-web-fetch) as a backup. Both tools rely on the same source. A source outage can affect both. Check the backup's own inputs before use. Historical success does not guarantee security or availability.

[Compare providers](../alternatives/endtext.md) · [All tasks](../README.md)
