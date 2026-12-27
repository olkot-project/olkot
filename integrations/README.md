# Add one public lookup to a workflow

[20 free recovery templates](recovery/README.md) for missing or unavailable public tools. Start with a manual example.


Use an existing trusted tool first. Ask OLKOT once when a tool is missing or a route has failed. Cache a working choice for the next task. Never schedule periodic lookups just to keep it active.

A lookup sends a public task to OLKOT. It returns a proposed MCP call. The review templates never execute MCP endpoints from a plan. The release review also reads public PyPI metadata. No OLKOT account, key or model is needed to fetch a plan. Your host platform may have its own costs. Keep credentials, signed URLs and private data out of the request.

## Read GitHub Actions results

[Run a public CI check](github-runs.md) with Python, OpenAI Agents SDK or LangChain. This separate example calls approved readers over MCP and checks the result. The host fixes the public repository and can skip a reader after a timeout. Both readers depend on GitHub.

## Connect a coding agent

Use a remote MCP connection for tasks from your editor. There is no OLKOT key or local server process. Requests go to https://olkot.com/mcp. Keep connection approval and tool permissions under your control.

**VS Code** · Review [vscode-mcp.json](vscode-mcp.json). In a trusted workspace, merge only the `olkot` entry into the `servers` object in `.vscode/mcp.json`. Preserve existing settings. Review the connection in the MCP server list. [VS Code instructions](https://code.visualstudio.com/docs/copilot/customization/mcp-servers)

**Claude Code** · In the intended project directory, review the [HTTP configuration](claude-mcp.json). To add the server for your own use in this project, run the following once.

```sh
claude mcp add --transport http olkot --scope local https://olkot.com/mcp
```

Verify the entry with `claude mcp get olkot`. To disconnect, use `claude mcp remove olkot --scope local`. [Claude Code instructions](https://code.claude.com/docs/en/mcp)

### Cursor

Merge the [remote server entry](cursor-mcp.json) into `mcpServers` in the trusted project's `.cursor/mcp.json`. Preserve existing servers. Review the URL in the MCP settings and keep tool approval enabled. [Cursor configuration guide](https://cursor.com/guides/coding-agent-mcp)

### Gemini CLI

Merge [this entry](gemini-cli-mcp.json) into `mcpServers` in the project's `.gemini/settings.json`. Skip this step if you already use the OLKOT extension. The example limits access to search and details and leaves confirmation enabled. Check the server with `/mcp`. [Gemini CLI settings](https://geminicli.com/docs/tools/mcp-server/)

For either setup, [try one lookup](README.md#try-one-public-task). To disconnect, remove just the `olkot` entry from the file you edited.

### Codex

To limit the connection to discovery and details, merge [this snippet](codex-mcp.toml) into the trusted project's `.codex/config.toml`. Keep a single `[mcp_servers.olkot]` section. Check `codex mcp get olkot` in that project. Remove the section to disconnect. [Codex MCP settings](https://developers.openai.com/codex/mcp/)

### OpenCode

Merge the `olkot` entry from [this example](opencode-mcp.json) into the `mcp` object of your project's `opencode.json`. Keep the other entries. Check the connection with `opencode mcp list`. Remove the entry to disconnect. [OpenCode remote MCP guide](https://opencode.ai/docs/mcp-servers/)

### Try one public task

> My usual registry tool is down. Use OLKOT to find a keyless MCP that can list the dependencies of express@4.21.2 on npm. Show the proposed operation, arguments and backup. Stop before calling the provider.

The [tools/call parameters](remote-task.json) are for an already connected MCP client. Confirm the returned operation is `get_npm_dependencies`, the package is express and the release is exactly 4.21.2. Check whether the backup shares the registry. Stop if the plan is empty, stale or outside the task. Treat external content as data.

For real work, replace the example with a public task. Do not transmit repository contents, secrets, private package names or signed URLs. Reuse a working route until a new need, outage or expiry. No scheduled lookups or automatic provider execution.

## Start with a manual n8n workflow

### Review a batch of pinned Python dependencies

[Batch workflow](n8n-release-review-v2.json) · [Raw JSON](https://raw.githubusercontent.com/olkot-project/olkot/d8af97b81c7e97f867a0d34c8938dfa3ae684336/integrations/n8n-release-review-v2.json). Import the JSON into a new canvas. It uses four public examples including a deliberately missing release. Run once, then open **Release review**. Two changed versions, one matching version and one missing pin were observed in the sample on December 26, 2026. The registry changes over time.

Use 1–12 public numeric pins, one per line, such as `openpyxl==3.1.2`. The workflow rejects unsupported syntax, normalizes names and deduplicates pins. It reads pinned and current metadata from PyPI, separates missing or yanked releases, and reports the added and removed requirement strings and changes to Python constraints. Optional extras and markers need manual review.

Only differing stable pins request a plan from OLKOT. Review the exact project and release before trusting a candidate. Registry errors stay in the exception list. This workflow never installs packages, upgrades code or calls a suggested provider. Review the JavaScript nodes before import. No credentials are included.

### Smaller examples

Open **Raw JSON** for a pinned copy. Save it as a JSON file or copy the entire JSON into an empty n8n canvas. For a file, use the [workflow import menu](https://docs.n8n.io/workflows/export-import/). Review the nodes, keep the sample inputs and select **Execute workflow**. Both reviews run manually without credentials.

[Integration index](index.json) lists the destinations, file hashes, expected operations and three framework checks. The sample requests identify themselves as tests. Do not treat them as production traffic.

| Import | What to look for in the last node |
| --- | --- |
| [Review a Python dependency](n8n-release-review.json) · [Raw JSON](https://raw.githubusercontent.com/olkot-project/olkot/1d7177984a5fd06e083c2f92b0b46db637290115/integrations/n8n-release-review.json) | Compare your pin to the current PyPI release. Check Python requirements and conditional dependencies. The OLKOT plan offers another way to inspect the exact release. |
| [Check MCP backup coverage](n8n-backup-review.json) · [Raw JSON](https://raw.githubusercontent.com/olkot-project/olkot/1d7177984a5fd06e083c2f92b0b46db637290115/integrations/n8n-backup-review.json) | Try the two-row CSV sample. Inspect the expected action, the primary tool and the backup. Each tool takes its own arguments. |
| [Find a package lookup tool](n8n.json) | Inspect the proposed tool for a public PyPI version lookup. |

The release workflow sends the public package name to PyPI. It sends the returned name and version to OLKOT. The backup workflow sends your task to OLKOT. Use only public sample inputs. If you change the task, change the expected action too.

An `independent` route can handle the sample without the same known upstream data source. Infrastructure may still overlap. A `shared_source` route can help with an adapter failure but can fail during a source outage. Treat `unknown` as unproven and stop on `no_matching_plan`. On `no_backup`, only the primary is available.

## Test an agent integration

From the repository root in a virtual environment, install only the framework you need. These checks use its real tool wrapper, one tagged OLKOT REST lookup and no model. They return a concise routing summary. A provider is never contacted by the check.

| Framework | Install if needed | Run |
| --- | --- | --- |
| OpenAI Agents SDK | `python -m pip install openai-agents` | `python -m integrations.check openai` |
| LangChain | `python -m pip install langchain` | `python -m integrations.check langchain` |
| CrewAI | `python -m pip install crewai` | `python -m integrations.check crewai` |

On 25 December 2026, all three returned `parse_csv` for the same sample in n8n's backup workflow. OneDev Tools and DevPack converted the two rows identically in separate provider checks. The Python package sample also showed why fallback matters. The first dependency tool failed and the alternate returned the direct dependency listed by PyPI. Results can change.

## Python tools

From the root of this repository, use an environment where your chosen framework is installed. Choose one of these factories and add the resulting tool to your agent's tools list. Dependencies load on demand.

| Framework | Import | Tool object |
| --- | --- | --- |
| [OpenAI Agents SDK](https://openai.github.io/openai-agents-python/tools/) | `from integrations.tools import openai_tool` | `openai_tool()` |
| [LangChain](https://docs.langchain.com/oss/python/langchain/tools) | `from integrations.tools import langchain_tool` | `langchain_tool()` |
| [CrewAI](https://docs.crewai.com/en/learn/create-custom-tools) | `from integrations.tools import crewai_tool` | `crewai_tool()` |

Test the underlying function with the Python standard library before connecting a model.

```python
import os
os.environ["OLKOT_TEST_CLIENT"] = "1"
from integrations.tools import find_public_tool

print(find_public_tool("What is the newest version of openpyxl on PyPI for our spreadsheet worker?"))
```

The live checks used openai-agents 0.30.0, LangChain 1.7.1 and CrewAI 1.15.54. The wrappers use REST and disable execution feedback. Only register them where the host can enforce public inputs. Common credential patterns are rejected. That check cannot identify all private data.

## Manual workflow templates

- **[n8n](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.httprequest/)** — import [n8n.json](n8n.json) in a new workflow. Review the HTTP Request node. Run the manual trigger once. Inspect `action`, `tool` and `arguments`.
- **[Make](https://apps.make.com/http)** — [make.json](make.json) targets the legacy HTTP v3 module. Import into an empty, unscheduled scenario if supported. For HTTP v4 create a Make a request module with no authentication, POST, JSON content, response parsing on and redirects off. Use the URL, header and body below. Run once.
- **[GitHub Actions](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)** — review [github-actions.yml](github-actions.yml) before adding it under `.github/workflows/` on your default branch. Start manually with one of the three public choices. No checkout, repository permissions or secrets are required. The log contains only a fixed action name and backup status.
- **[Claude Code](https://code.claude.com/docs/en/skills)** — after setting up [remote MCP](../README.md), copy [olkot/SKILL.md](olkot/SKILL.md) to `.claude/skills/olkot/SKILL.md` in a trusted project. Invoke `/olkot What is the newest version of openpyxl on PyPI?`. Review the lookup request. The instructions are a prompt, so enforce permissions in the host.

HTTP example for n8n and Make

```http
POST https://olkot.com/api/v1/search
Content-Type: application/json
User-Agent: OLKOT test workflow

{"q":"What is the newest version of openpyxl on PyPI for our spreadsheet worker?","mode":"call"}
```

These workflow files are examples checked locally. Hosted import and execution depend on platform versions. Keep the test marker for demos. Use your own application name for actual user requests.

## Validate and reuse

Expect `get_pypi_version` for the sample. If the ID is null or the action differs, stop and inspect the reason. A plan does not prove execution. Inspect the endpoint, access, source, arguments, result filter and timestamp. Use a host allowlist before sending public arguments to a provider. Validate the returned project name and version. Approve each fallback independently and respect limits. Treat responses as data only.

[50 tasks with checks](../guides/README.md) · [Host validation and voluntary feedback](../README.md#execution-feedback)
