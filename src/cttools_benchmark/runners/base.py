from abc import ABC, abstractmethod
from glob import glob
import os
import logging
import pathlib
import sys
import shutil

import docker
from docker.errors import ContainerError, APIError
from tqdm import tqdm

from .config import RunnerConfig, StageConfig, DockerVolumeConfig
from ..common_config import CommonConfig

logger = logging.getLogger(CommonConfig().logging.LOGGER_NAME)


class RunnerBase(ABC):

    def __init__(self, cfg: RunnerConfig, tool: str, tool_dir: str) -> None:
        self.cfg = cfg
        self.docker_client = docker.from_env()
        self.tool = tool
        self.tool_dir = tool_dir
        self.targets = []

    @abstractmethod
    def collect_results(self, dest: str, target_name: str):
        """
        TODO: docstring
        """
        ...

    def collect_target(self, dest: str, target_name: str):
        target_path = os.path.join(self.tool_dir, str(self.cfg.build.output_dir), target_name)
        if not pathlib.Path(target_path).exists():
            logger.warning(f"File {target_path} does not exists.")
        else:
            shutil.copy2(target_path, dest)
    
    def build(self, dkr_img_id: str, output_dir: str | pathlib.Path):
        """
        TODO: docstring
        """

        config = self.cfg.build

        v_mount_strs = self._format_v_mnt_arg(config.docker.volumes)
        logger.debug(v_mount_strs)
        logger.debug(f"CWD : {os.getcwd()}")
        libs_dir = CommonConfig().container_libs_dir

        try:
            cont = self.docker_client.containers.run(
                dkr_img_id,
                command=f"{config.cmd}",
                volumes=v_mount_strs,
                working_dir=config.docker.working_dir,
                stderr=True,
                stdout=True,
                environment= [f"LIB_PATH_BASE={libs_dir}"]
            )
            self._save_output(output=cont.decode(), path=output_dir)
        except ContainerError as exc:
            self._save_output(output=exc.container.logs().decode(),path=output_dir)
            logger.error(f"{exc}")
            print("A container error occured.", file=sys.stderr)
            raise Exception("Error while running the build command inside the container.")
        except APIError as exc:
            print("A Docker API error occured.", file=sys.stderr)
            logger.error(f"{exc}")
            raise Exception("Cannot run the build command inside the container.")
        

    def setup(self, dkr_img_id: str, output_dir: str | pathlib.Path):
        """
        TODO: docstring
        """
        config = self.cfg.setup

        if config is None:
            logger.info("No setup phase defined for this runner.")
            return

        v_mount_strs = self._format_v_mnt_arg(config.docker.volumes)
        logger.debug(v_mount_strs)
        logger.debug(f"CWD : {os.getcwd()}")
        try:
            cont = self.docker_client.containers.run(
                dkr_img_id,
                command=f"{config.cmd}",
                volumes=v_mount_strs,
                working_dir=config.docker.working_dir,
                stderr=True,
                stdout=True,
            )
            self._save_output(output=cont.decode(), path=output_dir)
        except ContainerError as exc:
            self._save_output(output=exc.container.logs().decode(),path=output_dir)
            logger.error(f"{exc}")
            raise Exception("Error while running the setup command inside the container.")
        except APIError as exc:
            print("A Docker API error occured.", file=sys.stderr)
            logger.error(f"{exc}")
            raise Exception("Cannot run the setup command inside the container.")
            
    def run(self, dkr_img_id: str, results_path: str):
        config = self.cfg.run

        rp = os.path.join(results_path, self.tool)
        os.mkdir(rp)

        logger.debug(f"created {rp} directory.")
        v_mount_strs = self._format_v_mnt_arg(config.docker.volumes)
        logger.debug(v_mount_strs)

        cont_err_cnt = 0
        for target in tqdm(self.targets, desc="Running targets in Docker"):
            t_n = pathlib.Path(target).name
            t_rp = os.path.join(rp, t_n)
            os.mkdir(t_rp)
            logger.debug(f"created {t_rp} directory.")
            try:
                cont = self.docker_client.containers.run(
                    dkr_img_id,
                    command=f"{config.cmd} {target}",
                    volumes=v_mount_strs,
                    working_dir=config.docker.working_dir,
                    stderr=True,
                    stdout=True,
                )
                self._save_output(output=cont.decode(), path=t_rp)
                self.collect_results(t_rp, t_n)
                self.collect_target(t_rp, t_n)
            except ContainerError as exc:
                cont = exc.container
                self._save_output(output=cont.logs().decode(), path=t_rp)
                logger.error(f"{exc.command}")
                print(f"ContainerError with target {target}", file=sys.stderr)
                cont_err_cnt += 1
        if cont_err_cnt > 0:
            logger.warning("Errors occured in at least 1 container.")

    def add_targets(self, pattern: str) -> None:
        """_summary_

        Args:
            pattern (str): _description_
        """
        targets_path = os.path.join(self.tool_dir, self.cfg.targets.build_dir)
        
        if not pathlib.Path(targets_path).exists():
            raise FileNotFoundError(f"{targets_path} does not exist.")

        files = glob(os.path.join(self.tool_dir, self.cfg.targets.build_dir, pattern))
        files = [os.path.join(self.cfg.targets.build_dir, pathlib.Path(f).name) for f in files]
        self.targets += list(filter(lambda x: "." not in x, files))

    @property
    def build_image(self) -> tuple[str, str, str]:
        """_summary_"""
        return self._dkr_img("build","")

    @property
    def setup_image(self) -> tuple[str, str, str]:
        """_summary_"""
        return self._dkr_img("setup")

    @property
    def run_image(self) -> tuple[str, str, str]:
        """_summary_"""
        return self._dkr_img("run")

    def _dkr_img(self, attr: str, base_dir: str | None = None) -> tuple[str, str, str]:
        config: StageConfig = getattr(self.cfg, attr, None)  # type: ignore
        if config is None:
            raise ValueError("Unkown attribute.")
        if base_dir is None:
            _base_dir = self.tool_dir
        else:
            _base_dir = base_dir
        return (
            os.path.join(_base_dir, config.docker.build_ctx),
            config.docker.image,
            config.docker.dockerfile,
        )

    @staticmethod
    def _format_v_mnt_arg(v_conf: list[DockerVolumeConfig]) -> list[str]:
        v_mount_strs = []
        for v in v_conf:
            vsrc_path = pathlib.Path(v.src).absolute()
            v_mount_strs.append(f"{vsrc_path}/:{v.dst}")
        return v_mount_strs
    
    @staticmethod
    def _save_output(output: str, path: str|pathlib.Path, name: str = "output.txt"):
        dest = os.path.join(path, name)
        with open(dest, "w") as f:
            f.write(output)
        logger.info(f"Output saved : {dest}")