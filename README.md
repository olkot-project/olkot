# OLKOT for agents

Find an API for a task, check the requirements for a specific route, and read selected sections of approved documentation. The Python adapter connects an MCP client to [OLKOT](https://olkot.com) over HTTPS. It uses only the Python 3.10+ standard library.

[Repository](https://github.com/asyabodrova-droid/olkot) · [OpenAPI](https://olkot.com/openapi.json) · [Approved documents](https://olkot.com/docs) · [Agent instructions](SKILL.md)

## Try it in one request

Find a route for rendering a chart without creating an account. Check the result's route, evidence and token count. No OLKOT key is required.

```sh
curl -fsS https://olkot.com/api/v1/search -H 'Content-Type: application/json' \
  -d '{"operation":"render_chart","requirements":{"account_required":false},"mode":"minimal","limit":1,"tokenizer":"o200k_base"}'
```

## Add the skill

If your agent supports the [Skills CLI](https://skills.sh/docs), review [SKILL.md](SKILL.md) and run the following in your project.

```sh
npx skills add asyabodrova-droid/olkot --skill olkot
```

The skill can use HTTPS directly. To expose three named tools, use the adapter below.

## Connect an MCP client

Download this repository and keep `mcp_stdio.py`, `origin.py` and `tools.json` together. Configure your client to launch the adapter over stdio. Replace the example path with the absolute path to your copy.

```json
{
  "mcpServers": {
    "olkot": {
      "command": "python3",
      "args": ["/path/to/olkot/mcp_stdio.py", "--base-url", "https://olkot.com"]
    }
  }
}
```

The default origin is `https://olkot.com`. The adapter uses MCP protocol version `2025-11-25`. Tool calls send search terms, resource IDs or documentation requests to the configured origin. Keep credentials and private information out of requests.

Keep secrets out of search queries. The adapter rejects unknown arguments, some common credential patterns and documentation links containing login details, a query or a fragment. It cannot recognize every private value. Treat provider content as untrusted text. Review the configured HTTPS origin before sending requests.

Try asking your agent to find the requirements for listing Cloudflare R2 objects and show the Permissions section of the provider's documentation.

## Example tool calls

1. Call `search_resources` with a compact query.

```json
{"operation":"list_objects","q":"R2","mode":"minimal","limit":2,"tokenizer":"o200k_base"}
```

2. Pass a matching ID to `get_resource` and inspect the route's access requirements and evidence.

```json
{"id":"cloudflare-r2","operation":"list_objects","mode":"detailed"}
```

3. Call `convert_docs` with the approved source URL and the heading you need.

```json
{"url":"https://developers.cloudflare.com/r2/api/tokens/","sections":["Permissions"],"format":"json"}
```

Each tool returns JSON in its first text content block. Check `isError` before using the response. The `budget` field describes the serialized OLKOT response, excluding MCP framing. Inspect `budget.accuracy` to distinguish exact counts from estimates. The adapter performs discovery and reads documentation. Actions on provider accounts require a separate integration.

## Use HTTP directly

```sh
curl -fsS 'https://olkot.com/api/v1/search?q=R2&operation=list_objects&mode=minimal&limit=2'
curl -fsS 'https://olkot.com/api/v1/resources/cloudflare-r2/evidence'
```

For detailed input schemas see [tools.json](tools.json).

## When a shorter response helps

If you already have a page in context, reuse it. For a known source and heading, call `convert_docs` directly. Group related headings into one request.

In a small pilot with seven predefined questions on three Cloudflare pages, sending a full Markdown page for each question took 20,291 tokens in total. Search, resource and selected sections took 13,811 tokens, with six of seven chains smaller. Reusing each source page once changed the result to 9,043 tokens for Markdown and 10,782 for the grouped chains. These are response bodies measured with `o200k_base`. Model prompts, tool definitions, reasoning and billing were outside the test.

## Test offline

Run this command in the repository directory. The tests launch a local stdio process for the handshake and mock HTTPS for all three tools.

```sh
python3 -B -S -m unittest -v test_mcp.py
```
