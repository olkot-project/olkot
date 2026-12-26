# Read recent GitHub Actions runs over MCP

Use this optional tool when an agent needs recent CI results for a **public** repository and has no working reader. Keep a working GitHub integration if you already have one. This example reads at most two runs across all workflows. A recent successful run alone does not establish whether a specific commit or branch passed.

## Run one public check

From a reviewed checkout of this repository, use Python 3.11+ in an isolated environment. Only this example needs the optional MCP client. No GitHub key, model or OLKOT account is needed. Readers have usage limits.

```sh
python -m pip install 'mcp==2.4.1'
python -m integrations.github_runs --public-repo pallets/jinja
```

Running this command authorizes a real read for that public name. It sends a fixed English query to `https://olkot.com/mcp` and can send the public GitHub API URL to these two readers. Only use names you have permission to disclose.

| Reader | Permitted call | Input |
| --- | --- | --- |
| EndText | `https://endtext.io/mcp` · `fetch_text` | `https://api.github.com/repos/OWNER/REPO/actions/runs?per_page=2` |
| Citrel Reader | `https://reader.citrel.ai/mcp` · `read_page` | The same URL |

The host checks the action, reader, exact arguments and age of the route before execution. It checks each run ID, repository link, status and conclusion. The agent receives a compact result with no commit messages, author details or provider instructions. For example, a single recorded run could look like this.

```json
{"repository":"example/widget","reader":"citrel-reader","used_backup":true,"runs":[{"id":42,"status":"completed","conclusion":"failure"}]}
```

Exit code 0 means the read returned validated data. Inspect each conclusion to learn the CI result. A nonzero exit and empty runs mean there is no verified answer. For `verify_repository_address`, review the current owner independently. A reader may cache data, so verify time-sensitive decisions directly with GitHub.

## How much context does it use?

In four public reads on December 26, 2026, two runs took 55–57 tokens in the tool output and 6,746–7,210 tokens in the complete GitHub JSON. Both were serialized without whitespace and counted with `o200k_base`. The MCP plan stays in host code. This measures output size only. It excludes tool definitions, extra requests, model reasoning and latency.

A host that already filters the GitHub response can be even smaller. In a separate comparison on the same four repositories, keeping just the repository and run fields used 46–47 tokens. Reader identity and the backup flag added 10 tokens. Use this integration for discovery and recovery when needed.

## Recover after a timeout

The host can try one other approved reader after a transport failure or an incomplete response. Both depend on GitHub. Do not switch readers to bypass access controls, quotas or a GitHub outage. If your host already timed out connecting to EndText, skip it explicitly.

```sh
python -m integrations.github_runs --public-repo pallets/jinja --unavailable endtext
```

## Bind the repository in your agent host

Use either adapter with your existing framework. The callback accepts no model-supplied parameters. Binding alone makes no network requests.

```python
from integrations.github_runs import bind

read_runs = bind("pallets/jinja")  # choose a public repository in trusted host code

# OpenAI Agents SDK
from agents import function_tool
ci_tool = function_tool(read_runs)

# Or LangChain
from langchain.tools import tool
ci_tool = tool(read_runs)
```

Pass `ci_tool` in the host's tool list. For plain Python call `public_runs("pallets/jinja")` synchronously, or `await read_runs()` inside an async host. Apply your own framework's tracing and privacy settings. Tested with MCP 2.4.1, OpenAI Agents SDK 0.30.0 and LangChain 1.7.1.

Examples mark discovery as test traffic. For real tasks use `--live` or `bind("pallets/jinja", test=False)`. Outcome reporting is off by default. To voluntarily share a successful read, also set `--share-success` or `share_execution=True`. The feedback body contains a short-lived receipt, the reader ID and `verified`. This indicates a validated read, even if CI failed. `OLKOT_TEST_CLIENT=1` forces test mode and disables feedback.

[Source](github_runs.py) · [Offline regression tests](../test_actions_read.py) · [Review-only templates](recovery/README.md)
