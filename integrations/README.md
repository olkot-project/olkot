# Add one public lookup to a workflow

Use an existing trusted tool first. Ask OLKOT once when a tool is missing or a route has failed. Cache a working choice for the next task. Never schedule periodic lookups just to keep it active.

A lookup sends a public task to OLKOT. It returns a proposed MCP call. These templates stop before provider execution. No OLKOT account, key or model is needed to fetch a plan. Your host platform may have its own costs. Keep credentials, signed URLs and private data out of the request.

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

All three wrappers were invoked locally with a saved OLKOT plan, using openai-agents 0.30.0, LangChain 1.7.1 and CrewAI 1.15.54. The wrappers use REST and disable execution feedback. Only register them where the host can enforce public inputs. Common credential patterns are rejected. That check cannot identify all private data.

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
