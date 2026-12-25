# Find a country's capital and currency

Use a country record to supply labels for a data import.

## Prepare the request

Give the country name and request both fields. Use public data only.

Send this example to `search_resources` at `https://olkot.com/mcp` or POST the same JSON to `https://olkot.com/api/v1/search`. Mark test HTTP requests with `User-Agent: OLKOT test`.

```json
{
  "q": "What's the capital and currency of Poland?",
  "mode": "call"
}
```

## Decide whether to proceed

Expect `lookup_country`. Stop if `id` is null or the action differs. Review the proposed endpoint, permissions, freshness and arguments. OLKOT returns a plan. The provider call requires separate approval by your application.

Match the country code and preserve all reported capitals and currency codes. Do not infer a currency from a neighboring country.

## Reuse or switch

Refresh before updating a reference table.

The sample used [Country Generator](https://olkot.com/resources/country-generator) on 2026-12-24. The plan suggested [Pipeworx REST Countries](https://olkot.com/resources/pipeworx-countries) as a backup. Source independence has not been established. Check the backup's own inputs before use. Historical success does not guarantee security or availability.

[Compare providers](../alternatives/country-generator.md) · [All tasks](../README.md)
