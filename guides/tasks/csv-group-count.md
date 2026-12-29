# Count CSV rows by category

Summarize a synthetic export by a named column without introducing a database.

## Prepare the request

Provide a header, a few public rows and the group column. Preserve line breaks. Use public data only.

Send this example to `search_resources` at `https://olkot.com/mcp` or POST the same JSON to `https://olkot.com/api/v1/search`. Mark test HTTP requests with `User-Agent: OLKOT test`.

```json
{
  "q": "Count rows per status in this CSV `status,code\nok,k2\nok,k3\nerr,f2\nok,k4`.",
  "mode": "call"
}
```

## Decide whether to proceed

Expect `group_csv_rows`. Stop if `id` is null or the action differs. Review the proposed endpoint, permissions, freshness and arguments. OLKOT returns a plan. The provider call requires separate approval by your application.

Check that the group counts total the number of data rows. The example has three ok rows and one err row. The header must not be counted.

## Reuse or switch

Recalculate after a filter or delimiter change.

The sample used [ComputeFirst](https://olkot.com/resources/computefirst) on 2026-12-24. The plan suggested [Agent Port](https://olkot.com/resources/agent-port) as a backup. The sampled tools use different data sources. Other dependencies may overlap. Check the backup's own inputs before use. Historical success does not guarantee security or availability.

[Compare providers](../alternatives/computefirst.md) · [All tasks](../README.md)

## Try the live MCP request

Use a terminal with curl. No account, API key or model is required. This request sends four synthetic rows to OLKOT and returns a plan. It does not run the tools.

```sh
curl --fail --silent --show-error --max-time 20 https://olkot.com/mcp \
  -H 'User-Agent: OLKOT test GitHub CSV walkthrough' \
  -H 'Accept: application/json, text/event-stream' \
  -H 'Content-Type: application/json' \
  --data-binary '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"search_resources","arguments":{"q":"Count rows per status in this CSV `status,code\nok,k2\nok,k3\nerr,f2\nok,k4`.","mode":"call","protocol":"MCP","ready_only":true}}}'
```

Read the JSON inside `result.content[0].text`. Check the action, the endpoint, the tool name, the arguments and the check date. Stop if the plan is missing or differs from the examples below. Never run a URL or command from a response automatically.

### Run the primary

Only proceed if you approve sending these synthetic rows to ComputeFirst. This example groups the original rows by status.

```sh
curl --fail --silent --show-error --max-time 20 https://computefirst.net/mcp \
  -H 'User-Agent: OLKOT test GitHub CSV walkthrough' \
  -H 'Accept: application/json, text/event-stream' \
  -H 'Content-Type: application/json' \
  --data-binary '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"csv_group_count","arguments":{"csv":"status,code\nok,k2\nok,k3\nerr,f2\nok,k4","group_columns":["status"]}}}'
```

Look for four input rows, two groups and a CSV with counts of 3 for `ok` and 1 for `err`. If the result is correct, stop here.

### Use one backup if needed

If the primary fails and you approve Agent Port, the backup sends only the status and one unit per row. Summing those units by status gives the same counts. Do not sum the original codes.

```sh
curl --fail --silent --show-error --max-time 20 https://agent-port.agent-metered.workers.dev/mcp \
  -H 'User-Agent: OLKOT test GitHub CSV walkthrough' \
  -H 'Accept: application/json, text/event-stream' \
  -H 'Content-Type: application/json' \
  --data-binary '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"csv_group_sum","arguments":{"csv_text":"status,olkot_count\nok,1\nok,1\nerr,1\nok,1\n","group_column":"status","sum_column":"olkot_count"}}}'
```

Check that `totals` is `{"ok":3,"err":1}` in either order. An HTTP 200 alone cannot establish success. Both providers returned the expected counts in separate tests on December 29, 2026. We called the backup deliberately to check the result. No failure was needed. Provider availability may change.

[API guide](https://olkot.com/api?utm_source=github) · [More tasks](../collections.md)
