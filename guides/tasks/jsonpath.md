# Extract a field from JSON with JSONPath

Select one nested field from a public sample without returning every record.

## Prepare the request

Supply the exact JSONPath and a small JSON document. Use public data only.

Send this example to `search_resources` at `https://olkot.com/mcp` or POST the same JSON to `https://olkot.com/api/v1/search`. Mark test HTTP requests with `User-Agent: OLKOT test`.

```json
{
  "q": "Resolve JSONPath $.jobs[1].id on `{\"jobs\":[{\"id\":\"A17\"},{\"id\":\"D98\"}]}`.",
  "mode": "call"
}
```

## Decide whether to proceed

Expect `json_query`. Stop if `id` is null or the action differs. Review the proposed endpoint, permissions, freshness and arguments. OLKOT returns a plan. The provider call requires separate approval by your application.

Check the array index and the returned value. Index 1 selects the second item, D98 in this example. An empty match differs from a null field.

## Reuse or switch

Recheck the selector if the schema changes.

The sample used [OneDev Tools](https://olkot.com/resources/onedev-tools) on 2026-12-24. The plan suggested [devpack developer tools](https://olkot.com/resources/mcp-devpack-developer-tools) as a backup. The sampled tools use different data sources. Other dependencies may overlap. Check the backup's own inputs before use. Historical success does not guarantee security or availability.

[Compare providers](../alternatives/onedev-tools.md) · [All tasks](../README.md)
