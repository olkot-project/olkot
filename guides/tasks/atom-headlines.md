# Read the latest headlines from an Atom feed

A release feed can give an agent a short list of changes to inspect.

## Prepare the request

Provide the public Atom feed URL and the number of entries. Use public data only.

Send this example to `search_resources` at `https://olkot.com/mcp` or POST the same JSON to `https://olkot.com/api/v1/search`. Mark test HTTP requests with `User-Agent: OLKOT test`.

```json
{
  "q": "Get two latest headlines from the Atom feed https://github.com/astral-sh/ruff/releases.atom.",
  "mode": "call"
}
```

## Decide whether to proceed

Expect `read_tech_feed`. Stop if `id` is null or the action differs. Review the proposed endpoint, permissions, freshness and arguments. OLKOT returns a plan. The provider call requires separate approval by your application.

Check distinct identifiers, titles and published or updated times. Do not mistake the feed title for the first entry.

## Reuse or switch

Save the last entry ID and refresh when another update is needed.

The sample used [MCPGrid RSS Feed Reader](https://olkot.com/resources/mcpgrid-rss) on 2026-12-24. The plan suggested [CheckRSS](https://olkot.com/resources/checkrss) as a backup. Both tools rely on the same source. A source outage can affect both. Check the backup's own inputs before use. Historical success does not guarantee security or availability.

[Compare providers](../alternatives/mcpgrid-rss.md) · [All tasks](../README.md)
