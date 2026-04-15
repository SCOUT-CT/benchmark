# The content of this file is mostly copy-pasted from https://github.com/eliben/pyelftools/blob/main/examples/dwarf_decode_address.py

import fnmatch
import os
import pathlib
from glob import glob
import logging
from typing_extensions import Self


logger = logging.getLogger(os.path.relpath("cttbench"))


class SourceCodeFilesManager:
    """ """

    _instance = None
    _available_files = {}

    def __new__(cls) -> Self:
        if cls._instance is None:
            cls._instance = super(SourceCodeFilesManager, cls).__new__(cls)
        return cls._instance

    def __init__(self) -> None:
        if hasattr(self, "_initialized") and self._initialized:
            return
        self.loaded_files: dict[str, list[str]] = {}
        self._initialized = True

    def find_available_source_files(self, dir: str):
        ls = glob(f"{dir}/**/*.c", recursive=True)
        c_files = fnmatch.filter(ls, "*.c")
        for file in c_files:
            n = pathlib.Path(file).name
            self._available_files[n] = file
        logger.info(f"Found {len(self._available_files)} C source files.")

    def load_file(self, file_path: pathlib.Path):
        try:
            with open(file_path) as f:
                lines = f.readlines()
        except FileNotFoundError as e:
            logger.warning(e)
            lines = []
        self.loaded_files[file_path.name] = lines

    def get_file_lines(
        self, file_path: pathlib.Path, start, end
    ) -> list[tuple[int, str]]:
        out = []
        file = self.loaded_files.get(file_path.name)
        a_file = self._available_files.get(file_path.name)
        if file is None:
            if a_file is not None:
                self.load_file(pathlib.Path(a_file))
            else:
                self.load_file(file_path)
            file = self.loaded_files[file_path.name]
        for line_number, line in enumerate(file, 1):
            if start <= line_number <= end:
                out.append((line_number, line))
        return out
        
    @classmethod
    def delete_instance(cls):
        cls._instance = None


