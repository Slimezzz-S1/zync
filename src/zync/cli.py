from dataclasses import dataclass
import os
from pathlib import Path
import subprocess
import asyncio

ROOT_FP = Path(__file__).parent.parent.parent

@dataclass
class CmdResult:
    returncode: int
    stdout: str
    stderr: str

@dataclass
class File:
    name : str
    path : Path | str
    bytes_amount : int

def run_cmd(args: list[str], timeout: float | None = None, check: bool = False) -> CmdResult:
    r = subprocess.run(args, capture_output=True, text=True, timeout=timeout, check=check)
    return CmdResult(r.returncode, r.stdout, r.stderr)


async def run_cmd_async(args: list[str], timeout: float | None = None, check: bool = False) -> CmdResult:
    proc = await asyncio.create_subprocess_exec(
        *args,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    try:
        out, err = await asyncio.wait_for(proc.communicate(), timeout)
    except asyncio.TimeoutError:
        proc.kill()
        await proc.wait()
        raise
    
    returncode = await proc.wait()
    result = CmdResult(returncode, out.decode(), err.decode())

    if check and returncode != 0:
        raise subprocess.CalledProcessError(returncode, args, result.stdout, result.stderr)

    return result

def check_fp_raise(filepath : Path | str) -> None:
    if not os.path.exists(filepath):
        raise FileNotFoundError

    return None

def main() -> int:
    source : Path = Path("/source")
    dest : Path = Path("/")

    check_fp_raise(source)
    check_fp_raise(dest)

    print("\n".join([
        f"source\t: {source}",
        f"dest\t:{dest}"
    ]))

    print(f"root : {ROOT_FP}")
    with os.scandir(source) as it:
        dirs = [e.name for e in it if e.is_dir(follow_symlinks = True)]

    files = [Path(p) for p in Path("/source").rglob("*") if p.is_file()]

    print(dirs)
    print(files)
    return 0