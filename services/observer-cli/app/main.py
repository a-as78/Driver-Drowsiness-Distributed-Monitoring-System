import argparse
import json
import os

import requests

BASE_URL = os.getenv("OBSERVER_MANAGER_BASE_URL", "http://localhost:8000")


def print_response(response: requests.Response) -> None:
    print(f"HTTP {response.status_code}")
    try:
        print(json.dumps(response.json(), indent=2))
    except Exception:  # noqa: BLE001
        print(response.text)


def cmd_status(args: argparse.Namespace) -> None:
    resp = requests.get(f"{BASE_URL}/api/v1/vehicles", timeout=5)
    print_response(resp)


def cmd_vehicle(args: argparse.Namespace) -> None:
    resp = requests.get(f"{BASE_URL}/api/v1/vehicles/{args.vehicle_id}", timeout=5)
    print_response(resp)


def cmd_alerts(args: argparse.Namespace) -> None:
    resp = requests.get(f"{BASE_URL}/api/v1/alerts", params={"limit": args.limit}, timeout=5)
    print_response(resp)


def cmd_config(args: argparse.Namespace) -> None:
    payload = {}
    if args.threshold is not None:
        payload["alertnessThreshold"] = args.threshold
    if args.alerts_enabled is not None:
        payload["alertsEnabled"] = args.alerts_enabled.lower() == "true"
    if args.sampling_interval is not None:
        payload["defaultSamplingIntervalSec"] = args.sampling_interval

    resp = requests.post(f"{BASE_URL}/api/v1/config", json=payload, timeout=5)
    print_response(resp)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Observer CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    status_parser = sub.add_parser("status", help="List all vehicles")
    status_parser.set_defaults(func=cmd_status)

    vehicle_parser = sub.add_parser("vehicle", help="Get one vehicle status")
    vehicle_parser.add_argument("vehicle_id")
    vehicle_parser.set_defaults(func=cmd_vehicle)

    alerts_parser = sub.add_parser("alerts", help="List recent alerts")
    alerts_parser.add_argument("--limit", type=int, default=50)
    alerts_parser.set_defaults(func=cmd_alerts)

    config_parser = sub.add_parser("config", help="Update manager config")
    config_parser.add_argument("--threshold", type=float)
    config_parser.add_argument("--alerts-enabled", choices=["true", "false"])
    config_parser.add_argument("--sampling-interval", type=int)
    config_parser.set_defaults(func=cmd_config)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
