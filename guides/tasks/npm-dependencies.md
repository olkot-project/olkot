# Read dependencies for an npm package version

Determine which packages a specific release declares without installing it.

## Prepare the request

Supply the unscoped package and version separated by @. Use public data only.

Send this example to `search_resources` at `https://olkot.com/mcp` or POST the same JSON to `https://olkot.com/api/v1/search`. Mark test HTTP requests with `User-Agent: OLKOT test`.

```json
{
  "q": "I need the dependencies of npm module undici@5.28.4.",
  "mode": "call"
}
```

## Decide whether to proceed

Expect `get_npm_dependencies`. Stop if `id` is null or the action differs. Review the proposed endpoint, permissions, freshness and arguments. OLKOT returns a plan. The provider call requires separate approval by your application.

Match the version before reading dependencies. Keep peer, optional and development dependencies separate. Declared ranges are not resolved versions.

## Reuse or switch

Refresh when the pinned release changes.

The sample used [ReadM3](https://olkot.com/resources/readm3) on 2026-12-24. The plan suggested [Fetchgate](https://olkot.com/resources/fetchgate) as a backup. Both tools rely on the same source. A source outage can affect both. Check the backup's own inputs before use. Historical success does not guarantee security or availability.

[Compare providers](../alternatives/readm3.md) · [All tasks](../README.md)
