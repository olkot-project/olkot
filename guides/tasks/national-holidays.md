# List national holidays by country and year

Use nationwide dates when preparing a shared office calendar.

## Prepare the request

Supply one country and a four-digit year. Specify national holidays. Use public data only.

Send this example to `search_resources` at `https://olkot.com/mcp` or POST the same JSON to `https://olkot.com/api/v1/search`. Mark test HTTP requests with `User-Agent: OLKOT test`.

```json
{
  "q": "Find the national holidays in Italy in 2030 for a calendar.",
  "mode": "call"
}
```

## Decide whether to proceed

Expect `list_holidays`. Stop if `id` is null or the action differs. Review the proposed endpoint, permissions, freshness and arguments. OLKOT returns a plan. The provider call requires separate approval by your application.

Verify the year and country code on each entry. Exclude regional entries and keep local dates without converting midnight to UTC.

## Reuse or switch

Refresh when an official holiday schedule changes.

The sample used [Faceabot Public Holidays](https://olkot.com/resources/faceabot-public-holidays) on 2026-12-24. The plan suggested [Invokera Public Holidays](https://olkot.com/resources/invokera-holidays) as a backup. Both tools rely on the same source. A source outage can affect both. Check the backup's own inputs before use. Historical success does not guarantee security or availability.

[Compare providers](../alternatives/faceabot-public-holidays.md) · [All tasks](../README.md)
