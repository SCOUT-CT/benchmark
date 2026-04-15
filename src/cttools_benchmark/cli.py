import os
import datetime
import math
import sys
import logging
from pathlib import Path
from typing import NoReturn
from typing_extensions import Annotated, Optional
import subprocess
import shutil

from confz import FileSource
from confz.exceptions import FileException
from docker.errors import APIError as DockerAPIError
from pydantic import ValidationError
import typer

from .app_config import AppConfig, LatexConfig
from .common_config import CommonConfig, EnvConfig
from .helpers import write_to_json_file, write_to_file
from .output_modules.registry import create_parser
from .output_modules import (
    LatexExporter,
    ResultsParserBase,
    LatexMultiExporter,
)
from .output_modules.models import Benchmark
from .runners import create_runner
from .docker import build_image
from .log import configure_logger_from_config, set_log_file
from .locator import SourceCodeFilesManager
from .accuracy import Evaluator, ComparisonResultSchema, ComparisonResult

logger = logging.getLogger(CommonConfig().logging.LOGGER_NAME)

app = typer.Typer()

configs: list[AppConfig] = []

latex_config: LatexConfig | None = None

main_output_path = None

tools_output_paths = {}


def printe(content):
    typer.echo(content, file=sys.stderr)


def exit_failed(msg: str = "ERROR : Stage failed.") -> NoReturn:
    printe(msg)
    raise typer.Exit(code=1)


def setup_main_output_folder(
    prefix: str, suffix: str | None = None, replace=False
) -> str:
    global main_output_path
    if main_output_path is not None:
        return main_output_path
    if suffix is None:
        now = datetime.datetime.now().timestamp()
        results_folder = f"{prefix}_{math.trunc(now)}"
    else:
        results_folder = f"{prefix}_{suffix}"
    _main_output_path = os.path.join("results", results_folder)
    os.makedirs(_main_output_path, exist_ok=replace)
    main_output_path = _main_output_path
    return main_output_path


def setup_tool_output_folder(tool: str):
    global main_output_path
    global tools_output_paths
    if main_output_path is None:
        exit_failed("Main output path does not exist")
    dst = os.path.join(main_output_path, tool)
    os.makedirs(os.path.join(main_output_path, tool), exist_ok=True)
    tools_output_paths[tool] = dst


@app.callback()
def main(
    cfgs: Annotated[
        list[str], typer.Option("--config-file", "-c", help="Path to config file")
    ],
    ctx: typer.Context,
):
    """
    Main entrypoint for the CLI.
    Runs before any subcommand.
    """
    global configs

    if ctx.invoked_subcommand == "build-latex":
        global latex_config
        latex_config = LatexConfig(config_sources=[FileSource(file=cfgs[0])])
        return

    try:
        for cfg in cfgs:
            configs.append(AppConfig(config_sources=[FileSource(file=cfg)]))
        cmnc = CommonConfig()
    except ValidationError as exc:
        logger.error("ERROR : Invalid configuration.")
        logger.error(exc)
        exit_failed()
    except FileException as exc:
        logger.error("ERROR : Configuration file not found.")
        logger.error(exc)
        exit_failed()

    try:
        EnvConfig()
    except ValidationError as exc:
        printe("ERROR : export the proper env vars before running.")
        exit_failed(str(exc))

    configure_logger_from_config(config=cmnc.logging)

    match ctx.invoked_subcommand:
        case None:
            pass
        case "export":
            pass
        case _:
            of = setup_main_output_folder(ctx.invoked_subcommand)
            set_log_file(os.path.join(of, "logs.json"), cmnc.logging.file_level)
            logger.info(f"{cmnc.logging.file_level} logging set.")
            printe(f"Main output folder : {of}")


@app.command()
def build(
    clean: Annotated[
        bool,
        typer.Option(
            "--clean-libs", help="Clean the libs builds before running the stage."
        ),
    ] = False,
):
    global configs
    if clean:
        try:
            subprocess.run(["./bench-libs/build.sh", "clean"])
        except Exception as e:
            printe("Failed to clean libs. Continuing ...")
            logger.debug(e)
    for conf in configs:
        printe(f"\nRunning for tool : {conf.tool}")
        build_one(conf)


def build_one(appConfig: AppConfig):
    """_summary_

    Returns:
        _type_: _description_
    """

    try:
        runner = create_runner(appConfig.runner, appConfig.tool, appConfig.tool_dir)
    except ValueError as exs:
        logger.error(exs)
        printe(f"ERROR : no runner found for {appConfig.tool}")
        exit_failed()

    try:
        printe("Building or retrieving the Docker image...")
        img_id = build_image(*runner.build_image)
        printe(f"Using Docker image : {img_id}")
    except DockerAPIError as exc:
        printe("DockerAPIError : Cannont build image.")
        logger.error(exc.explanation)
        logger.debug(os.getcwd())
        exit_failed()

    output_dir = setup_main_output_folder("build")

    try:
        runner.build(img_id, output_dir)
    except Exception as exs:
        logger.error(exs)
        exit_failed()

    printe(f"Build stage finished with success for {appConfig.tool}.")


@app.command()
def setup():
    global configs
    for conf in configs:
        printe(f"\nRunning for tool : {conf.tool}")
        setup_one(conf)


def setup_one(appConfig: AppConfig):
    if appConfig.runner.setup is None:
        printe("No setup config.")
        return

    try:
        runner = create_runner(appConfig.runner, appConfig.tool, appConfig.tool_dir)
    except ValueError as exs:
        logger.error(exs)
        printe(f"ERROR : no runner found for {appConfig.tool}")
        exit_failed()

    try:
        printe("Building or retrieving the Docker image...")
        img_id = build_image(*runner.setup_image)
    except DockerAPIError as exc:
        printe("DockerAPIError : Cannont build image.")
        logger.error(exc.explanation)
        logger.debug(os.getcwd())
        exit_failed()

    output_dir = setup_main_output_folder("setup")

    try:
        runner.setup(img_id, output_dir)
    except Exception as exs:
        logger.error(exs)
        exit_failed()

    printe(f"Setup stage finished with success for {appConfig.tool}.")


@app.command()
def run(
    tgt: Annotated[
        Optional[str],
        typer.Option(
            "--targets", help="Path to the file containing the targets's name"
        ),
    ] = None,
):
    global configs
    for conf in configs:
        printe(f"\nRunning for tool : {conf.tool}")
        run_one(conf)


def run_one(appConfig: AppConfig):
    try:
        runner = create_runner(appConfig.runner, appConfig.tool, appConfig.tool_dir)
    except ValueError as exc:
        printe(exc)
        exit_failed()

    try:
        printe("Building or retrieving the Docker image...")
        run_img_id = build_image(*runner.run_image)
        print(f"Using image {run_img_id}")
    except DockerAPIError as exc:
        printe("DockerAPIError : Cannont build image.")
        logger.error(exc.explanation)
        logger.debug(os.getcwd())
        exit_failed()

    results_path = setup_main_output_folder("run")

    try:
        for pattern in CommonConfig().targets:
            runner.add_targets(pattern)
        runner.run(run_img_id, results_path)
    except Exception as exc:
        logger.error(exc)
        exit_failed()

    printe(f"Run stage finished with success for {appConfig.tool}.")


@app.command()
def export(
    path: Annotated[
        str,
        typer.Option(
            "--path",
            "-p",
            help="Path to the folder containing the results of all runners.",
        ),
    ],
):
    global configs
    global main_output_path
    _path = Path(path)
    setup_main_output_folder(_path.parts[-1], "export", replace=True)
    SourceCodeFilesManager().find_available_source_files(CommonConfig().libs_dir)
    export_many(configs, path, main_output_path)


def export_many(configs: list[AppConfig], res_fldr, main_out):
    global tools_output_paths

    parsers: dict[str, ResultsParserBase] = {}
    formated_names: dict[str, str] = {}
    try:
        for c in configs:
            parsers[c.tool] = create_parser(c)
            formated_names[c.tool] = c.tool_name_formated
            setup_tool_output_folder(c.tool)
    except ValueError as exc:
        printe(exc)
        exit_failed()

    lx_out = os.path.join(main_out, "latex")
    if Path(lx_out).exists():
        shutil.rmtree(lx_out)
    os.mkdir(lx_out)
    lx_out_tab = os.path.join(lx_out, "tables")
    os.mkdir(lx_out_tab)

    bench_lst: dict[str, list[Benchmark]] = {}
    run_stats: dict[str, dict] = {}
    lx_tabs = []
    evaluator = Evaluator(CommonConfig().truth_src)
    for tool, parser in parsers.items():
        tool_name_formated = formated_names[tool]
        parser.load(res_fldr)
        bench_lst[tool] = parser.benchmarks
        run_stats[tool] = parser.run_stats
        dict_files_tuples = parser.find_files(res_fldr)
        out_path = tools_output_paths[tool]
        write_to_json_file(dict_files_tuples, (out_path, "files.json"))
        write_to_json_file(parser.formated_results, (out_path, "export.json"))
        write_to_json_file(parser.run_stats, (out_path, "run_stats.json"))

        lx_exporter = LatexExporter(parser.benchmarks, parser.run_stats)
        summary_table = lx_exporter.render_summary_table(
            benchmarks=parser.benchmarks,
            gt_analysis_statuses=evaluator.gt_analysis_statuses,
            caption=f"{tool_name_formated} : Summary of the results with performance indicators.",
            label=f"{tool}-res-summ",
        )
        lx_tabs.append((summary_table, f"{tool}-summary-table.tex"))

        detailed_table = lx_exporter.render_detailed_table(
            caption=f"{tool_name_formated} : Detailed results.",
            label=f"{tool}-res-detailed",
        )
        lx_tabs.append((detailed_table, f"{tool}-detailed-table.tex"))

    evaluator = Evaluator(CommonConfig().truth_src)

    lxmulti_exporter = LatexMultiExporter(
        bech_sets=bench_lst,
        run_stats=run_stats,
        tools_names=formated_names,
        bench_true_vuln_nb=evaluator.true_vuln_nb_all(),
        bench_true_analyses_statuses=evaluator.true_analyses_statuses(),
    )
    perf_comp_tab = lxmulti_exporter.render_perf_comp_table()
    lx_tabs.append((perf_comp_tab, "perf-comp-table.tex"))
    compv2_tab = lxmulti_exporter.render_compv2_table()
    lx_tabs.append((compv2_tab, "comparisonv2.tex"))

    tools_eval: dict[str, list[ComparisonResult]] = dict()
    for tool, parser in parsers.items():
        parser.load(res_fldr)

        lx_exporter = LatexExporter(None)
        evaluations: list[ComparisonResult] = []
        for benchmark in parser.benchmarks:
            evaluation = evaluator.compare(benchmark)
            if evaluation is not None:
                evaluations.append(evaluation)

        tools_eval[formated_names[tool]] = evaluations

        table = lx_exporter.render_evaluation_table(
            evaluations,
            caption=f"{formated_names[tool]}: Accuracy of the findings.",
            label=f"{tool}-evaluation",
        )
        lx_tabs.append((table, f"{tool}-evaluation-table.tex"))

        _dump: dict = ComparisonResultSchema.dump(evaluations, many=True)  # type: ignore
        write_to_json_file(_dump, (main_out, f"{tool}-evaluation.json"))

    lx_exporter = LatexExporter()

    t_eval_comp = lx_exporter.render_eval_comp_table(evaluations=tools_eval)
    lx_tabs.append((t_eval_comp, "evaluation-comparison.tex"))

    for t in lx_tabs:
        write_to_file(t[0], (lx_out_tab, t[1]))

    t_files = [t[1] for t in lx_tabs]
    report_page = lx_exporter.render_tables_main_page(t_files, "tables")
    write_to_file(report_page, (lx_out, "report.tex"))
    write_to_file(lx_exporter.render_definitions(), (lx_out, "definitions.tex"))


@app.command()
def build_latex(
    path: Annotated[
        str,
        typer.Option(
            "--path",
            "-p",
            help="Path to the folder containing the results of all runners.",
        ),
    ],
):
    import docker
    from docker.errors import ContainerError, APIError
    import subprocess

    global latex_config
    lx_conf: LatexConfig = latex_config  # type: ignore
    print("build-latex invokation")

    d = lx_conf.docker
    try:
        printe("Building or retrieving the Docker image...")
        img_id = build_image(d.build_ctx, d.image, d.dockerfile)
        printe(f"Using Docker image : {img_id}")
    except DockerAPIError as exc:
        printe("DockerAPIError : Cannont build image.")
        logger.error(exc.explanation)
        logger.debug(os.getcwd())
        exit_failed()

    dkc = docker.from_env()

    v_mount_strs = []
    vsrc = Path(os.path.join(path, "latex")).absolute()
    for v in d.volumes:
        v_mount_strs.append(f"{vsrc}/:{v.dst}")
    printe(v_mount_strs[0])
    try:
        _ = dkc.containers.run(
            img_id,
            # command="xelatex report.tex",
            command="xelatex report.tex",
            volumes=v_mount_strs,
            working_dir=d.working_dir,
            stderr=True,
            stdout=True,
        )
    except ContainerError as exc:
        logger.error(f"{exc}")
        exit_failed("Error while running the command inside the container.")
    except APIError as exc:
        printe("A Docker API error occured.")
        logger.error(f"{exc}")
        exit_failed("Cannot run the command inside the container.")
    report_file = Path(os.path.join(vsrc, "report.pdf"))
    if report_file.exists():
        # exts = [".out", ".aux"]
        printe(f"Report created : {report_file}")
        subprocess.run(["open", str(report_file)])
