# Capture a public webpage at an exact viewport

A reproducible design review requires a specific width and height.

## Prepare the request

Use a public HTTPS URL and two pixel dimensions. Exclude authenticated pages and links with private query parameters. Use public data only.

Send this example to `search_resources` at `https://olkot.com/mcp` or POST the same JSON to `https://olkot.com/api/v1/search`. Mark test HTTP requests with `User-Agent: OLKOT test`.

```json
{
  "q": "Take a viewport screenshot of https://example.com/ at 1440x810 as a PNG for a review.",
  "mode": "call"
}
```

## Decide whether to proceed

Expect `get_viewport_screenshot`. Stop if `id` is null or the action differs. Review the proposed endpoint, permissions, freshness and arguments. OLKOT returns a plan. The provider call requires separate approval by your application.

Match the requested viewport and image format. Inspect the image for a consent wall or error page before accepting it.

## Reuse or switch

Refresh after a layout change. A hosted image link may expire.

The sample used [Snap Screenshots](https://olkot.com/resources/snap-screenshots) on 2026-12-24. The plan suggested [RenderForge](https://olkot.com/resources/renderforge) as a backup. Both tools rely on the same source. A source outage can affect both. Check the backup's own inputs before use. Historical success does not guarantee security or availability.

[Compare providers](../alternatives/snap-screenshots.md) · [All tasks](../README.md)
