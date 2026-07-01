import argparse
import json
import os
import resource
import shutil
import subprocess
import sys
from pathlib import Path

from confz import BaseConfig, FileSource
from pydantic import ValidationError

CONFIG_PATH = "config"
BUILD_DIR = "build"
RESULTS_DIR = "results"


class Config(BaseConfig):
    checkct_stats_file: str
    sse_depth: int
    sse_script: str


class CommonConfig(BaseConfig):
    sse_timeout: int

    CONFIG_SOURCES = FileSource(file="config/common.yaml")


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
    binsec_path = shutil.which("binsec")
    make_coredump_path = shutil.which("coredump.sh")
    if binsec_path is None or make_coredump_path is None:
        printe("[ERROR] binsec or coredump.sh not installed.")
        exit(1)

    try:
        config = Config(config_sources=FileSource(file=config_path))
        CommonConfig()
    except ValidationError as exc:
        printe(exc)
        exit(1)

    if Path(RESULTS_DIR).exists():
        shutil.rmtree(RESULTS_DIR)
    os.mkdir(RESULTS_DIR)

    printe(f"Analyzing {args.target}...")
    target_res_dir = os.path.join(RESULTS_DIR, target)
    os.makedirs(target_res_dir, exist_ok=True)

    printe(f"Generating coredump for {args.target}...")
    coredump_path = os.path.join(target_res_dir, os.path.basename(bin_path) + ".core")
    process = subprocess.run(
        [make_coredump_path, coredump_path, bin_path], capture_output=True
    )
    if process.returncode != 0:
        printe("make_coredump.sh returned with a non 0 exit code.")
        exit(1)

    command = [
        binsec_path,
        "-sse",
        "-checkct",
        "-checkct-stats-file",
        os.path.join(target_res_dir, config.checkct_stats_file),
        "-sse-depth",
        str(config.sse_depth),
        "-sse-script",
        os.path.join(CONFIG_PATH, config.sse_script),
        "-sse-timeout",
        str(CommonConfig().sse_timeout),
        "-sse-jump-enum",
        "3",
        "-fml-solver-timeout",
        "30",
        coredump_path,
    ]
    command_str = " ".join(command)
    process = subprocess.run(
        command,
        capture_output=True,
        check=True,
    )
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    max_rss = usage.ru_maxrss
    elapsed_time = usage.ru_stime + usage.ru_utime
    if process.returncode != 0:
        printe("binsec returned with a non 0 exit code.")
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
