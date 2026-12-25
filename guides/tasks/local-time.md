# Read local time in a named time zone

Use a time zone identifier to avoid ambiguous abbreviations.

## Prepare the request

Supply an IANA zone such as Indian/Mauritius. Use public data only.

Send this example to `search_resources` at `https://olkot.com/mcp` or POST the same JSON to `https://olkot.com/api/v1/search`. Mark test HTTP requests with `User-Agent: OLKOT test`.

```json
{
  "q": "Give me the current time in Indian/Mauritius for scheduling.",
  "mode": "call"
}
```

## Decide whether to proceed

Expect `get_local_time`. Stop if `id` is null or the action differs. Review the proposed endpoint, permissions, freshness and arguments. OLKOT returns a plan. The provider call requires separate approval by your application.

Check the zone, UTC offset and local date together. The local date can differ from the UTC date.

## Reuse or switch

Refresh immediately before a time-sensitive decision.

The sample used [LocalTime.now](https://olkot.com/resources/localtime-now) on 2026-12-24. The plan suggested [ClockCC](https://olkot.com/resources/clockcc) as a backup. The sampled tools use different data sources. Other dependencies may overlap. Check the backup's own inputs before use. Historical success does not guarantee security or availability.

[Compare providers](../alternatives/localtime-now.md) · [All tasks](../README.md)
