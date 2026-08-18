import json

from portscan.cli import main


def test_cli_json_reports_the_open_local_port(capsys) -> None:
    import socket

    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind(("127.0.0.1", 0))
    server.listen(1)
    port = server.getsockname()[1]
    try:
        code = main(["--host", "127.0.0.1", "--ports", str(port), "--json", "--timeout", "0.5"])
    finally:
        server.close()

    assert code == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["open"] == [port]


def test_cli_rejects_bad_ports() -> None:
    assert main(["--ports", "0"]) == 2
