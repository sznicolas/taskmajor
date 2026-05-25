# Error Reporting

Use this prompt when a tool fails unexpectedly.

## What to log
- `tool_name`: the exact failing tool
- `parameters`: the exact arguments sent
- `error`: the raw error message or unexpected response

## Rules
- Call `report_error` after unexpected tool behavior.
- Do not hide or paraphrase the failure details.
- Continue only after the failure is captured.
