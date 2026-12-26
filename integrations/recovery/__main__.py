import argparse
import asyncio
import json
import os
from . import RECIPES, review

parser = argparse.ArgumentParser(description="Send one fixed test task to OLKOT. No provider or model call.")
parser.add_argument("example", choices=[k for k,v in RECIPES.items() if "file" not in v])
args = parser.parse_args()
os.environ.update(OLKOT_TEST_CLIENT="1", OPENAI_AGENTS_DISABLE_TRACING="1",
                  LANGSMITH_TRACING="false", LANGCHAIN_TRACING_V2="false", OTEL_SDK_DISABLED="true")
result = asyncio.run(review(**RECIPES[args.example]))
print(json.dumps(result, indent=2))
raise SystemExit(0 if result["status"]=="review" else 1)
