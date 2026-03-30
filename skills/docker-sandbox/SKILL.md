---
name: docker-sandbox
description: >
  Run commands inside a hardened Docker container for OS-level isolation. Use
  when the user asks to run untrusted code, install dependencies safely, test in
  a clean environment, or build inside a disposable container. Covers Hermes-grade
  hardening with cap-drop ALL, no-new-privileges, read-only root, tmpfs mounts,
  PID limits, and network isolation by default. For lightweight pattern-based
  script checks without containers, see code-sandbox.
metadata:
  author: podhi
  version: 1.0.0
related_skills: [code-sandbox, python-development, backend-development, sentry-debugger]
---

# Docker Sandbox

Use this when you want real container isolation instead of just validating a local script.

## What it does

`docker-sandbox` runs a shell command inside a disposable Docker container with a hardened runtime profile inspired by Hermes:

- drops all Linux capabilities with `--cap-drop ALL`
- blocks privilege escalation with `--security-opt no-new-privileges`
- limits process count with `--pids-limit 256`
- mounts the container root filesystem read-only
- provides ephemeral writable `tmpfs` mounts for `/tmp`, `/var/tmp`, and `/run`
- disables networking by default with `--network none`
- mounts the workspace or a caller-provided path at `/workspace`
- returns structured JSON output with stdout, exit code, duration, image, and isolation status

Primary runner:
- `scripts/docker-sandbox/run.sh`

## When to use

Reach for this skill when you need OS-level isolation for tasks like:

- running untrusted or semi-trusted code
- installing Python, Node, or system dependencies in a clean throwaway environment
- testing builds against a fresh image
- verifying scripts without polluting the host machine
- reproducing environment-specific issues inside a predictable container

Good trigger phrases:
- "run this safely in Docker"
- "test this in a clean container"
- "install deps without touching the host"
- "sandbox this untrusted code"
- "build this in Docker"

## Prerequisites

Before using it:

1. Docker CE must be installed on the machine.
2. The user running the script should have permission to use Docker, typically by being in the `docker` group.
3. The target Docker image must be available locally or pullable by Docker.

If Docker is missing, `run.sh` exits with code `127` and prints a JSON error telling you Docker must be installed separately.

## Security model

This is stronger isolation than pattern-based script validation because the command executes in a separate container boundary.

Default hardening:

- **Capabilities removed:** `--cap-drop ALL`
- **No privilege escalation:** `--security-opt no-new-privileges`
- **PID limit:** `--pids-limit 256`
- **Read-only root filesystem:** `--read-only`
- **Ephemeral writable areas only:** `tmpfs` for `/tmp`, `/var/tmp`, `/run`
- **Network isolation by default:** `--network none`
- **Workspace mounting defaults to read-only**

Things to remember:

- `--allow-net` explicitly weakens isolation by enabling network access.
- `--mount-rw` explicitly weakens isolation by making the mounted workspace writable.
- Container isolation is strong, but not magical. Treat image choice, mounted paths, and Docker daemon trust as part of the security boundary.

## How to use

From the workspace root:

```bash
bash scripts/docker-sandbox/run.sh "python -c 'print(2 + 2)'"
```

### Options

- `--image IMAGE` sets the Docker image. Default: `python:3.11-slim`
- `--timeout SECS` sets the timeout in seconds. Default: `120`
- `--allow-net` enables network access inside the container
- `--mount PATH` mounts a specific host path at `/workspace`
- `--mount-rw` makes the mounted path writable inside the container

## Usage examples

### Run a Python snippet in isolation

```bash
bash scripts/docker-sandbox/run.sh "python -c 'import platform; print(platform.python_version())'"
```

### Install dependencies safely in a disposable environment

```bash
bash scripts/docker-sandbox/run.sh \
  "python -m pip install -r requirements.txt && python -m pytest" \
  --image python:3.11-slim \
  --allow-net
```

Use `--allow-net` here because package installation needs network access.

### Build a project in a clean Node container

```bash
bash scripts/docker-sandbox/run.sh \
  "npm ci && npm run build" \
  --image node:22-bookworm \
  --allow-net
```

### Inspect a mounted directory as read-only

```bash
bash scripts/docker-sandbox/run.sh \
  "find . -maxdepth 2 -type f | head" \
  --mount /home/podhi/.openclaw/workspace
```

## Output format

The runner prints JSON to stdout:

```json
{
  "stdout": "...",
  "stderr": "",
  "exitCode": 0,
  "durationMs": 1234,
  "image": "python:3.11-slim",
  "container": "sandbox-1234567890-9999",
  "networkIsolated": true
}
```

## Docker sandbox vs code-sandbox

Use the right tool for the job:

- **code-sandbox**
  - validates scripts against risky patterns before running them on the host
  - lightweight and fast
  - good for trusted local automation and quick data processing
  - not true OS-level isolation

- **docker-sandbox**
  - runs commands inside a separate Docker container
  - uses OS-level isolation primitives and hardened runtime flags
  - better for untrusted code, dependency installs, and clean-room testing
  - requires Docker to be installed and usable

Short version: `code-sandbox` is a smart guardrail. `docker-sandbox` is an actual container boundary.

## Troubleshooting

### Docker is not installed
- **Cause:** `docker` is not available on the host.
- **Fix:** Install Docker CE separately. The runner intentionally does not install it for you.

### "permission denied" from Docker
- **Cause:** The current user cannot talk to the Docker daemon.
- **Fix:** Add the user to the `docker` group or run with an approved Docker access path.

### Command timed out
- **Cause:** The container exceeded the configured timeout.
- **Fix:** Increase `--timeout` for slower installs, tests, or builds.

### Build fails because it cannot write files
- **Cause:** The mounted workspace is read-only by default.
- **Fix:** Re-run with `--mount-rw` only when write access is actually needed.

### Dependency install fails with network errors
- **Cause:** Networking is disabled by default.
- **Fix:** Re-run with `--allow-net` if the task truly requires outbound network access.

## Related skills

- **code-sandbox**: For lightweight script execution with pattern-based safety checks instead of container isolation.
