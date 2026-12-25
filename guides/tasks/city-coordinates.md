# Find coordinates for a city and country

Country context helps distinguish places sharing a name.

## Prepare the request

Provide both the city and the country. Ask for geographic coordinates. Use public data only.

Send this example to `search_resources` at `https://olkot.com/mcp` or POST the same JSON to `https://olkot.com/api/v1/search`. Mark test HTTP requests with `User-Agent: OLKOT test`.

```json
{
  "q": "Show the geographic coordinates of Bergen, Norway to put on a map.",
  "mode": "call"
}
```

## Decide whether to proceed

Expect `extract_page`. Stop if `id` is null or the action differs. Review the proposed endpoint, permissions, freshness and arguments. OLKOT returns a plan. The provider call requires separate approval by your application.

Match the returned locality and country. Keep latitude and longitude labeled when a mapping library expects the reverse order.

## Reuse or switch

Recheck if a district or specific address is required.

The sample used [EndText](https://olkot.com/resources/endtext) on 2026-12-24. The plan suggested [ReadM3](https://olkot.com/resources/readm3) as a backup. Both tools rely on the same source. A source outage can affect both. Check the backup's own inputs before use. Historical success does not guarantee security or availability.

[Compare providers](../alternatives/endtext.md) · [All tasks](../README.md)
