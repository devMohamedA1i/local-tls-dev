from infra_local_tls_dev import mkcert_script, validate_files
from infra_local_tls_dev.cli import main


def good_stack(tmp_path):
    compose = tmp_path / "docker-compose.yml"
    caddy = tmp_path / "Caddyfile"
    compose.write_text(
        "services:\n"
        "  caddy:\n"
        "    image: caddy:2-alpine\n"
        '    ports: ["443:443", "80:80"]\n'
        '    volumes: ["./Caddyfile:/etc/caddy/Caddyfile:ro"]\n'
        '    extra_hosts: ["host.docker.internal:host-gateway"]\n'
    )
    caddy.write_text("*.local.test {\n tls internal\n reverse_proxy host.docker.internal:5173\n}\n")
    return compose, caddy


def test_validate_good(tmp_path):
    compose, caddy = good_stack(tmp_path)
    assert validate_files(compose, caddy) == []


def test_validate_missing(tmp_path):
    compose, caddy = good_stack(tmp_path)
    caddy.write_text("example.com {\n}\n")
    rules = {f.rule for f in validate_files(compose, caddy)}
    assert "missing_local_domain" in rules
    assert "missing_reverse_proxy" in rules


def test_mkcert_and_cli(tmp_path, capsys):
    assert "mkcert -install" in mkcert_script()
    compose, caddy = good_stack(tmp_path)
    assert (
        main(
            ["validate", "--compose", str(compose), "--caddyfile", str(caddy), "--fail-on-findings"]
        )
        == 0
    )
