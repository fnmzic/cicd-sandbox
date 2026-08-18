from __future__ import annotations

import socket
from unittest.mock import MagicMock, patch

import pytest

from portscan.scanner import parse_ports, probe_port, scan_ports


def test_parse_ports_list_and_range() -> None:
    assert parse_ports("22,80,443") == [22, 80, 443]
    assert parse_ports("8000-8002") == [8000, 8001, 8002]
    assert parse_ports("22, 8000-8001, 443") == [22, 443, 8000, 8001]


def test_parse_ports_rejects_empty_and_invalid() -> None:
    with pytest.raises(ValueError):
        parse_ports("")
    with pytest.raises(ValueError):
        parse_ports("0")
    with pytest.raises(ValueError):
        parse_ports("70000")
    with pytest.raises(ValueError):
        parse_ports("10-1")


def test_probe_port_open_when_connect_succeeds() -> None:
    fake_sock = MagicMock()
    fake_sock.connect_ex.return_value = 0
    with patch("portscan.scanner.socket.socket", return_value=fake_sock):
        status = probe_port("127.0.0.1", 80)
    assert status.port == 80
    assert status.is_open is True
    fake_sock.close.assert_called_once()


def test_probe_port_closed_when_connect_fails() -> None:
    fake_sock = MagicMock()
    fake_sock.connect_ex.return_value = 111
    with patch("portscan.scanner.socket.socket", return_value=fake_sock):
        status = probe_port("127.0.0.1", 81)
    assert status.is_open is False


def test_scan_detects_locally_bound_port() -> None:
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind(("127.0.0.1", 0))
    server.listen(1)
    port = server.getsockname()[1]
    try:
        ip, results = scan_ports("127.0.0.1", [port], timeout=0.5, workers=1)
    finally:
        server.close()

    assert ip == "127.0.0.1"
    assert results[0].port == port
    assert results[0].is_open is True
