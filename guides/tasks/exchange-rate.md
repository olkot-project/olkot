# Read a current exchange rate

Compare a public reference quote for a specific currency pair.

## Prepare the request

State the source currency first and the target currency second. Use public data only.

Send this example to `search_resources` at `https://olkot.com/mcp` or POST the same JSON to `https://olkot.com/api/v1/search`. Mark test HTTP requests with `User-Agent: OLKOT test`.

```json
{
  "q": "What's the current rate from AUD to JPY?",
  "mode": "call"
}
```

## Decide whether to proceed

Expect `get_exchange_rate`. Stop if `id` is null or the action differs. Review the proposed endpoint, permissions, freshness and arguments. OLKOT returns a plan. The provider call requires separate approval by your application.

Check the base, quote and observation date. Retain the provider timestamp. A reference quote does not include transaction fees.

## Reuse or switch

Refresh before a new comparison and reject stale data.

The sample used [Faceabot Exchange Rates](https://olkot.com/resources/faceabot-fx) on 2026-12-24. The plan suggested [Datakoot Market Intel](https://olkot.com/resources/datakoot-fx) as a backup. Both tools rely on the same source. A source outage can affect both. Check the backup's own inputs before use. Historical success does not guarantee security or availability.

[Compare providers](../alternatives/faceabot-fx.md) · [All tasks](../README.md)
