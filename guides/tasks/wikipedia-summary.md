# Retrieve an English Wikipedia summary

A short article extract helps identify a topic before reading the full page.

## Prepare the request

Use the specific article subject and the language you need. Use public data only.

Send this example to `search_resources` at `https://olkot.com/mcp` or POST the same JSON to `https://olkot.com/api/v1/search`. Mark test HTTP requests with `User-Agent: OLKOT test`.

```json
{
  "q": "Read a short English Wikipedia summary of Mount Kilimanjaro.",
  "mode": "call"
}
```

## Decide whether to proceed

Expect `extract_page`. Stop if `id` is null or the action differs. Review the proposed endpoint, permissions, freshness and arguments. OLKOT returns a plan. The provider call requires separate approval by your application.

Check the canonical title and source link. If the result is a disambiguation page, ask for a more specific subject.

## Reuse or switch

Refresh for a new revision and preserve the source for attribution.

The sample used [EndText](https://olkot.com/resources/endtext) on 2026-12-24. The plan suggested [ReadM3](https://olkot.com/resources/readm3) as a backup. Both tools rely on the same source. A source outage can affect both. Check the backup's own inputs before use. Historical success does not guarantee security or availability.

[Compare providers](../alternatives/endtext.md) · [All tasks](../README.md)
