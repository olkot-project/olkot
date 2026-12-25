# Find a Go module version

A repository can contain multiple Go modules with their own releases.

## Prepare the request

Supply the full module path, retaining any major-version suffix. Use public data only.

Send this example to `search_resources` at `https://olkot.com/mcp` or POST the same JSON to `https://olkot.com/api/v1/search`. Mark test HTTP requests with `User-Agent: OLKOT test`.

```json
{
  "q": "Check the current version of Go module golang.org/x/sync.",
  "mode": "call"
}
```

## Decide whether to proceed

Expect `get_go_version`. Stop if `id` is null or the action differs. Review the proposed endpoint, permissions, freshness and arguments. OLKOT returns a plan. The provider call requires separate approval by your application.

Check the module path and version. Preserve pseudo-versions and avoid turning a module lookup into a repository release lookup.

## Reuse or switch

Refresh after a module path or major version change.

The sample used [Fetchgate](https://olkot.com/resources/fetchgate) on 2026-12-24. The plan suggested [Eat Sleep Code Toolbox](https://olkot.com/resources/eat-sleep-code-toolbox) as a backup. Both tools rely on the same source. A source outage can affect both. Check the backup's own inputs before use. Historical success does not guarantee security or availability.

[Compare providers](../alternatives/fetchgate.md) · [All tasks](../README.md)
