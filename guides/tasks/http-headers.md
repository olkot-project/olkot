# Read page status and response headers

A successful request can still return the wrong content type for a parser.

## Prepare the request

Supply the public URL whose response you need to inspect. Use public data only.

Send this example to `search_resources` at `https://olkot.com/mcp` or POST the same JSON to `https://olkot.com/api/v1/search`. Mark test HTTP requests with `User-Agent: OLKOT test`.

```json
{
  "q": "Check the HTTP status and response headers of https://www.sqlite.org/index.html for me.",
  "mode": "call"
}
```

## Decide whether to proceed

Expect `inspect_http_headers`. Stop if `id` is null or the action differs. Review the proposed endpoint, permissions, freshness and arguments. OLKOT returns a plan. The provider call requires separate approval by your application.

Match the final host, HTTP status and content type. Preserve the distinction between an upstream error and a reader refusing the request.

## Reuse or switch

Refresh after a cache, hosting or redirect change.

The sample used [Instant IndexNow](https://olkot.com/resources/instant-indexnow) on 2026-12-24. The plan suggested [Benchline](https://olkot.com/resources/benchline) as a backup. Both tools rely on the same source. A source outage can affect both. Check the backup's own inputs before use. Historical success does not guarantee security or availability.

[Compare providers](../alternatives/instant-indexnow.md) · [All tasks](../README.md)
