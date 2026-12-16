import re
import shutil
import subprocess
import sys
import os
from pathlib import Path
from typing import Dict, Optional, Tuple

try:
    import msvcrt
except ImportError:
    msvcrt = None

BASE_DIR = Path(__file__).resolve().parent

OPTIONS: Dict[str, Tuple[str, str, str]] = {
    "1": ("PySimpleGUI (pythonw.exe)", "pythonw", "scrcpy_launcher_PySimpleGUI.py"),
    "2": ("FreeSimpleGUI (pythonw.exe)", "pythonw", "scrcpy_launcher_FreeSimpleGUI.py"),
    "3": ("PySimpleGUI (Start-Process)", "powershell", "scrcpy_launcher_PySimpleGUI.py"),
    "4": ("FreeSimpleGUI (Start-Process)", "powershell", "scrcpy_launcher_FreeSimpleGUI.py"),
}


def get_scrcpy_cli_version(exe_path: Path) -> Optional[str]:
    if not exe_path.is_file():
        return None
    try:
        proc = subprocess.run(
            [str(exe_path), "--version"],
            capture_output=True,
            text=True,
            timeout=3,
            cwd=str(exe_path.parent),
            stdin=subprocess.DEVNULL,
        )
        output = f"{proc.stdout}\n{proc.stderr}"
        match = re.search(r"\bscrcpy\s+v?(\d+(?:\.\d+)+)\b", output, re.IGNORECASE)
        if match:
            return f"v{match.group(1)}"
    except Exception:
        return None
    return None


def version_from_folder_name(work_dir: Path) -> Optional[str]:
    match = re.search(r"v?\d+\.\d+(?:\.\d+)?", work_dir.name, re.IGNORECASE)
    if not match:
        return None
    token = match.group(0)
    return token if token.lower().startswith("v") else f"v{token}"


def build_window_title(work_dir: Path) -> str:
    ver = get_scrcpy_cli_version(work_dir / "scrcpy.exe") or version_from_folder_name(work_dir)
    if ver:
        return f"scrcpy {ver} Launcher"
    return "scrcpy Launcher"


def find_pythonw() -> str:
    for candidate in ("pythonw.exe", "pythonw", "python.exe", "python"):
        found = shutil.which(candidate)
        if found:
            return found
    return sys.executable


def prompt_working_dir(default_dir: Path) -> Path:
    while True:
        raw = input(
            f"Enter working directory of the scrcpy version [{default_dir}]: "
        ).strip().strip('"')
        if raw == "":
            return default_dir

        chosen = Path(raw).expanduser()
        if not chosen.is_absolute():
            chosen = (default_dir / chosen).resolve()

        if chosen.is_dir():
            return chosen

        print(f"Directory does not exist: {chosen}")


def launch_target(mode: str, script_name: str, work_dir: Path, title: str) -> None:
    if mode == "powershell":
        ps_cmd = (
            f"Start-Process -FilePath 'pythonw.exe' "
            f"-ArgumentList '\"{script_name}\" \"--title\" \"{title}\"' "
            f"-WorkingDirectory '{work_dir}'"
        )
        subprocess.Popen(
            ["powershell.exe", "-NoProfile", "-Command", ps_cmd],
            cwd=str(work_dir),
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    else:
        runner = find_pythonw()
        subprocess.Popen(
            [runner, script_name, "--title", title],
            cwd=str(work_dir),
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )


def read_choice(prompt: str) -> str:
    sys.stdout.write(prompt)
    sys.stdout.flush()

    if msvcrt is not None and sys.stdin.isatty():
        while True:
            ch = msvcrt.getwch()
            if ch in ("\r", "\n"):
                print()
                return "1"
            if ch == "\x03":
                print()
                raise KeyboardInterrupt
            if ch in ("\x00", "\xe0"):
                msvcrt.getwch()
                continue
            print(ch)
            return ch.strip().lower()

    return input().strip().lower()


def main() -> None:
    while True:
        print("\n====================================================================")
        print("                  scrcpy Launcher - GUI Menu Selector")
        print("====================================================================")
        print("  [1] PySimpleGUI   (pythonw.exe)   - scrcpy_launcher_PySimpleGUI.py")
        print("  [2] FreeSimpleGUI (pythonw.exe)   - scrcpy_launcher_FreeSimpleGUI.py")
        print("  [3] PySimpleGUI   (Start-Process) - scrcpy_launcher_PySimpleGUI.py")
        print("  [4] FreeSimpleGUI (Start-Process) - scrcpy_launcher_FreeSimpleGUI.py")
        print("  [Q] Quit")
        print()

        try:
            choice = read_choice("Select option [1/2/3/4/Q] (default 1): ")
        except KeyboardInterrupt:
            print("\nCancelled.")
            return

        if choice == "":
            choice = "1"
        if choice == "q":
            return

        if choice not in OPTIONS:
            print("Invalid selection. Please enter 1, 2, 3, 4, or Q.")
            continue

        label, mode, script_name = OPTIONS[choice]
        try:
            work_dir = prompt_working_dir(BASE_DIR)
        except KeyboardInterrupt:
            print("\nCancelled.")
            return

        target = work_dir / script_name
        if not target.exists():
            print(f"File not found: {target.name} ({label}) in {work_dir}")
            continue

        title = build_window_title(work_dir)
        launch_target(mode, script_name, work_dir, title)
        return


if __name__ == "__main__":
    main()