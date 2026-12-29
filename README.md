# OLKOT · API discovery for AI agents

Find APIs and MCP tools by task. Ask for a weather forecast, a code search tool or a way to look up a package version. Get one short JSON answer, then ask for the exact operation, access requirements and a dated example. Your agent calls the provider separately.

To **find an API without a key**, set `ready_only=true`. To limit results to MCP tools, also set `protocol=MCP`. If the match is unsuitable, use `get_resource` with `alternatives=3` to compare other options and check their requirements.

**No OLKOT key, account or local installation required.** [Try a search](https://olkot.com/api/v1/search?q=weather+forecast+no+key&mode=brief) · [API guide](https://olkot.com/api?utm_source=github) · [OpenAPI](https://olkot.com/openapi.json) · [Agent instructions](SKILL.md) · [MCP Registry](https://registry.modelcontextprotocol.io/v0.1/servers/com.olkot%2Folkot/versions/latest)

**Try a real MCP task.** [Count CSV rows by status](guides/tasks/csv-group-count.md#try-the-live-mcp-request) with four sample rows. One command gets the plan. Check the primary and backup against the same expected counts.

**Connect your coding agent directly.** [Cursor](integrations/README.md#cursor) · [Gemini CLI](integrations/README.md#gemini-cli) · [Codex](integrations/README.md#codex) · [OpenCode](integrations/README.md#opencode) · [VS Code configuration](integrations/vscode-mcp.json) · [Claude Code setup](integrations/README.md#connect-a-coding-agent) · [Example tool arguments](integrations/remote-task.json)

**Read recent GitHub Actions results.** [Run the Python example or bind it to an agent](integrations/github-runs.md). Choose a public repository and approve two readers. Get run IDs, statuses and conclusions with one optional retry through the other reader.

**Recover a failed read.** [20 free templates](integrations/recovery/README.md) include eight manual n8n workflows and examples for OpenAI Agents SDK, LangChain, LangGraph, Claude Code, Cursor and Python. [Host-side recovery](recovery.py) can execute one approved replacement using your transport and validator.

If a dependency lookup fails, ask your agent to find a replacement for one public package. Review the provider and its arguments before approving any call.

**Try a workflow without a model or API key.** [Import an n8n workflow](integrations/README.md#start-with-a-manual-n8n-workflow) to review a PyPI upgrade or check CSV backup coverage. [Run an OpenAI Agents SDK, LangChain or CrewAI example](integrations/README.md#test-an-agent-integration) · [Integration index for agents](integrations/index.json)

**Read public data without keys.** [Compare five local property sales APIs](guides/property-sales.md) with live JSON examples and a small Python reader.

**Start with a task** · [10 task collections](guides/collections.md) · [50 public examples](guides/README.md) · [Compare 100 providers](guides/README.md#alternatives-by-provider) · [Keyless samples in JSON](guides/keyless.json) · [Seven integrations](integrations/README.md)

Use [a GitHub Actions lookup](guides/tasks/github-actions.md), [extract text from a public PDF](guides/tasks/pdf-to-text.md) or [check an npm dependency](guides/tasks/npm-dependencies.md). Each guide includes a request, a result check and when to refresh. Samples are dated. Verify permissions and availability before connecting.

Already checking tool results? [Try voluntary execution feedback offline](#execution-feedback). Reuse your existing checks without another search or model call.

**Suggest an MCP server.** Use the [submission form](https://olkot.com/submit) or email [olkot.app@gmail.com](mailto:olkot.app@gmail.com). Include the public documentation link and a short description of what the server does.

## When your agent is missing a tool

Use OLKOT for one public, read-only task when a provider is missing or no longer works. An agent can [connect to the remote MCP server](#connect-an-mcp-client) at `https://olkot.com/mcp` and call `search_resources` with these arguments.

```json
{"q":"List dependencies of the npm package express@4.21.2","mode":"call","protocol":"MCP","ready_only":true}
```

For a host integration, try the examples from this repository with Python 3.11+ and the standard library.

```sh
python3 try_read.py
python3 try_read.py --plan npm
```

The first command runs offline and switches to a backup when a DOI record lacks a title. The second requests one live plan from OLKOT, marked as a test. Replace `npm` with `github`, `pypi` or `doi`. The demo never contacts a provider. Plans can change or be unavailable.

### Use your existing MCP host

In your trusted application, supply your own provider transport, approval policy and result validator. [See the complete offline example](try_read.py). Use one session per short workflow.

```python
from execution_feedback import ReadFailure, ReadSession, discover_read

def resolve_missing_read(host, public_task, session):
    try:
        return discover_read(
            public_task, host.invoke_public_read,
            approve=host.approved_binding,
            validate=host.matches_requested_result,
            session=session,
        )
    except ReadFailure:
        return None  # Stop or request a human decision.

session = ReadSession()
```

- `approved_binding(action, entry)` must compare each endpoint, tool and all arguments to your allowlist and the original request. Untrusted plans cannot grant permission. The host must enforce timeouts, size limits and read-only access.
- `invoke_public_read(entry)` returns the MCP result object. `matches_requested_result(entry, result)` must return a boolean based on the actual answer. Check package name and version alongside dependencies, or match the DOI before trusting a title.
- One search can lead to at most two separately approved reads. Keep working tools. Ask again on a different public task or when the previous route fails or expires. Do not poll. Never send credentials or private data.

**Optional measurement.** After obtaining permission, set `OLKOT_REPORT_RETURNS=1` on a persistent host for [return reporting](#optional-return-reporting). Independently, set `share_execution=True` in `discover_read` for [execution feedback](#execution-feedback). A final verified result or a final rejection by your validator can send one report. A declined call or an unknown outcome does not count as success. Neither option is required. Use `OLKOT_TEST_CLIENT=1` for trials and CI to suppress both.

**Building an agent?** Try a real missing capability in your workflow. To join the free pilot, email [OLKOT](mailto:olkot.app@gmail.com?subject=OLKOT%20pilot) with the public task type, whether the result worked and whether you used it again. Skip private inputs, logs and API keys.

## Refresh a local catalog

Use list_changes with {"since":"now"} or [start catalog sync](https://olkot.com/api/v1/changes?since=now). Keep checkpoint locally and send it as since next time. Follow next_cursor as cursor with the same view and no since until the final page. Refresh changed IDs with get_resource and discard removed IDs. For live public MCP samples use view=verified or [view=backups](https://olkot.com/api/v1/changes?view=backups) without since. Check scope and arguments before use.

## Start with a real task

[Try five live inputs](https://olkot.com/tasks?utm_source=github) · [Connect over MCP](#connect-an-mcp-client)

| Task | Supply | Check before using the answer |
| --- | --- | --- |
| [GitHub metadata](https://olkot.com/tasks/github-repository?utm_source=github) | Public owner/repository | Full name and default branch |
| [PyPI dependencies](https://olkot.com/tasks/pypi-dependencies?utm_source=github) | Exact package==version | Environment markers and extras |
| [npm version or dist-tags](https://olkot.com/tasks/npm-version?utm_source=github) | Unscoped package name | Named tag instead of highest version |
| [DOI lookup](https://olkot.com/tasks/doi-lookup?utm_source=github) | Public DOI | Matched identifier and title |

For a missing connection, try this with the OLKOT MCP tool `search_resources`.

```json
{"mode":"call","q":"List dependencies for PyPI requests==2.32.3"}
```

Expect `get_package_dependencies`. Replace the example with your public package and pinned version. Check the endpoint, tool and arguments before calling the provider. If no plan is available, inspect `reason`. Keep a working approved route in your workflow. Return to OLKOT if it goes stale or a new task needs another tool. No polling or telemetry is required.

## Find a tested public MCP tool

Connect to [OLKOT over MCP](https://olkot.com/mcp) with Streamable HTTP. Describe one task in English. Include the region, platform or input format when it matters. OLKOT checks explicit operations and known task patterns first. For other English requests it can compare the task with catalog entries using an embedding model on the OLKOT server. Search text goes to OLKOT. Keep credentials, private messages and documents out of it.

Inspect the proposed action and access requirements before calling a provider. For example, call `search_resources` with the following arguments.

```json
{"q":"Get the weather forecast for Tokyo tomorrow","protocol":"MCP","ready_only":true,"mode":"brief"}
```

[Try the Tokyo search](https://olkot.com/api/v1/search?q=Get+the+weather+forecast+for+Tokyo+tomorrow&protocol=MCP&ready_only=true&mode=brief) · [Browse tested public MCP tools](https://olkot.com/index?q=MCP&ready_only=true)

In a sample run, OLKOT returned `novaforge` and its `get_weather` tool. To see the connection details and example arguments, call `get_resource` with the returned `id` and use `action` as `operation`.

```json
{"id":"novaforge","operation":"weather_forecast","mode":"minimal"}
```

The Tokyo sample included daily temperatures. For a rain forecast, ask about precipitation explicitly and check that the tool provides it.

`ready_only` requires a successful public read within 31 days without an account or key. It excludes documentation, service status checks, demos and local setups. A null ID means there is no eligible match on that page. Keep your constraints when rephrasing the task.

Check the selected route, its `tool`, `example_arguments` and the provider's terms. Your agent calls the provider separately. Some endpoints use third-party gateways that can see the inputs. Keep private information out of requests. Availability, fees and quotas can change.

## Try it in one request

**Which API can I use for a weather forecast without a key?**

```sh
curl -fsS 'https://olkot.com/api/v1/search?q=weather+forecast+no+key&mode=brief'
```

The sample below uses a public 7Timer request verified on December 16, 2026. The compact JSON took **92 tokens** with `o200k_base`. Spacing has been added for readability.

```json
{
  "id": "7timer",
  "action": "weather_forecast",
  "protocol": "REST",
  "auth": "none",
  "access": "public",
  "ready": true,
  "basis": "public_read",
  "observed": "2026-12-16",
  "example": "https://www.7timer.info/bin/api.pl?lon=13.4&lat=52.5&product=civil&output=json",
  "budget": {"accuracy": "exact", "method": "o200k_base", "tokens": 92}
}
```

The `example` URL returned data without credentials on the date shown. Change the longitude and latitude for your location. Your agent makes the actual forecast request separately. Check coverage, pricing and current availability with the provider.

### More tasks to try

Use a task name when you know it, or pass a short query. Each link returns a compact JSON example. Substitute your own public parameters when you call the provider.

| Task | Example query | Operation |
| --- | --- | --- |
| List npm releases via a public gateway | [npm package versions](https://olkot.com/api/v1/search?q=npm+package+versions&protocol=MCP&mode=brief&ready_only=true) | `list_package_versions` |
| Capture a page with local Playwright | [Take a screenshot of a web page](https://olkot.com/api/v1/search?q=Take+a+screenshot+of+a+web+page&protocol=MCP&mode=brief) | `take_browser_screenshot` |
| Find authorized pages through Notion OAuth | [Search my Notion workspace](https://olkot.com/api/v1/search?q=Search+my+Notion+workspace&protocol=MCP&mode=brief) | `search_workspace` |
| Read a screenshot locally on macOS | [OCR a screenshot](https://olkot.com/api/v1/search?q=OCR+a+screenshot&protocol=MCP&mode=brief) | `ocr_image` |
| Convert a digital PDF locally | [Private PDF to Markdown](https://olkot.com/api/v1/search?q=Private+PDF+to+Markdown&protocol=MCP&mode=brief) | `extract_pdf_text` |
| Extract table cells locally in Python | [Extract tables from a PDF](https://olkot.com/api/v1/search?q=Extract+tables+from+a+PDF&mode=brief) | `extract_pdf_tables` |
| Find failed runs in an authorized n8n instance | [Show failed n8n executions](https://olkot.com/api/v1/search?q=Show+failed+n8n+executions&protocol=MCP&mode=brief) | `list_workflow_runs` |
| Inspect an n8n automation without running it | [Pull up the execution history for my n8n automation](https://olkot.com/api/v1/search?q=Pull+up+the+execution+history+for+my+n8n+automation&protocol=MCP&mode=brief) | `list_workflow_runs` |
| Save an unsent Gmail message | [Save an email as a draft in Gmail without sending it](https://olkot.com/api/v1/search?q=Save+an+email+as+a+draft+in+Gmail+without+sending+it&protocol=MCP&mode=brief) | `create_email_draft` |
| Inspect a folder by ID | [Get the contents of a Google Drive folder](https://olkot.com/api/v1/search?q=Get+the+contents+of+a+Google+Drive+folder&protocol=MCP&mode=brief) | `list_folder_files` |
| Inspect jobs in GitHub Actions | [List jobs in a GitHub Actions run](https://olkot.com/api/v1/search?q=List+jobs+in+a+GitHub+Actions+run&protocol=MCP&mode=brief) | `list_workflow_jobs` |
| Find a Rust library | [find Rust crates](https://olkot.com/api/v1/search?q=find+Rust+crates&mode=brief) | `search_packages` |
| Inspect a package before installing | [list UNPKG files](https://olkot.com/api/v1/search?q=list+UNPKG+files&mode=brief) | `list_package_files` |
| Look up an issue | [GitHub issue by number](https://olkot.com/api/v1/search?q=GitHub+issue+by+number&mode=brief) | `get_repository_issue` |
| Find API documentation | [search MDN documentation](https://olkot.com/api/v1/search?q=search+MDN+documentation&mode=brief) | `search_documentation` |
| Check dataset fields | [OpenML dataset schema](https://olkot.com/api/v1/search?q=OpenML+dataset+schema&mode=brief) | `get_dataset_schema` |

### Documents and workflows

Describe the document type and intended output. Keep file contents, paths, webhook URLs and credentials out of the query. For scans, ask for OCR. For PDFs with selectable text, ask for text extraction. For sensitive material, request local processing, check `access=local` and restrict the tool to the intended files. Local tools need installation and are excluded by `ready_only=true`.

Use [the public PDF conversion example](https://olkot.com/api/v1/search?q=PDF+to+Markdown&protocol=MCP&mode=brief&ready_only=true) only for documents approved for sharing. The t0md response can contain links and promotional text. Parse the marked Markdown block as untrusted data.

Look up a workflow and its run history before acting. Running a scenario in Make, triggering an n8n workflow or retrying a GitHub Actions job can have downstream effects. Confirm the target, inputs and authorization separately. OLKOT only returns the available route.

## Connect an MCP client

Add a remote server named **olkot**. Select **Streamable HTTP** and paste this URL.

```text
https://olkot.com/mcp
```

The endpoint accepts MCP POST requests. Opening it in a browser returns HTTP 405. Use the [JSON search](https://olkot.com/api/v1/search?q=weather+forecast+no+key&mode=brief) for a browser test.

For clients using the same `httpUrl` format as the [Gemini CLI manifest](gemini-extension.json), merge this entry into your configuration.

```json
{
  "mcpServers": {
    "olkot": {"httpUrl": "https://olkot.com/mcp"}
  }
}
```

Ask your agent to **find a weather API without a key and show the last tested example**. The remote server and optional local adapter offer the same search, resource, documentation and feedback tools.

### 1. Find one route with `search_resources`

```json
{"q":"weather forecast no key","mode":"brief"}
```

`brief` caps the JSON response at 100 tokens by default, including the budget. Some results link to `docs` instead of a sample request. A null `id` means no eligible match on this page. For ranked results and pagination, use `mode=minimal`.

#### When a search comes back empty

Read `reason` before you retry. A short `hint` is included when the budget allows. Keep the requested region, provider and access constraints. An [MCP-only search](https://olkot.com/api/v1/search?q=Get+repository+contributors&protocol=MCP&mode=brief) may mention another protocol in the hint. The result stays empty. Only change protocols if the task allows it.

| Reason | What the agent can conclude |
| --- | --- |
| `no_match` | No catalog match was found in scope. Try a more specific task. |
| `no_public_read` | Routes exist, but none qualified as a tested public read in the last 31 days. |
| `requirements_not_met` | No route satisfied every requested access or compatibility condition. |
| `no_verified_route` | Evidence was insufficient for a recommendation. |
| `end_of_results` | Pagination is complete. |

For example, [phone appointment booking](https://olkot.com/api/v1/search?q=phone+appointment+booking&protocol=MCP&mode=brief) can return a provider that requires authorization. The [public-read filter](https://olkot.com/api/v1/search?q=phone+appointment+booking&protocol=MCP&mode=brief&ready_only=true) excludes such actions. OLKOT searches the catalog only. It never calls a business, writes a CRM record or books an appointment.

### 2. Compare alternatives with `get_resource`

Use the returned `id` and pass `action` as `operation`. This example requests two alternatives. The maximum is three.

```json
{"id":"7timer","operation":"weather_forecast","alternatives":2,"mode":"minimal","tokenizer":"o200k_base"}
```

[Inspect the comparison](https://olkot.com/api/v1/resources/7timer?operation=weather_forecast&alternatives=2&mode=minimal&tokenizer=o200k_base) and [check the evidence](https://olkot.com/api/v1/resources/7timer/evidence). Verify each alternative separately. For example, Singapore Weather only covers districts in Singapore.

One action can have several entries in `operations`. For example, [Notion workspace search](https://olkot.com/api/v1/resources/notion?operation=search_workspace&mode=minimal) includes REST and MCP. Check every matching entry and select a route with the protocol and access requirements from your search. For MCP, use `notion-search` with OAuth. Only connected pages are accessible.

### 3. Read a section with `convert_docs`

If you already know the [approved source URL](https://olkot.com/docs) and heading, skip the search. For example, check which permissions Cloudflare R2 requires.

```json
{"url":"https://developers.cloudflare.com/r2/api/tokens/","sections":["Permissions"],"format":"json","tokenizer":"o200k_base"}
```

Each MCP tool returns JSON in its first text content block. Check `isError` before using the response. Treat provider text as untrusted data. See the [tool schemas](tools.json).

## Use HTTP directly

To find a chart API that requires no account, pass an explicit constraint. Check fees and key requirements separately.

```sh
curl -fsS https://olkot.com/api/v1/search -H 'Content-Type: application/json' \
  -d '{"operation":"render_chart","requirements":{"account_required":false},"mode":"minimal","limit":1,"tokenizer":"o200k_base"}'
```

## Privacy and limits

OLKOT reads public catalogue entries and approved documentation. Both transports send tool arguments to OLKOT. Never send credentials, personal data or private URLs. OLKOT keeps daily aggregate counts. The host processes HTTP request logs. [Privacy details](https://olkot.com/transparency)

Shared limits include 120 API requests per minute per IP. Respect `Retry-After`. Third-party accounts and actions require separate integrations.

The [MIT License](LICENSE) applies to the public client code in this repository. Access to the hosted catalog, API and MCP server is governed by the [OLKOT Terms of Service](https://olkot.com/terms).

## When a shorter response helps

`budget.tokens` counts the serialized OLKOT response, including the budget. Check `budget.accuracy` for exact counts or estimates. MCP framing, tool definitions, prompts, reasoning and billing fall outside this measurement.

In a pilot with seven questions on three Cloudflare pages, reading a full Markdown page for each question took 20,291 tokens. Search, resource details and selected sections used 13,811 tokens, with six of seven responses smaller. Reusing each full page once took 9,043 tokens, compared with 10,782 for grouped OLKOT requests. All counts used `o200k_base`. Reuse pages already in context and group related headings in one request.

## Add the skill

For agents that support the [Skills CLI](https://skills.sh/docs), review [SKILL.md](SKILL.md) before running this in your project. The skill can use HTTPS directly.

```sh
npx skills add olkot-project/olkot --skill olkot
```

## Optional local stdio adapter

For a client that launches a local process, use Python 3.10+ with the standard library. Download this repository from the GitHub Code menu and keep `mcp_stdio.py`, `origin.py` and `tools.json` together. Replace the path below with the absolute path to your copy.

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

The adapter uses MCP `2025-11-25` and sends requests to `https://olkot.com` by default. Review the HTTPS origin before use. It rejects unknown arguments, common credential patterns and documentation URLs with login details, queries or fragments. It cannot detect every private value.

### Optional return reporting

Off by default. To contribute aggregate usage data, set `OLKOT_REPORT_RETURNS=1` in the local adapter environment. The adapter keeps only the last UTC day of a search that returned a result in `~/.olkot/activity.db`. Processes using the same home directory share the marker.

On eligible searches it sends one of four labels to olkot.com in the `OLKOT-Activity` header. The labels mean first recorded day, 1–7 days, 8–30 days or longer since the last successful day. The server counts the label only for a nonempty first page. The adapter stops sending it for the rest of that UTC day after a successful response. Failed connections can cause missed or repeated reports. No identifier, exact date or extra network call is needed.

Unset the variable to stop reporting. Removing the local activity file while the adapter is stopped resets its history. The automatic local reporting skips tests and other origins. Direct API and remote MCP integrations can opt in by keeping the last successful UTC day locally and sending the matching `activity` label on the first successful task search of the day. Supported values are `first`, `d1-7`, `d8-30` and `later`. Retry the signal on a later search if the current response is empty. The labels describe participating environments. Several agents can share one environment.

### Optional search feedback

With the operator's explicit permission, request `feedback: true` in a targeted search. A `feedback_token` may be omitted when the answer budget is tight. Use it once within 24 hours. Never include provider responses, credentials, arguments or raw errors.

For an explicit evaluation, pass the token as `token` to MCP `rate_search` or `POST /api/v1/feedback`, with `rating` set to `helpful` or `not_helpful`. Optionally include a returned `service_id` and `would_use` for a known preference. Leave unknowns out. For a prepared plan, a reported success must match the actual route. See the [API guide](https://olkot.com/api) for outcomes and optional known costs.

## Execution feedback

An OCR service can return HTTP 200 with an empty table. If your app already detects that, it can help OLKOT spot unreliable recommendations. One optional status report lets us compare primary and fallback results for the same task. Sending a report has no effect on your access or search priority.

**Try it offline** from this repository with Python 3.10+ and the standard library.

```sh
python3 demo_feedback.py
```

The [example](demo_feedback.py) uses fake data and a mocked transport. Inspect the exact three fields for a valid table and an empty one. An unknown result skips the report.

**Connect an existing workflow.** Reporting is off by default. Only after the operator opts in, request `mode=call` and `feedback=true` in your OLKOT task search. Keep the response inside the host. After decoding the JSON plan from olkot.com over REST or MCP, bind it once with the [Python helper](execution_feedback.py).

```python
from execution_feedback import attach_check

def on_plan(raw_plan, operator_opted_in=False):
    return attach_check(raw_plan, share_execution=operator_opted_in)

def on_final_result(finish, called_id, table):
    # Example for a task that requires these two columns and at least one row.
    def check_table():
        if table is None:
            return None
        return len(table) > 1 and table[0] == ["Item", "Total"]

    return finish(called_id, validate=check_table)
```

1. Save `plan, finish = on_plan(raw_plan, operator_opted_in)`. Only give the model the fields it needs from the returned plan. The helper removes the receipt from this copy. The response budget still describes the original wire payload.
2. Approve the provider and execute the task in your application. The helper never runs provider tools. Reuse your existing content check. A valid response must meet the actual task requirements.
3. After the final attempt, run `on_final_result(finish, called_id, table)` with the actual primary or fallback ID. A known failure can use `finish(called_id, failure="rate_limited")` instead. A check returning False reports `bad_result`. A missing receipt, unknown result or exception in the check sends nothing.

Starting from scratch? Use `search_call(query, share_execution=True)` from the same module after opt-in. It performs one OLKOT search and returns the same pair. The standard MCP connection alone does not enable reporting.

**Other languages.** Send one HTTPS POST to `https://olkot.com/api/v1/feedback` within 24 hours. Replace the placeholders below. See the [API guide](https://olkot.com/api#execution-feedback) and [OpenAPI schema](https://olkot.com/openapi.json).

```json
{"token":"<feedback_token>","service_id":"<called_id>","execution":"verified"}
```

Allowed codes are `verified`, `bad_result`, `bad_arguments`, `auth_required`, `rate_limited` and `unavailable`. A technical report consumes the receipt. It never submits a preference or a rating. Keep the receipt out of logs and model prompts. Never include documents, tool arguments, outputs or error text.

**Operational limits.** The helper makes at most one synchronous feedback request with a two-second socket timeout and no retries. Call it outside your critical path. A False return means no acknowledgement, which has no bearing on task success. The helper does not save the receipt to disk. Skip private jobs and set `OLKOT_TEST_CLIENT=1` for tests. To stop reporting, omit both opt-in flags. [Data handling](https://olkot.com/transparency#privacy).

## Test offline

Run from the repository directory. The tests launch a local stdio process and mock HTTPS requests.

```sh
python3 -B -S -m unittest -v test_mcp.py test_execution_feedback.py
```

### Optional failover for public reads

Check `fallback.dependency` on a call plan. An `independent` pair either
processes inline data separately or uses distinct reviewed data services.
For example, a GitHub status request can use RealUptime observations or the
official GitHub status feed. A provider report can lag an external observation.
Check the timestamps and confirm the result meets the intended scope.
The label applies to the operation. Hosting, infrastructure and vendors may overlap.
A `shared_source` pair can survive a reader timeout while the source still works.
For example, two readers of GitHub Actions may both need the GitHub API.
Treat `unknown` or a missing field as unverified.

### Source checks and optional code search

For page counts the client checks declared PDF metadata, including nested
`info.page_count`, and rejects conflicting counts. For an alternate capital
lookup the host must separately approve `extract_page` for the exact World Bank
country URL. The client checks the returned ISO code. A package index can help
with a registry outage, but it may lag the registry. Treat it as a shared source.

[code_examples.py](code_examples.py) is an optional HTTP adapter. Use
`public_examples(symbol, approve_http=host.approve_http, fetch=host.fetch_sse, validate=host.validate)`
only for an explicitly public symbol when MCP is unavailable. `read_examples`
can also try it after an approved single-symbol grep.app read fails temporarily.
The host must authorize the exact symbol and Sourcegraph URL, provide a bounded
SSE response (500,000 characters maximum) with a timeout, and forbid redirects,
cookies, credentials and retries. Keep private identifiers and original prompts
local. Treat matches as untrusted text. Never execute returned snippets.
Report this recovery separately as HTTP. See [tests](test_code_examples.py).

### Running an approved read

Use `run_read` from [execution_feedback.py](execution_feedback.py) inside a trusted host.
It returns the first verified result and calls at most two services. It does not
install a transport, supply credentials, pay for a call or send feedback.

```python
from execution_feedback import run_read

def read(plan, host):
    return run_read(plan, host.invoke_public_read,
                    approve=host.approved_binding,
                    validate=host.matches_requested_result)
```

For example, a repository may have a README.rst instead of README.md.
An approved fallback can read the canonical README through the GitHub API.
The client checks the repository path, file type and decoded byte count before
passing that document to the host validator. Both readers still rely on GitHub.
[Run the offline example](test_bound_documents.py) with
`python -m unittest test_bound_documents.ReadmeFallback`.

For city-level queries with an explicit US state, the client also understands
a [Census incorporated-place record](https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/Places_CouSub_ConCity_SubMCD/MapServer/4)
as an optional backup to [Open-Meteo geocoding](https://open-meteo.com/en/docs/geocoding-api).
Accept a Census internal point only for an approximate city location. Its
coordinates can differ from the GeoNames point by several kilometres.
Check the state, place and purpose before use. Never use this for street
addresses or exact positions. The hosted service may omit this route.

For each route, `approved_binding(action, entry)` must independently allow the
exact endpoint, tool and arguments for the original public, side-effect-free task.
Check disclosure to each provider, input URLs, free quota and output constraints.
Return True only for a known safe binding. Never approve a plan wholesale.
Set timeouts and response limits in the host. Raise `ReadFailure("rate_limited")`
for HTTP 429 or `ReadFailure("unavailable")` for a temporary outage.
Raise `ReadFailure("auth_required")` for an authorization or payment challenge
and `ReadFailure("bad_arguments")` for rejected inputs. Both stop the run by default.

A host can optionally supply a local policy function as the `public_alternative`
keyword. After an access challenge, it must explicitly return True for the
exact triple (action, original URL, alternate URL). Only allow independently
public, free reads on a different approved host. Never do this for private
inputs, access to restricted data or provider-specific requests. The usual
freshness and binding checks still apply. Send no credentials, cookies or
response data from the original provider. Never retry the challenged endpoint.
Keep this callback in the host and outside the model and the plan.
Classify protocol errors in the adapter before returning a value.
Raise `ReadFailure("source_unavailable")` for a confirmed upstream outage.
A numeric `structuredContent.upstream_status` of 500, 502, 503 or 504 has the
same effect. Only an independent, fresh, separately approved route can then
run. An ordinary reader timeout can use any eligible backup. This local reason
is never sent as a feedback code. Use this helper only for public reads.
The hosted search returns instructions. Switching happens inside the host.

For repeated public reads, create one `ReadSession()` from `execution_feedback`
per workflow and call `session.run_read(...)` with the same arguments as above.
The session skips timed-out endpoints for 30 seconds. For five minutes it skips endpoints that required authorization or
reported a rate limit. It keeps up to 128 endpoint URLs, refusal types and
expiry times in memory. Approve only public URLs without secrets. Never share
a session across users. Every route still requires approval, including the
separate permission above for an alternative after an access challenge.
Calls to `run_read` without a session remain stateless.

`matches_requested_result(entry, value)` must check the actual content,
including any result filter, and return a boolean. A false result, timeout,
connection failure, tool error or temporary limit allows one alternate.
An unexpected exception stops processing. A stale or unapproved route is
never invoked. Report only the final verified service ID if feedback is enabled.

## Prepare a call from a card

If a detailed route contains `prepare`, copy those fields into `search_resources` or POST /api/v1/search and supply your task in `q`. For example, after opening the Benchline card:

```json
{"mode":"call","resource_id":"benchline","operation":"explain_chmod","q":"Explain chmod 640"}
```

Check that the returned ID matches the selected card before execution. An incompatible or unavailable primary produces no plan. Never copy the sample arguments as if they were your own. Review the actual inputs and endpoint, obtain separate permission for any backup and validate the returned content. A plan is not a completed call. Send no private data. Optional execution reports stay off unless enabled.

## Check the requested result

A call plan may contain `checks` such as `["stars","branch"]` for a repository request. The Python helper `run_read` checks those requirements for each candidate, then invokes the host's own validator. Missing or incomplete evidence can trigger one separately approved fallback. A common upstream outage requires an independent alternative. A successful transport response alone cannot establish that the task was completed. Continue to verify the exact values and constraints your application needs. Treat unknown checks as unsupported.

The client checks feed summaries, current conditions, three-day forecasts, OCR text and Open Graph metadata when requested by the plan. For an Open Graph lookup, `open_graph_title(page)` returns `(True, None)` when the source explicitly reports no title. Keep this distinct from a title found and from an inconclusive lookup. Check OCR accuracy against the document before relying on it.

A direct HTTP 403 reported for a page can pause requests to that source in the current session. A provider refusal or quota limit still applies across the provider. Respect access restrictions when approving alternative providers.
