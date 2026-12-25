# Look up a dated currency exchange rate

A historical comparison needs the quote for the requested day and direction.

## Prepare the request

Specify the base currency, quote currency and ISO date. Use public data only.

Send this example to `search_resources` at `https://olkot.com/mcp` or POST the same JSON to `https://olkot.com/api/v1/search`. Mark test HTTP requests with `User-Agent: OLKOT test`.

```json
{
  "q": "I need the historical USD to CAD exchange rate on 2025-05-07.",
  "mode": "call"
}
```

## Decide whether to proceed

Expect `get_dated_exchange_rate`. Stop if `id` is null or the action differs. Review the proposed endpoint, permissions, freshness and arguments. OLKOT returns a plan. The provider call requires separate approval by your application.

Match the exact date and currency pair. A prior working day or inverse rate needs an explicit decision from the caller.

## Reuse or switch

Use a new lookup when the date or pair changes.

The sample used [Datakoot Market Intel](https://olkot.com/resources/datakoot-fx) on 2026-12-24. The plan suggested [Faceabot Exchange Rates](https://olkot.com/resources/faceabot-fx) as a backup. Both tools rely on the same source. A source outage can affect both. Check the backup's own inputs before use. Historical success does not guarantee security or availability.

[Compare providers](../alternatives/datakoot-fx.md) · [All tasks](../README.md)
