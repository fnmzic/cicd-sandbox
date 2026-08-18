from __future__ import annotations

import argparse
import json
import sys

from portscan.scanner import parse_ports, scan_ports


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="portscan",
        description=(
            "Simple TCP port scanner for CI/CD practice. "
            "Scan only hosts you own or have permission to test."
        ),
    )
    parser.add_argument(
        "--host",
        default="127.0.0.1",
        help="Hostname or IPv4 address to scan (default: 127.0.0.1)",
    )
    parser.add_argument(
        "--ports",
        default="22,80,443,8080",
        help="Comma-separated ports and/or ranges, e.g. 22,80,8000-8010",
    )
    parser.add_argument("--timeout", type=float, default=0.5, help="Seconds per port")
    parser.add_argument("--workers", type=int, default=32, help="Parallel probes")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        ports = parse_ports(args.ports)
        ip, results = scan_ports(
            host=args.host,
            ports=ports,
            timeout=args.timeout,
            workers=args.workers,
        )
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"error: cannot resolve or reach {args.host}: {exc}", file=sys.stderr)
        return 1

    open_ports = [item.port for item in results if item.is_open]
    closed_ports = [item.port for item in results if not item.is_open]

    if args.json:
        print(
            json.dumps(
                {
                    "host": args.host,
                    "ip": ip,
                    "open": open_ports,
                    "closed": closed_ports,
                }
            )
        )
        return 0

    print(f"Scanning {args.host} ({ip})")
    for item in results:
        state = "open" if item.is_open else "closed"
        extra = f" ({item.error})" if item.error else ""
        print(f"  {item.port:>5}/tcp  {state}{extra}")
    print(f"Open: {len(open_ports)}  Closed: {len(closed_ports)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
