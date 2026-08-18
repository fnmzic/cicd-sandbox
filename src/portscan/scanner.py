"""TCP connect-scan using the standard library `socket` module."""

from __future__ import annotations

import socket
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass


@dataclass(frozen=True)
class PortStatus:
    port: int
    is_open: bool
    error: str | None = None


def parse_ports(spec: str) -> list[int]:
    """Parse a port list such as ``22,80,443`` or ``8000-8010`` or a mix of both."""
    ports: set[int] = set()
    for chunk in spec.split(","):
        token = chunk.strip()
        if not token:
            continue
        if "-" in token:
            start_text, end_text = token.split("-", 1)
            start, end = int(start_text), int(end_text)
            if start > end:
                raise ValueError(f"Invalid port range: {token}")
            if start < 1 or end > 65535:
                raise ValueError(f"Ports must be in 1-65535: {token}")
            ports.update(range(start, end + 1))
            continue
        port = int(token)
        if port < 1 or port > 65535:
            raise ValueError(f"Ports must be in 1-65535: {port}")
        ports.add(port)
    if not ports:
        raise ValueError("No ports specified")
    return sorted(ports)


def probe_port(host: str, port: int, timeout: float = 0.5) -> PortStatus:
    """Return whether a TCP port accepts a connection."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        sock.settimeout(timeout)
        result = sock.connect_ex((host, port))
        return PortStatus(port=port, is_open=result == 0)
    except OSError as exc:
        return PortStatus(port=port, is_open=False, error=str(exc))
    finally:
        sock.close()


def scan_ports(
    host: str,
    ports: list[int],
    timeout: float = 0.5,
    workers: int = 32,
) -> tuple[str, list[PortStatus]]:
    """Resolve ``host`` and probe each port. Returns ``(ip, results)``."""
    ip = socket.gethostbyname(host)
    if not ports:
        return ip, []

    max_workers = max(1, min(workers, len(ports)))
    results: list[PortStatus] = []
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        futures = [pool.submit(probe_port, ip, port, timeout) for port in ports]
        for future in as_completed(futures):
            results.append(future.result())
    return ip, sorted(results, key=lambda item: item.port)
