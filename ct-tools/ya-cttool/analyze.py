import argparse
import os
from pathlib import Path
import subprocess
import resource
from subprocess import CalledProcessError
import shutil
import sys
import json

CONFIG_PATH = "config"
BUILD_DIR = "build"
RESULTS_DIR = "results"


def printe(content):
    print(content, file=sys.stderr)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("target", type=Path, help="The binary to analyze.")

    args = parser.parse_args()
    target = Path(args.target).name
    config_path = os.path.join(CONFIG_PATH, f"{target}.yaml")
    bin_path = os.path.join(BUILD_DIR, target)
    if not Path(config_path).exists():
        printe(f"[ERROR] {config_path} do not exist.")
        exit(1)
    if not Path(bin_path).exists():
        printe(f"[ERROR] {bin_path} do not exist.")
        exit(1)
    yactt_path = shutil.which("ya-cttool")
    if yactt_path is None:
        printe("[ERROR] binsec is not installed.")
        exit(1)

    if Path(RESULTS_DIR).exists():
        shutil.rmtree(RESULTS_DIR)
    os.mkdir(RESULTS_DIR)

    printe(f"Analyzing {args.target}...")
    printe(f"bin_path: {bin_path}")
    printe(f"config_path: {config_path}")
    target_res_dir = os.path.join(RESULTS_DIR, target)
    os.makedirs(target_res_dir, exist_ok=True)
    command = [yactt_path, "full", "--config", config_path, "--target", bin_path]
    command_str = " ".join(command)
    try:
        process = subprocess.run(command, capture_output=True, check=True)
    except CalledProcessError as exc:
        printe(exc.stderr.decode())
        printe(exc.stdout.decode())
        printe(f"CWD: {os.getcwd()}")
        exit(1)
    except Exception as exc:
        printe(type(exc))
        printe(exc)
        printe(f"CWD: {os.getcwd()}")
        exit(1)
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    max_rss = usage.ru_maxrss
    elapsed_time = usage.ru_stime + usage.ru_utime
    if process.returncode != 0:
        printe("ya-cttool returned with a non 0 exit code.")
        exit(1)
    printe(f"Analyzed of {target} ended without error.")
    stdout = process.stdout.decode()
    stderr = process.stderr.decode()
    with open(os.path.join(target_res_dir, "stdout.txt"), "w") as f:
        f.write(stdout)
    with open(os.path.join(target_res_dir, "stderr.txt"), "w") as f:
        f.write(stderr)
    with open(os.path.join(target_res_dir, "run_stats.json"), "w") as f:
        json.dump(
            {"max_rss": max_rss, "elapsed_time": elapsed_time, "command": command_str},
            f,
        )
    printe(f"Results saved for {target}.")


if __name__ == "__main__":
    main()
