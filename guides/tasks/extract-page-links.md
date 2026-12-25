# Extract hyperlinks from a public page

A link inventory can be prepared without following every destination.

## Prepare the request

Use a public entry page. Limit the request to links on this page. Use public data only.

Send this example to `search_resources` at `https://olkot.com/mcp` or POST the same JSON to `https://olkot.com/api/v1/search`. Mark test HTTP requests with `User-Agent: OLKOT test`.

```json
{
  "q": "Collect links from https://www.rfc-editor.org/ for manual review.",
  "mode": "call"
}
```

## Decide whether to proceed

Expect `extract_html_links`. Stop if `id` is null or the action differs. Review the proposed endpoint, permissions, freshness and arguments. OLKOT returns a plan. The provider call requires separate approval by your application.

Resolve relative paths against the final page URL. Preserve distinct paths and exclude scripts or mail links from a web-only list.

## Reuse or switch

Refresh when the source navigation changes.

The sample used [TidyData Tools](https://olkot.com/resources/tidydata-tools) on 2026-12-24. The plan suggested [BotThru](https://olkot.com/resources/botthru) as a backup. Both tools rely on the same source. A source outage can affect both. Check the backup's own inputs before use. Historical success does not guarantee security or availability.

[Compare providers](../alternatives/tidydata-tools.md) · [All tasks](../README.md)
