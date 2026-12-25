# Build a Markdown table from CSV

Turn a small benchmark export into a table for release notes.

## Prepare the request

Supply a header and one line per record inside backticks. Use public data only.

Send this example to `search_resources` at `https://olkot.com/mcp` or POST the same JSON to `https://olkot.com/api/v1/search`. Mark test HTTP requests with `User-Agent: OLKOT test`.

```json
{
  "q": "Render this CSV as a Markdown table `build,seconds\nv5,17\nv6,14` for release notes.",
  "mode": "call"
}
```

## Decide whether to proceed

Expect `csv_to_markdown`. Stop if `id` is null or the action differs. Review the proposed endpoint, permissions, freshness and arguments. OLKOT returns a plan. The provider call requires separate approval by your application.

Check the Markdown separator row and column count. Confirm that quoted commas and vertical bars did not split a field.

## Reuse or switch

Rebuild when the source rows change.

The sample used [Agent Port](https://olkot.com/resources/agent-port) on 2026-12-24. The plan suggested [RedBison](https://olkot.com/resources/redbison) as a backup. The sampled tools use different data sources. Other dependencies may overlap. Check the backup's own inputs before use. Historical success does not guarantee security or availability.

[Compare providers](../alternatives/agent-port.md) · [All tasks](../README.md)
