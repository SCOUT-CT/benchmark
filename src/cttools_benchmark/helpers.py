import os
import sys

import json5

def read_json_file(path: str):
    with open(path) as f:
        content = json5.load(f)
    return content

def write_to_json_file(content: list|dict, path_parts: tuple[str,...]):
    dst = os.path.join(*path_parts)
    with open(dst, 'w') as f:
        json5.dump(content, f, indent=2, trailing_commas=False, quote_keys=True)
    print(f"Wrote : {dst}", file=sys.stderr)

def write_to_file(content: str, path: tuple[str,...] | str):
    if isinstance(path, tuple):
        dst = os.path.join(*path)
    else:
        dst = path
    with open(dst, 'w') as f:
        f.write(content)
    print(f"Wrote : {dst}", file=sys.stderr)