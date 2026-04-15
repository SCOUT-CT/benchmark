import re
from typing import List

class BinsecTerminalOutputParser:

    address_regex = re.compile(r"0x([0-9a-fx]+)")
    status_regex = re.compile(r"(insecure|secure|unknown) \(([0-9.]+)\)")
    line_re = re.compile(r"^\[(checkct|sse):(\w*)\](.*)$")
    prg_status_re = re.compile(r"^(\[checkct:result\])\s(Program\sstatus\sis)\s:\s(\w*)\s(\(\d{1,5}\.\d{1,5}\))$")

    def __init__(self) -> None:
        self.stderr_lines: List[str] = []
        self.stdout_lines: List[str] = []


    def load_output_files(self, stdout: List[str] | None = None, stderr: List[str] | None = None):
        if stderr is not None:
            self.stderr_lines = stderr
        if stdout is not None:
            self.stdout_lines = stdout

    def extract_program_status(self) -> str | None:
        for line in self.stdout_lines:
            m = self.prg_status_re.match(line)
            if m is not None:
                status = m.groups()[2]
                if status == "insecure":
                    status = "unknown"
                return status
        return None

    def extract_line_infos(self, line) -> dict | None:
        re_match = self.line_re.match(line)
        if re_match is not None:
            groups = re_match.groups()
            return {"module": groups[0], "level": groups[1], "message": groups[2]}
        else:
            return None

    def parse_terminal_output(self, output_lines: list[str]) -> dict:

        error_lines = []
        info_lines = []
        warn_lines = []
        unknown_lines = []
        results_lines = []

        n = len(output_lines)
        if n == 0:
            return {
            "error": error_lines,
            "info": info_lines,
            "warning": warn_lines,
            "result": results_lines
        }
        i = 0
        while i < n:
            line = output_lines[i]
            parsed_line = self.extract_line_infos(line)
            if parsed_line:
                match parsed_line["level"]:
                    case "info":
                        msg_lines = []
                        msg_lines.append(parsed_line['message'])
                        while i < n - 2:
                            l_plus1 = self.extract_line_infos(output_lines[i + 1])
                            if l_plus1 is None:
                                msg_lines.append(output_lines[i + 1])
                                i += 1
                            else:
                                break
                        info_lines.append(
                            {"module": parsed_line["module"], "level": parsed_line["level"], "message": msg_lines}
                        )
                    case "warning":
                        warn_lines.append(parsed_line)
                    case "error":
                        error_lines.append(parsed_line)
                    case "result":
                        results_lines.append(parsed_line)
                    case _:
                        unknown_lines.append(parsed_line)
            i += 1

        return {
            "error": error_lines,
            "info": info_lines,
            "warning": warn_lines,
            "result": results_lines
        }

def _parse_line(line: str):
    """
    Parse a line of the form:
    [checkct:result] Instruction 0x080497b8 has control flow leak (0.014s)
    [checkct:result] Instruction 0x080497b9 has memory leak (0.019s)
    """

    address_regex = r"0x([0-9a-fx]+)"

    matches = re.search(address_regex, line)

    if matches is None or len(matches.groups()) != 1:
        return None

    instr_addr = matches.groups()[0]

    if "control flow leak" in line:
        leak_type = "control flow leak"
    elif "memory access leak" in line:
        leak_type = "memory access leak"
    else:
        leak_type = "unknown leak type"
    return (instr_addr, leak_type)
