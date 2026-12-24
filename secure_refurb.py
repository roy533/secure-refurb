from dbm import error
import platform
import shutil
import json
import sys
import argparse
import math
import os
import subprocess
def check_disk_space(path=".", minimum_free_gib=20):
    try:
        disk = shutil.disk_usage(path)
    except OSError as error:
       return {
           "path": path,
           "free_gib": None,
           "minimum_free_gib": minimum_free_gib,
           "passed": None,
           "error": str(error)
    }

    free_gib = disk.free / (1024 ** 3)

    return {
        "path": path,
        "free_gib": round(free_gib, 1),
        "minimum_free_gib": minimum_free_gib,
        "passed": free_gib >= minimum_free_gib,
        "error": None
    }

def check_memory_capacity(minimum_gib=4):
    try:
        with open("/proc/meminfo", "r", encoding="utf-8") as meminfo_file:
            contents = meminfo_file.read()

        for line in contents.splitlines():
            if line.startswith("MemTotal:"):
                fields = line.split()
                total_kib = int(fields[1])
                total_gib = total_kib / (1024 ** 2)  # Convert KiB to GiB
                return {
                    "total_gib": round(total_gib, 1),
                    "minimum_gib": minimum_gib,
                    "passed": total_gib >= minimum_gib,
                    "error": None
                }

        raise ValueError("MemTotal not found in /proc/meminfo")
    except (OSError, ValueError) as error:
        return {
            "total_gib": None,
            "minimum_gib": minimum_gib,
            "passed": None,
            "error": str(error)
        }

def non_negative_finite_gib(value):
    try:
        number = float(value)
    except ValueError:
        raise argparse.ArgumentTypeError("must be a number")

    if not math.isfinite(number) or number < 0:
        raise argparse.ArgumentTypeError("must be a finite non-negative number")
    return number

def check_firewall_status():
    try:
        result = subprocess.run(
            ["ufw", "status"],
            capture_output=True,
            text=True,
            timeout=5,
            env={**os.environ, "LC_ALL": "C"},
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        return {
            "status": None,
            "evidence": "",
            "error": str(error)
        }
    evidence = result.stdout
    if result.returncode != 0:
        error = result.stderr.strip() or f"ufw exited with return code {result.returncode}"
        return {
            "status": None,
            "evidence": evidence,
            "error": error
        }

    status_line = evidence.partition("\n")[0].strip()
    if status_line == "Status: active":
        return {
            "status": "active",
            "evidence": evidence,
            "error": None
        }
    if status_line == "Status: inactive":
        return {
            "status": "inactive",
            "evidence": evidence,
            "error": None
        }
    return {
        "status": None,
        "evidence": evidence,
        "error": f"Unexpected ufw status output: {status_line}"
    }

def main():
    parser = argparse.ArgumentParser(description="Check computer readiness and generate JSON report.")
    parser.add_argument("--path", default=".", help="Path to check disk space")
    parser.add_argument("--minimum-free-gib", type=non_negative_finite_gib, default=20, help="Minimum free disk space required in GiB")
    parser.add_argument(
        "--output", default="report.json", help="Output JSON report file name (default: report.json)"
    )
    args = parser.parse_args()

    print("SecureRefurb - System Information")
    print("Operating System:", platform.system())
    print("Processor architecture:", platform.machine())
    print("Python version:", platform.python_version())
    print("Python executable:", sys.executable)

    disk_result = check_disk_space(
        path=args.path,
        minimum_free_gib=args.minimum_free_gib
    )

    print(f"\nMinimum free disk space required: {disk_result['minimum_free_gib']} GiB")

    if disk_result["passed"] is None:
        print("Disk space check: UNABLE TO DETERMINE")
        print("Reason:", disk_result["error"])
    else:
        print(f"Free disk space: {disk_result['free_gib']:.1f} GiB")
        
        if disk_result["passed"]:
            print("Disk space check passed.")
        else:
            print("Disk space check failed. Please free up some space.")

    memory_result = check_memory_capacity()
    report = {
        "operating_system": platform.system(),
        "processor_architecture": platform.machine(),
        "python_version": platform.python_version(),
        "disk_space": disk_result,
        "memory_result": memory_result,
        "firewall_status": check_firewall_status()
    }

    try:
        with open(args.output, "w", encoding="utf-8") as report_file:
            json.dump(report, report_file, indent=4)

    except OSError as error:
        print(f"Unable to save report to {args.output}: {error}", file=sys.stderr)
        return 1

    print(f"Report generated and saved successfully to {args.output}")
    return 0

if __name__ == "__main__":
    sys.exit(main())