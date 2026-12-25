# Check the latest version of a scoped npm package

Two organizations may publish packages with the same short name.

## Prepare the request

Keep the leading @, scope and slash together when replacing the example. Use public data only.

Send this example to `search_resources` at `https://olkot.com/mcp` or POST the same JSON to `https://olkot.com/api/v1/search`. Mark test HTTP requests with `User-Agent: OLKOT test`.

```json
{
  "q": "Find the current npm version of @vitejs/plugin-react for my UI project.",
  "mode": "call"
}
```

## Decide whether to proceed

Expect `get_scoped_npm_version`. Stop if `id` is null or the action differs. Review the proposed endpoint, permissions, freshness and arguments. OLKOT returns a plan. The provider call requires separate approval by your application.

Check the full scoped package name, including the scope, then read the requested release channel.

## Reuse or switch

Refresh when planning an update to that scoped dependency.

The sample used [CLIrank](https://olkot.com/resources/clirank) on 2026-12-24. The plan suggested [OpenCurrent Packages](https://olkot.com/resources/opencurrent-packages) as a backup. Both tools rely on the same source. A source outage can affect both. Check the backup's own inputs before use. Historical success does not guarantee security or availability.

[Compare providers](../alternatives/clirank.md) · [All tasks](../README.md)
