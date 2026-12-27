# Recover one failed public read

Keep the tool that already works. If a tool is missing, request one fresh plan. If a known reader times out, exclude its ID and hostname. Stop on quotas, permission errors, payment, writes or private inputs. A different hostname alone cannot establish an independent data source.

## Eight n8n workflows

Use **Raw JSON** to copy a pinned URL into the n8n import menu or save the file for manual import. Check the SHA-256 against the manifest before running it. Review the nodes, then run the manual trigger. Each example simulates a provider timeout and sends one fixed public task to OLKOT. No account on OLKOT, credentials, model or provider call is needed. Runs are marked as tests. [Checksums and acceptance checks](workflows.json) cover the files below.

- [Recover a public PDF extraction when a reader times out](pdf-to-text.json) · [Raw JSON](https://raw.githubusercontent.com/olkot-project/olkot/d8af97b81c7e97f867a0d34c8938dfa3ae684336/integrations/recovery/pdf-to-text.json)
- [Replace a failed page reader for a documentation import](webpage-to-markdown.json) · [Raw JSON](https://raw.githubusercontent.com/olkot-project/olkot/d8af97b81c7e97f867a0d34c8938dfa3ae684336/integrations/recovery/webpage-to-markdown.json)
- [Troubleshoot a missing CI workflow reader](github-actions.json) · [Raw JSON](https://raw.githubusercontent.com/olkot-project/olkot/d8af97b81c7e97f867a0d34c8938dfa3ae684336/integrations/recovery/github-actions.json)
- [Recover a pinned npm dependency audit](npm-dependencies.json) · [Raw JSON](https://raw.githubusercontent.com/olkot-project/olkot/d8af97b81c7e97f867a0d34c8938dfa3ae684336/integrations/recovery/npm-dependencies.json)
- [Switch time sources before scheduling a notification](local-time.json) · [Raw JSON](https://raw.githubusercontent.com/olkot-project/olkot/d8af97b81c7e97f867a0d34c8938dfa3ae684336/integrations/recovery/local-time.json)
- [Double-check a monthly automation schedule](explain-cron.json) · [Raw JSON](https://raw.githubusercontent.com/olkot-project/olkot/d8af97b81c7e97f867a0d34c8938dfa3ae684336/integrations/recovery/explain-cron.json)
- [Find a backup for a build timing table](csv-to-markdown.json) · [Raw JSON](https://raw.githubusercontent.com/olkot-project/olkot/d8af97b81c7e97f867a0d34c8938dfa3ae684336/integrations/recovery/csv-to-markdown.json)
- [Replace a failed JSONPath reader for a job queue](jsonpath.json) · [Raw JSON](https://raw.githubusercontent.com/olkot-project/olkot/d8af97b81c7e97f867a0d34c8938dfa3ae684336/integrations/recovery/jsonpath.json)

The last node reports a candidate or a stop reason. Inspect the full arguments in the preceding HTTP node. For a new task change the input, operation, provider ID, endpoint and verification note together. Set the failure to `source_unavailable` if the data source itself failed. Use only on a failure branch and never feed a returned URL directly into an HTTP node.

## Eight executable examples

Run from the repository root. The Python examples have no third-party dependencies. Use an isolated environment for the optional packages. Tested with openai-agents 0.30.0, langchain 1.7.1 and langgraph 1.3.6. The SDK examples call the tool directly with model tracing disabled. No model request is made.

```sh
python -m integrations.recovery openai-pdf-to-text
python -m integrations.recovery openai-npm-dependencies
python -m integrations.recovery openai-csv-to-json
python -m integrations.recovery langchain-github-actions
python -m integrations.recovery langchain-webpage-to-markdown
python -m integrations.recovery langgraph-local-time
python -m integrations.recovery python-explain-cron
python -m integrations.recovery python-jsonpath
```

For a custom workflow import `review` from `integrations.recovery`. Use the fields in [recipes.json](recipes.json) and pass only sanitized public inputs. The sample failure metadata stays local. A changed or expired plan may return `no_match`.

## Four editor prompts

Read the instructions first. With OLKOT configured, invoke a prompt manually in Claude Code or attach a rule explicitly in Cursor. These are instruction files, with no automatic installation.

- [claude-github-readme](claude-github-readme.md)
- [claude-pypi](claude-pypi.md)
- [cursor-http-headers](cursor-http-headers.mdc)
- [cursor-validate-json](cursor-validate-json.mdc)

## Run a replacement under host control

The examples above stop for review. To execute inside a trusted host, import `recover_read` from [recovery.py](../../recovery.py). The caller supplies all three callbacks.

```python
from recovery import recover_read

def after_timeout(public_task, failed, approved_read, allow, verify):
    return recover_read(public_task, "parse_csv", approved_read,
                        failed_id=failed["id"], failed_endpoint=failed["endpoint"],
                        failure="unavailable", approve=allow, validate=verify)
```

`allow(action, entry)` must check an explicit allowlist including the exact provider, tool, endpoint and expected public inputs. `approved_read(entry)` enforces network policy, size limits and deadlines and returns an MCP tool result. `verify(entry, result)` must check actual values and completeness. Only an explicit True accepts the result. A failed check stops the attempt. Recent availability is not a security review.

## Optional attribution

Keep the sample test markers. Real integrations may identify the template voluntarily. Set `OLKOT_INTEGRATION` to a recipe key in a dedicated Python process, or use `OLKOT-Workflow/1 integration/n8n-jsonpath` as the User-Agent in a real copy of the JSONPath workflow. For another workflow substitute `n8n-` plus the filename stem. Never add account IDs or task data to a label. Test mode overrides the Python label. These labels identify a template only. They do not prove execution or establish a unique agent. Execution feedback is separate and off by default.
