# Convert public CSV rows into JSON

Convert a small table into records for a workflow step.

## Prepare the request

Provide the header and data on separate lines. Use synthetic rows with no customer information. Use public data only.

Send this example to `search_resources` at `https://olkot.com/mcp` or POST the same JSON to `https://olkot.com/api/v1/search`. Mark test HTTP requests with `User-Agent: OLKOT test`.

```json
{
  "q": "For a test import, convert CSV `route,fare\nA1,32\nA2,37` into JSON.",
  "mode": "call"
}
```

## Decide whether to proceed

Expect `parse_csv`. Stop if `id` is null or the action differs. Review the proposed endpoint, permissions, freshness and arguments. OLKOT returns a plan. The provider call requires separate approval by your application.

Match row order and header names. Check whether numbers remained strings. Preserve IDs with leading zeros.

## Reuse or switch

Revalidate if columns or quoting rules change.

The sample used [OneDev Tools](https://olkot.com/resources/onedev-tools) on 2026-12-24. The plan suggested [devpack developer tools](https://olkot.com/resources/mcp-devpack-developer-tools) as a backup. The sampled tools use different data sources. Other dependencies may overlap. Check the backup's own inputs before use. Historical success does not guarantee security or availability.

[Compare providers](../alternatives/onedev-tools.md) · [All tasks](../README.md)
