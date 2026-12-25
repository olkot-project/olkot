# Explain a five-field cron schedule

Translate a schedule into a time and recurrence before a human reviews it.

## Prepare the request

Wrap the five fields in backticks. Leave scheduler credentials out. Use public data only.

Send this example to `search_resources` at `https://olkot.com/mcp` or POST the same JSON to `https://olkot.com/api/v1/search`. Mark test HTTP requests with `User-Agent: OLKOT test`.

```json
{
  "q": "Read cron schedule `30 6 15 * *` and explain when it runs.",
  "mode": "call"
}
```

## Decide whether to proceed

Expect `explain_cron`. Stop if `id` is null or the action differs. Review the proposed endpoint, permissions, freshness and arguments. OLKOT returns a plan. The provider call requires separate approval by your application.

Check minute, hour, day of month, month and weekday. The example runs at 06:30 on the fifteenth. Time zone comes from the scheduler.

## Reuse or switch

Review again when the target scheduler or time zone changes.

The sample used [Cronspell](https://olkot.com/resources/cronspell) on 2026-12-24. The plan suggested [UnitWakes](https://olkot.com/resources/unitwakes) as a backup. The sampled tools use different data sources. Other dependencies may overlap. Check the backup's own inputs before use. Historical success does not guarantee security or availability.

[Compare providers](../alternatives/cronspell.md) · [All tasks](../README.md)
