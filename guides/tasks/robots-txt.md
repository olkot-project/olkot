# Read a site's robots.txt rules

Inspect published crawler guidance before planning a public collection job.

## Prepare the request

Use the robots.txt URL at the root of the relevant host. Use public data only.

Send this example to `search_resources` at `https://olkot.com/mcp` or POST the same JSON to `https://olkot.com/api/v1/search`. Mark test HTTP requests with `User-Agent: OLKOT test`.

```json
{
  "q": "Read https://www.mozilla.org/robots.txt to show the rules for crawlers.",
  "mode": "call"
}
```

## Decide whether to proceed

Expect `read_robots_txt`. Stop if `id` is null or the action differs. Review the proposed endpoint, permissions, freshness and arguments. OLKOT returns a plan. The provider call requires separate approval by your application.

Identify the applicable user-agent group and path directives. A rules file does not grant access to private or restricted resources.

## Reuse or switch

Refresh before a new crawl and respect applicable restrictions.

The sample used [Fetchgate](https://olkot.com/resources/fetchgate) on 2026-12-24. The plan suggested [Eat Sleep Code Toolbox](https://olkot.com/resources/eat-sleep-code-toolbox) as a backup. Both tools rely on the same source. A source outage can affect both. Check the backup's own inputs before use. Historical success does not guarantee security or availability.

[Compare providers](../alternatives/fetchgate.md) · [All tasks](../README.md)
