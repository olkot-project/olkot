# Inspect a public URL redirect chain

A migration check needs the route to the final page, including intermediate redirects.

## Prepare the request

Use a public HTTPS address without credentials or private parameters. Use public data only.

Send this example to `search_resources` at `https://olkot.com/mcp` or POST the same JSON to `https://olkot.com/api/v1/search`. Mark test HTTP requests with `User-Agent: OLKOT test`.

```json
{
  "q": "Show the HTTP redirect chain for https://www.perl.org/ for a migration review.",
  "mode": "call"
}
```

## Decide whether to proceed

Expect `read_redirect_chain`. Stop if `id` is null or the action differs. Review the proposed endpoint, permissions, freshness and arguments. OLKOT returns a plan. The provider call requires separate approval by your application.

Read every status and destination. A single successful response at the requested URL can mean zero redirects. Treat a loop as a failure.

## Reuse or switch

Repeat after a routing or canonical URL change.

The sample used [Instant IndexNow](https://olkot.com/resources/instant-indexnow) on 2026-12-24. The plan suggested [devpack developer tools](https://olkot.com/resources/mcp-devpack-developer-tools) as a backup. Both tools rely on the same source. A source outage can affect both. Check the backup's own inputs before use. Historical success does not guarantee security or availability.

[Compare providers](../alternatives/instant-indexnow.md) · [All tasks](../README.md)
