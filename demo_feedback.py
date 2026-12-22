"""Run with python3 demo_feedback.py. All inputs are fake and transport is mocked."""

import json
import os
from unittest.mock import patch

from execution_feedback import attach_check


def main():
    example = {"id": "sample-pdf", "action": "extract_pdf_tables",
               "feedback_token": "0" * 24}
    # In an app, reuse the existing check on the local provider result.
    cases = [("Expected columns", [["Item", "Total"], ["Sample", 12]]),
             ("HTTP 200, empty table", []), ("Unknown result", None)]
    with patch.dict(os.environ, OLKOT_TEST_CLIENT="0"), patch("execution_feedback._post") as send:
        for label, table in cases:
            send.reset_mock()
            plan, finish = attach_check(example, share_execution=True)
            finish(plan["id"], validate=lambda: None if table is None else
                   len(table) > 1 and table[0] == ["Item", "Total"])
            payload = send.call_args.args[0] if send.called else None
            print(label, json.dumps(payload) if payload else "skipped")
    print("Offline demo. No data was sent.")


if __name__ == "__main__":
    main()
