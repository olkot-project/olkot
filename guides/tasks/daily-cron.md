# Prepare a daily cron expression

Generate a schedule as text without creating a scheduled job.

## Prepare the request

Provide the intended hour and minute in UTC and say daily. Use public data only.

Send this example to `search_resources` at `https://olkot.com/mcp` or POST the same JSON to `https://olkot.com/api/v1/search`. Mark test HTTP requests with `User-Agent: OLKOT test`.

```json
{
  "q": "Write a daily cron expression for 04:23 UTC.",
  "mode": "call"
}
```

## Decide whether to proceed

Expect `generate_cron_expression`. Stop if `id` is null or the action differs. Review the proposed endpoint, permissions, freshness and arguments. OLKOT returns a plan. The provider call requires separate approval by your application.

For 04:23 UTC check for 23 in the minute field and 4 in the hour field. Confirm the scheduler uses UTC before adopting it.

## Reuse or switch

Recheck if the desired wall-clock time changes.

The sample used [Adminia](https://olkot.com/resources/adminia) on 2026-12-24. The plan suggested [RedBison](https://olkot.com/resources/redbison) as a backup. The sampled tools use different data sources. Other dependencies may overlap. Check the backup's own inputs before use. Historical success does not guarantee security or availability.

[Compare providers](../alternatives/adminia.md) · [All tasks](../README.md)
