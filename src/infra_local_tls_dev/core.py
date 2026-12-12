"""Validate a local HTTPS Caddy development stack."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml


@dataclass(frozen=True, slots=True)
class Finding:
    rule: str
    message: str

    def to_dict(self):
        return {"rule": self.rule, "message": self.message}


def validate_compose(data):
    findings = []
    services = data.get("services") or {}
    caddy = services.get("caddy") or {}
    if not services:
        findings.append(Finding("missing_services", "compose file must define services"))
    if "caddy" not in services:
        findings.append(Finding("missing_caddy", "caddy service is required"))
    ports = [str(p) for p in caddy.get("ports", [])]
    if not any(p.split(":")[0].strip('"') == "443" for p in ports):
        findings.append(Finding("missing_https_port", "publish host port 443 for local HTTPS"))
    volumes = [str(v) for v in caddy.get("volumes", [])]
    if not any("Caddyfile" in v for v in volumes):
        findings.append(Finding("missing_caddyfile", "mount the local Caddyfile"))
    extra_hosts = caddy.get("extra_hosts") or []
    if isinstance(extra_hosts, dict):
        extra_hosts = [f"{k}:{v}" for k, v in extra_hosts.items()]
    if not any("host.docker.internal" in str(h) for h in extra_hosts):
        findings.append(
            Finding(
                "missing_extra_hosts", "add host.docker.internal:host-gateway for host services"
            )
        )
    return findings


def validate_caddyfile(text):
    findings = []
    if "*.local.test" not in text and ".local.test" not in text:
        findings.append(Finding("missing_local_domain", "route *.local.test subdomains"))
    if "tls internal" not in text and "mkcert" not in text.lower():
        findings.append(
            Finding("missing_local_tls", "use tls internal or mkcert-issued certificates")
        )
    if "reverse_proxy" not in text:
        findings.append(
            Finding("missing_reverse_proxy", "reverse_proxy each local subdomain to its dev port")
        )
    return findings


def validate_files(compose_path, caddyfile_path):
    data = yaml.safe_load(Path(compose_path).read_text(encoding="utf-8")) or {}
    findings = validate_compose(data)
    findings += validate_caddyfile(Path(caddyfile_path).read_text(encoding="utf-8"))
    return findings


def mkcert_script(domain=".local.test"):
    return (
        "#!/bin/sh\nset -eu\n"
        "command -v mkcert >/dev/null || { echo 'install mkcert first'; exit 1; }\n"
        "mkcert -install\n"
        f"mkcert '*{domain}' localhost\n"
    )


def hosts_entries(port_map):
    return "\n".join(f"127.0.0.1 {name}" for name in port_map)
