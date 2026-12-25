# Format JSON for a configuration review

Indent an object so reviewers can inspect nested settings.

## Prepare the request

Use a public synthetic JSON object and omit all keys that hold credentials. Use public data only.

Send this example to `search_resources` at `https://olkot.com/mcp` or POST the same JSON to `https://olkot.com/api/v1/search`. Mark test HTTP requests with `User-Agent: OLKOT test`.

```json
{
  "q": "Please pretty print this JSON for a config review `{\"queue\":{\"limit\":18,\"retry\":true}}`.",
  "mode": "call"
}
```

## Decide whether to proceed

Expect `format_json`. Stop if `id` is null or the action differs. Review the proposed endpoint, permissions, freshness and arguments. OLKOT returns a plan. The provider call requires separate approval by your application.

Parse both versions and compare values and types. A boolean must not become a string. Whitespace is the intended change.

## Reuse or switch

Format the revised input after each edit.

The sample used [Aiones Developer Toolbox](https://olkot.com/resources/aiones-dev) on 2026-12-24. The plan suggested [Programmes.net](https://olkot.com/resources/programmes-net) as a backup. The sampled tools use different data sources. Other dependencies may overlap. Check the backup's own inputs before use. Historical success does not guarantee security or availability.

[Compare providers](../alternatives/aiones-dev.md) · [All tasks](../README.md)
