# infra-local-tls-dev

One-command local HTTPS proxy routing `*.local.test` subdomains cleanly to local development ports.

Built in Python for DevOps, application security, and backend infrastructure—container-ready, auditable, and tested offline.

## Problem

Secure-context APIs need HTTPS locally, but self-signed warnings and `/etc/hosts` edits are friction. This kit validates a Caddy stack for local subdomains and generates the mkcert step.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Validate the bundled stack:

```bash
infra-local-tls-dev validate --compose docker-compose.yml --caddyfile Caddyfile --fail-on-findings
```

3. Start Caddy and map names in `/etc/hosts`:

```text
127.0.0.1 app.local.test api.local.test
```

```bash
docker compose up -d
```

## Architecture

Caddy terminates `*.local.test` with internal TLS and reverse-proxies to `host.docker.internal` development ports. The validator checks published 443, mounted Caddyfile/certs, extra_hosts, local domains, TLS mode, and reverse proxies.

## Usage

```python
from infra_local_tls_dev import mkcert_script

print(mkcert_script())
```

CLI commands: `validate [--compose PATH] [--caddyfile PATH] [--json] [--fail-on-findings]` and `mkcert [--domain DOMAIN]`.

## License

Apache-2.0. See [LICENSE](LICENSE).
