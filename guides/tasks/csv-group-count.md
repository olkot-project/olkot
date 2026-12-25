# Count CSV rows by category

Summarize a synthetic export by a named column without introducing a database.

## Prepare the request

Provide a header, a few public rows and the group column. Preserve line breaks. Use public data only.

Send this example to `search_resources` at `https://olkot.com/mcp` or POST the same JSON to `https://olkot.com/api/v1/search`. Mark test HTTP requests with `User-Agent: OLKOT test`.

```json
{
  "q": "Count rows per status in this CSV `status,code\nok,k2\nok,k3\nerr,f2\nok,k4`.",
  "mode": "call"
}
```

## Decide whether to proceed

Expect `group_csv_rows`. Stop if `id` is null or the action differs. Review the proposed endpoint, permissions, freshness and arguments. OLKOT returns a plan. The provider call requires separate approval by your application.

Check that the group counts total the number of data rows. The example has three ok rows and one err row. The header must not be counted.

## Reuse or switch

Recalculate after a filter or delimiter change.

The sample used [ComputeFirst](https://olkot.com/resources/computefirst) on 2026-12-24. The plan suggested [Agent Port](https://olkot.com/resources/agent-port) as a backup. The sampled tools use different data sources. Other dependencies may overlap. Check the backup's own inputs before use. Historical success does not guarantee security or availability.

[Compare providers](../alternatives/computefirst.md) · [All tasks](../README.md)
