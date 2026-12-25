# Read elevation at geographic coordinates

Use a coordinate pair to retrieve a terrain estimate.

## Prepare the request

Provide signed latitude and longitude in decimal degrees. Request metres explicitly. Use public data only.

Send this example to `search_resources` at `https://olkot.com/mcp` or POST the same JSON to `https://olkot.com/api/v1/search`. Mark test HTTP requests with `User-Agent: OLKOT test`.

```json
{
  "q": "Check the elevation in meters at latitude 27.9881 and longitude 86.9250.",
  "mode": "call"
}
```

## Decide whether to proceed

Expect `get_elevation`. Stop if `id` is null or the action differs. Review the proposed endpoint, permissions, freshness and arguments. OLKOT returns a plan. The provider call requires separate approval by your application.

Check the point and unit. Terrain height differs from the height of a nearby building or a specific summit.

## Reuse or switch

Refresh when the point or spatial resolution changes.

The sample used [Cyanheads Open-Meteo](https://olkot.com/resources/cyanheads-open-meteo) on 2026-12-24. The plan suggested [LinkVet](https://olkot.com/resources/linkvet) as a backup. The sampled tools use different data sources. Other dependencies may overlap. Check the backup's own inputs before use. Historical success does not guarantee security or availability.

[Compare providers](../alternatives/cyanheads-open-meteo.md) · [All tasks](../README.md)
