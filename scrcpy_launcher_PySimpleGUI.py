import subprocess
import traceback
from pathlib import Path
from typing import List
import PySimpleGUI as sg

import sys

DEFAULT_TITLE = "scrcpy Launcher"


def resolve_window_title(default: str = DEFAULT_TITLE) -> str:
    args = sys.argv[1:]
    for i, arg in enumerate(args):
        if arg == "--title" and i + 1 < len(args):
            return args[i + 1]
        if arg.startswith("--title="):
            return arg.split("=", 1)[1]
    return default

SCRCPY_DIR = Path(__file__).resolve().parent
SCRCPY_EXE = SCRCPY_DIR / "scrcpy.exe"
ADB_EXE = SCRCPY_DIR / "adb.exe"
LOG_FILE = SCRCPY_DIR / "launcher_error.log"

GL_H264_FLAGS = "--render-driver=opengl --video-codec=h264"


def get_adb_devices() -> List[str]:
    if not ADB_EXE.exists():
        return []
    try:
        res = subprocess.run(
            [str(ADB_EXE), "devices"],
            cwd=str(SCRCPY_DIR),
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=8,
        )
        devices: List[str] = []
        for raw_line in (res.stdout or "").splitlines():
            line = raw_line.strip()
            if not line or line.lower().startswith("list of devices") or line.startswith("*"):
                continue
            parts = line.split()
            if len(parts) >= 2 and parts[1] == "device":
                devices.append(parts[0])
        return devices
    except Exception as exc:
        sg.popup_error(f"ADB check failed: {exc}")
        return []


def build_command(values: dict) -> List[str]:
    cmd: List[str] = [str(SCRCPY_EXE)]

    serial = (values["-SERIAL-"] or "").strip()
    if serial:
        cmd += ["-s", serial]
    elif values["-USB-"]:
        cmd.append("--select-usb")

    max_size = (values["-MAXSIZE-"] or "").strip()
    if max_size:
        cmd += ["-m", max_size]

    fps = (values["-FPS-"] or "").strip()
    if fps:
        cmd += ["--max-fps", fps]

    bitrate = (values["-BITRATE-"] or "").strip()
    if bitrate:
        cmd += ["-b", bitrate]

    record_path = (values["-RECORD-"] or "").strip()
    if record_path:
        cmd += ["-r", record_path]

    if values["-NOAUDIO-"]:
        cmd.append("--no-audio")
    if values["-SCREENOFF-"]:
        cmd.append("--turn-screen-off")
    if values["-ONTOP-"]:
        cmd.append("--always-on-top")
    if values["-BORDERLESS-"]:
        cmd.append("--window-borderless")
    if values["-PAUSEERR-"]:
        cmd.append("--pause-on-exit=if-error")

    extra = (values["-EXTRA-"] or "").strip()
    if extra:
        cmd += extra.split()

    return cmd


def launch_scrcpy(cmd: List[str], show_console: bool) -> None:
    if show_console:
        subprocess.Popen(
            cmd,
            cwd=str(SCRCPY_DIR),
            creationflags=getattr(subprocess, "CREATE_NEW_CONSOLE", 0),
        )
    else:
        subprocess.Popen(
            cmd,
            cwd=str(SCRCPY_DIR),
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )


def main() -> None:
    sg.theme("SystemDefault")
    initial_devices = get_adb_devices()
    has_device = bool(initial_devices)

    layout = [
        [
            sg.Text("Device (-s):"),
            sg.Combo(
                initial_devices,
                default_value=initial_devices[0] if has_device else "",
                key="-SERIAL-",
                size=(22, 1),
            ),
            sg.Button("Refresh ADB", key="-REFRESH-", size=(12, 1)),
            sg.Checkbox("USB only (--select-usb)", default=not has_device, key="-USB-"),
        ],
        [
            sg.Text("Max size (-m):"),
            sg.Input("1080", key="-MAXSIZE-", size=(8, 1)),
            sg.Text("Max FPS:"),
            sg.Input("60", key="-FPS-", size=(6, 1)),
            sg.Text("Bitrate (-b):"),
            sg.Input("8M", key="-BITRATE-", size=(8, 1)),
        ],
        [
            sg.Checkbox("No audio (--no-audio)", key="-NOAUDIO-"),
            sg.Checkbox("Turn screen off (-S)", key="-SCREENOFF-"),
            sg.Checkbox("Always on top", key="-ONTOP-"),
            sg.Checkbox("Borderless", key="-BORDERLESS-"),
        ],
        [
            sg.Checkbox("Pause on error", default=True, key="-PAUSEERR-"),
            sg.Checkbox("Show console", default=False, key="-SHOW_CONSOLE-"),
            sg.Button("OpenGL + H.264", key="-PRESET_GL_H264-"),
        ],
        [
            sg.Text("Record (-r):"),
            sg.Input("", key="-RECORD-", size=(28, 1)),
            sg.FileSaveAs("Browse...", file_types=(("MKV Video", "*.mkv"), ("MP4 Video", "*.mp4"))),
        ],
        [
            sg.Text("Extra flags:"),
            sg.Input("", key="-EXTRA-", size=(48, 1)),
            sg.Button("Clear", key="-CLEAR_EXTRA-"),
        ],
        [
            sg.Text("Command preview:", font=("Segoe UI", 9, "bold")),
        ],
        [
            sg.Multiline("", key="-PREVIEW-", size=(74, 3), disabled=True, font=("Consolas", 9)),
        ],
        [
            sg.Button("Launch scrcpy", key="-LAUNCH-", button_color=("white", "#1f6feb")),
            sg.Button("Preview Cmd", key="-PREVIEW_BTN-"),
            sg.Button("Exit"),
        ],
    ]

#    window = sg.Window("scrcpy 5.1 Launcher", layout, finalize=True)
#    window = sg.Window("scrcpy Launcher", layout, finalize=True)
    window = sg.Window(resolve_window_title(), layout, finalize=True)
    default_values = {
        "-SERIAL-": initial_devices[0] if has_device else "",
        "-USB-": not has_device,
        "-MAXSIZE-": "1080",
        "-FPS-": "60",
        "-BITRATE-": "8M",
        "-RECORD-": "",
        "-NOAUDIO-": False,
        "-SCREENOFF-": False,
        "-ONTOP-": False,
        "-BORDERLESS-": False,
        "-PAUSEERR-": True,
        "-SHOW_CONSOLE-": False,
        "-EXTRA-": "",
    }
    window["-PREVIEW-"].update(" ".join(build_command(default_values)))

    while True:
        event, values = window.read()
        if event in (sg.WIN_CLOSED, "Exit"):
            break

        if event == "-REFRESH-":
            devs = get_adb_devices()
            window["-SERIAL-"].update(values=devs, value=devs[0] if devs else "")
            values["-SERIAL-"] = devs[0] if devs else ""
            if devs:
                window["-USB-"].update(value=False)
                values["-USB-"] = False
        elif event == "-PRESET_GL_H264-":
            window["-EXTRA-"].update(GL_H264_FLAGS)
            values["-EXTRA-"] = GL_H264_FLAGS
        elif event == "-CLEAR_EXTRA-":
            window["-EXTRA-"].update("")
            values["-EXTRA-"] = ""
        elif event == "-LAUNCH-":
            if not SCRCPY_EXE.exists():
                sg.popup_error(f"Missing scrcpy.exe in {SCRCPY_DIR}")
                continue
            current_cmd = build_command(values)
            launch_scrcpy(current_cmd, bool(values.get("-SHOW_CONSOLE-")))

        window["-PREVIEW-"].update(" ".join(build_command(values)))

    window.close()


if __name__ == "__main__":
    try:
        main()
    except Exception:
        err_text = traceback.format_exc()
        try:
            LOG_FILE.write_text(err_text, encoding="utf-8")
        except Exception:
            pass
        try:
            sg.popup_error(f"Launcher failed:\n\n{err_text}")
        except Exception:
            pass