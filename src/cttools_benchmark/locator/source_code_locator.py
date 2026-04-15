from pathlib import Path
from elftools.elf.elffile import ELFFile
from elftools.dwarf.descriptions import describe_form_class
from elftools.dwarf.lineprogram import LineProgram, LineProgramEntry
from elftools.dwarf.dwarfinfo import DWARFInfo
from elftools.dwarf.compileunit import CompileUnit
from elftools.dwarf.die import DIE

from ..output_modules.models import Source

import logging

logger = logging.getLogger(__name__)


class SourceCodeLocator:

    def __init__(self) -> None:
        self._elffiles: dict[str, ELFFile] = {}
        self._dwarfs: dict[str, DWARFInfo | None] = {}

    def add_binary(self, bin_path: str) -> None:
        """Load an ELF binary and cache its DWARF info by key."""
        key = Path(bin_path).name

        if key in self._elffiles:
            return  # already cached
        

        with open(bin_path, "rb") as f:
            elffile = ELFFile(f)
            self._elffiles[key] = elffile
            if elffile.has_dwarf_info():
                self._dwarfs[key] = elffile.get_dwarf_info()
            else:
                logger.warning(f"{bin_path} does not contain debug infos.")
                self._dwarfs[key] = None

    def find_location_in_source_code(
        self, key: str, address: int
    ) -> tuple[str | None, str | None, str | None, int | None]:
        """Find function name, file, and line for an address in a given binary."""
        dwarf_info = self._dwarfs.get(key)

        if dwarf_info is None:
            return None, None, None, None

        funcname = self._decode_func_name(dwarf_info, address)
        fp, file, line = self._decode_file_line(dwarf_info, address)
        if file is not None:
            file = file.decode("utf-8")
        if isinstance(funcname, (bytes, bytearray)):
            funcname = funcname.decode()
        return fp, funcname, file, line
    
    def get_source(self, key: str, address: int) -> Source | None:
        fp, funcname, file, line = self.find_location_in_source_code(key, address)
        if fp is not None and funcname is not None and file is not None and line is not None:
            return Source(
                file=file,
                line=line,
                fullpath=fp,
                funcname=funcname
            )
        else:
            return None

    def _decode_func_name(self, dwarf_info: DWARFInfo, address: int) -> str | None:
        for CU in dwarf_info.iter_CUs():
            for die in CU.iter_DIEs():
                _die: DIE = die
                if (
                    _die.tag == "DW_TAG_subprogram"
                    and _die.attributes.get("DW_AT_low_pc") is not None
                ):
                    lowpc = _die.attributes["DW_AT_low_pc"].value
                    if _die.attributes.get("DW_AT_high_pc") is None:
                        continue
                    highpc_attr = _die.attributes["DW_AT_high_pc"]
                    highpc_attr_class = describe_form_class(highpc_attr.form)
                    if highpc_attr_class == "address":
                        highpc = highpc_attr.value
                    elif highpc_attr_class == "constant":
                        highpc = lowpc + highpc_attr.value
                    else:
                        logger.error(
                            f"Error: invalid DW_AT_high_pc class: {highpc_attr_class}"
                        )
                        continue

                    if lowpc <= address < highpc:
                        if _die.attributes.get("DW_AT_name") is not None:
                            return _die.attributes["DW_AT_name"].value
        return None

    def _decode_file_line(self, dwarf_info: DWARFInfo, address: int) -> tuple[str | None, bytes | None, int | None]:
        for CU in dwarf_info.iter_CUs():
            _CU: CompileUnit = CU
            lineprog: LineProgram | None = dwarf_info.line_program_for_CU(_CU)
            if lineprog is None:
                continue
            delta = 1 if lineprog.header.version < 5 else 0
            prevstate = None
            for entry in lineprog.get_entries():
                _entry: LineProgramEntry = entry
                if _entry.state is None:
                    continue
                if prevstate and prevstate.address <= address < _entry.state.address:
                    filename = lineprog["file_entry"][prevstate.file - delta].name
                    line = prevstate.line
                    fp = _CU.get_top_DIE().get_full_path()
                    return fp, filename, line
                if _entry.state.end_sequence:
                    prevstate = None
                else:
                    prevstate = _entry.state
        return None, None, None
