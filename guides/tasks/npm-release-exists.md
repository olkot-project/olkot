# Check whether an exact npm release exists

A reproducible build needs the requested release, even when a newer version is available.

## Prepare the request

Specify an unscoped npm name and an exact version without a range. Use public data only.

Send this example to `search_resources` at `https://olkot.com/mcp` or POST the same JSON to `https://olkot.com/api/v1/search`. Mark test HTTP requests with `User-Agent: OLKOT test`.

```json
{
  "q": "Does npm have version 1.18.0 of express-session?",
  "mode": "call"
}
```

## Decide whether to proceed

Expect `check_npm_version`. Stop if `id` is null or the action differs. Review the proposed endpoint, permissions, freshness and arguments. OLKOT returns a plan. The provider call requires separate approval by your application.

Match both name and version. A timeout or a registry error does not establish that a package is absent.

## Reuse or switch

Recheck after the registry recovers from an outage.

The sample used [OpenCurrent Packages](https://olkot.com/resources/opencurrent-packages) on 2026-12-24. The plan suggested [Eat Sleep Code Toolbox](https://olkot.com/resources/eat-sleep-code-toolbox) as a backup. Both tools rely on the same source. A source outage can affect both. Check the backup's own inputs before use. Historical success does not guarantee security or availability.

[Compare providers](../alternatives/opencurrent-packages.md) · [All tasks](../README.md)
