# Locate invalid JSON before an import

Detect a syntax error before passing a small payload to another workflow step.

## Prepare the request

Wrap the test input in backticks. Keep the original punctuation. Use public data only.

Send this example to `search_resources` at `https://olkot.com/mcp` or POST the same JSON to `https://olkot.com/api/v1/search`. Mark test HTTP requests with `User-Agent: OLKOT test`.

```json
{
  "q": "Can you validate the JSON `{\"job\":\"sync\",\"timeout\":6,}` and point out a syntax problem?",
  "mode": "call"
}
```

## Decide whether to proceed

Expect `validate_json`. Stop if `id` is null or the action differs. Review the proposed endpoint, permissions, freshness and arguments. OLKOT returns a plan. The provider call requires separate approval by your application.

The supplied example has a trailing comma. Look for an explicit invalid result and a location or explanation. Distinguish invalid input from a provider failure.

## Reuse or switch

Run validation again after editing the payload.

The sample used [Faceabot JSON](https://olkot.com/resources/faceabot-json) on 2026-12-24. The plan suggested [Programmes.net](https://olkot.com/resources/programmes-net) as a backup. The sampled tools use different data sources. Other dependencies may overlap. Check the backup's own inputs before use. Historical success does not guarantee security or availability.

[Compare providers](../alternatives/faceabot-json.md) · [All tasks](../README.md)
