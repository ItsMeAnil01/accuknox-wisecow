#!/usr/bin/env python3
import argparse
import logging
import shutil
import subprocess
import sys
import time


# write logs to both console and a file
def setup_logger(log_file):
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler(log_file),
        ],
    )


def read_cpu_times():
    with open("/proc/stat", "r", encoding="utf-8") as f:
        parts = list(map(int, f.readline().split()[1:]))
    idle = parts[3] + (parts[4] if len(parts) > 4 else 0)
    return idle, sum(parts)


# compare two quick reads of /proc/stat to get cpu usage %
def get_cpu_usage():
    idle1, total1 = read_cpu_times()
    time.sleep(0.5)
    idle2, total2 = read_cpu_times()
    total_diff = total2 - total1
    if total_diff <= 0:
        return 0.0
    return 100.0 * (1.0 - (idle2 - idle1) / total_diff)


def get_memory_usage():
    info = {}
    with open("/proc/meminfo", "r", encoding="utf-8") as f:
        for line in f:
            if ":" in line:
                key, val = line.split(":", 1)
                info[key.strip()] = int(val.strip().split()[0])
    total = info["MemTotal"]
    available = info.get("MemAvailable", info.get("MemFree", 0))
    return 100.0 * (1.0 - available / total)


def get_disk_usage(path="/"):
    usage = shutil.disk_usage(path)
    return 100.0 * usage.used / usage.total


def get_process_count():
    output = subprocess.check_output(["ps", "-e", "--no-headers"], text=True)
    return len([line for line in output.splitlines() if line.strip()])


def parse_args():
    parser = argparse.ArgumentParser(description="Linux system health monitor")
    parser.add_argument("--cpu", type=float, default=80.0)
    parser.add_argument("--mem", type=float, default=80.0)
    parser.add_argument("--disk", type=float, default=80.0)
    parser.add_argument("--procs", type=int, default=300)
    parser.add_argument("--path", default="/")
    parser.add_argument("--log-file", default="health.log")
    return parser.parse_args()


def main():
    args = parse_args()
    setup_logger(args.log_file)

    try:
        cpu_usage = get_cpu_usage()
        mem_usage = get_memory_usage()
    except FileNotFoundError as exc:
        logging.error("This script requires Linux /proc metrics: %s", exc)
        return 2

    disk_usage = get_disk_usage(args.path)
    total_procs = get_process_count()

    logging.info(
        "CPU=%.1f%% MEM=%.1f%% DISK=%.1f%% PROCESSES=%d",
        cpu_usage,
        mem_usage,
        disk_usage,
        total_procs,
    )

    # collect alerts for any metric over the limit
    alerts = []
    if cpu_usage > args.cpu:
        alerts.append(f"ALERT CPU usage {cpu_usage:.1f}% > {args.cpu:.1f}%")
    if mem_usage > args.mem:
        alerts.append(f"ALERT Memory usage {mem_usage:.1f}% > {args.mem:.1f}%")
    if disk_usage > args.disk:
        alerts.append(f"ALERT Disk usage {disk_usage:.1f}% > {args.disk:.1f}%")
    if total_procs > args.procs:
        alerts.append(f"ALERT Running processes {total_procs} > {args.procs}")

    for alert_msg in alerts:
        logging.warning(alert_msg)

    return 1 if alerts else 0


if __name__ == "__main__":
    sys.exit(main())
