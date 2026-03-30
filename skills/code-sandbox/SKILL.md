---
name: code-sandbox
description: >
  Execute Python or Node.js scripts in a constrained sandbox with safety validation
  and structured JSON output. Use when you need to run data processing, analysis,
  file operations, or multi-step computations that are easier as scripts than
  individual tool calls.
related_skills: [docker-sandbox, python-development, javascript-typescript, playwright-testing]
---

# Code Sandbox

Use this when a task is easier to express as a small script than a pile of one-off tool calls.

## When to use

Reach for the sandbox when you need to:
- analyze or transform data in multiple steps
- process batches of files
- run repeatable calculations
- script small workspace-local automations
- prototype logic in Python or Node.js before folding it into a larger workflow

## How to use

1. Write a script to a temporary path such as `/tmp/analyze.py` or `/tmp/process.js`.
2. Run it through the sandbox from the workspace root:

```bash
bash scripts/code-sandbox/run.sh /tmp/analyze.py python3
bash scripts/code-sandbox/run.sh /tmp/process.js node
```

### Options

- `--timeout N` sets the execution timeout in seconds. Default: `60`
- `--allow-net` allows scripts that make network requests to pass validation

Examples:

```bash
bash scripts/code-sandbox/run.sh /tmp/analyze.py python3 --timeout 15
bash scripts/code-sandbox/run.sh /tmp/fetch.js node --allow-net --timeout 30
```

## Safety rules

Before execution, `scripts/code-sandbox/validate.sh` scans the script and blocks common risky patterns.

Blocked by default:
- recursive deletion patterns like `rm -rf`, `rm -r`, or `shutil.rmtree`
- destructive shell calls via `os.system(...)` or `subprocess...shell=True`
- dynamic code execution via `eval(...)` or `exec(...)`
- references to restricted paths such as `/etc/`, `/usr/`, `/bin/`, and `/home/podhi/.ssh/`
- credential-like string literals containing `API_KEY`, `SECRET`, `TOKEN`, or `PASSWORD`
- low-level modules like `ctypes` and `cffi`
- network access patterns unless `--allow-net` is passed

Important: this is a lightweight guardrail, not true OS-level isolation. Network blocking is advisory. When `--allow-net` is not set, the sandbox exports `SANDBOX_NO_NET=1` so scripts can opt out of network use.

## Output format

`run.sh` prints JSON to stdout with:

```json
{
  "stdout": "...",
  "stderr": "...",
  "exitCode": 0,
  "durationMs": 123,
  "language": "python3",
  "script": "/tmp/analyze.py"
}
```

Fields:
- `stdout`: captured script stdout
- `stderr`: captured script stderr, or validator output when execution is refused
- `exitCode`: script exit status, `124` on timeout, `126` on validation refusal
- `durationMs`: wall-clock execution time in milliseconds
- `language`: `python3` or `node`
- `script`: absolute path to the script that was requested

## Examples

### Python data analysis

```python
import json
import glob

files = glob.glob('/home/podhi/.openclaw/workspace/memory/tree/**/*.md', recursive=True)
print(json.dumps({"total": len(files)}))
```

Run it:

```bash
bash scripts/code-sandbox/run.sh /tmp/analyze.py python3
```

### Node.js file processing

```javascript
const fs = require('fs');
const path = require('path');

const root = '/home/podhi/.openclaw/workspace/docs';
const files = fs.readdirSync(root).filter(name => name.endsWith('.md'));
console.log(JSON.stringify({ count: files.length, sample: files.slice(0, 5) }));
```

Run it:

```bash
bash scripts/code-sandbox/run.sh /tmp/process.js node --timeout 20
```

## Notes

- Scripts run with working directory `/home/podhi/.openclaw/workspace`
- Keep scripts small and task-specific
- If validation blocks something you truly need, inspect the pattern first instead of blindly disabling safety
