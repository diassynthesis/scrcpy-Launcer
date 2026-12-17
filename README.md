# scrcpy Launcher (`scrcpy_launcher.py`)
Tired of dealing with the multiple command-line options of scrcpy? Tired of creating multiple .bat files to launch scrcpy? This repo is for you.
scrcpy "User documentation" - features and configuration options: https://github.com/Genymobile/scrcpy#user-documentation


A lightweight Python GUI launcher for **scrcpy** (all versions) and **ADB**, built to manage device selection, video/audio/window flags, presets, command previews, and console visibility without memorizing long CLI commands.

Includes two GUI variants (`PySimpleGUI` and `FreeSimpleGUI`), an interactive menu selector (`scrcpy_launcher.py` and `scrcpy_launcher.bat`) supporting direct `pythonw.exe` and PowerShell `Start-Process` launch modes, custom target `scrcpy` working directories, and dynamic window titles detected from `scrcpy.exe --version` (with folder-name fallback and `"scrcpy Launcher"` fallback):
- **PySimpleGUI variant (`scrcpy_launcher_PySimpleGUI.py`)**: uses `import PySimpleGUI as sg`
- **FreeSimpleGUI variant (`scrcpy_launcher_FreeSimpleGUI.py`)**: uses `import FreeSimpleGUI as sg`

![scrcpy Launcher Preview](scrcpy-Launcher-github.jpg)

## Features

- **ADB Device Detection (`Refresh ADB`)**: Lists connected devices (`adb devices`) and populates the `-s` serial selector, with `--select-usb` support when no specific serial is selected.
- **Core `scrcpy` Options**:
  - Max resolution (`-m`), max FPS (`--max-fps`), and bitrate (`-b`)
  - `--no-audio`, `--turn-screen-off` (`-S`), `--always-on-top`, and `--window-borderless`
  - `--pause-on-exit=if-error`
  - Recording output path (`-r`) with a save-file dialog
  - Custom `Extra flags` input plus a `Clear` button
- **Quick Preset (`OpenGL + H.264`)**: Populates `--render-driver=opengl --video-codec=h264` and updates the live command preview immediately.
- **Console Toggle (`Show console`)**:
  - **Unchecked**: Launches `scrcpy.exe` with `stdin`, `stdout`, and `stderr` redirected to `subprocess.DEVNULL` so no extra console window pops up.
  - **Checked**: Launches `scrcpy.exe` with `CREATE_NEW_CONSOLE` so live `INFO` / `ERROR` logs remain visible.
- **Live Command Preview**: Shows the exact `scrcpy.exe` argument list before launching.
- **Error Logging (`launcher_error.log`)**: Captures unhandled exceptions and displays a popup error so issues under `pythonw.exe` are not silently lost.
- **Dynamic Window Title & Custom Working Directory**: When launched via `scrcpy_launcher.py`, prompts for the target `scrcpy` working directory (defaulting to the launcher directory on `Enter`) and passes `--title "scrcpy <version> Launcher"` based on `scrcpy.exe --version` (falling back to the folder name or `"scrcpy Launcher"` when run directly or when version detection is unavailable).

## Requirements

- **scrcpy Release Files**: `scrcpy.exe`, `adb.exe`, `scrcpy-server`, and the runtime DLLs required by your `scrcpy` release (such as `SDL3.dll` or `SDL2.dll` and the matching FFmpeg DLLs) in your target `scrcpy` directory.
- **Windows 10+**: Expected to work out of the box.
- **Windows 7 SP1**: Tested with **Windows 7 SP1 + VxKex-NEXT**, standard PowerShell (`powershell.exe`) / `cmd.exe`, and `pythonw.exe` / `subprocess.Popen` background spawning with `DEVNULL` redirection.
  - *Compatibility note:* Starting with `scrcpy` v4.0, `scrcpy` relies on Android `platform-tools` (`adb`) 37.0.0, which breaks native compatibility on Windows 7. Enabling **VxKex-NEXT** makes newer `scrcpy` / `adb` releases work again on Windows 7.
- **Python 3.8+**: Uses `typing` annotations (`Dict`, `List`, `Optional`, `Tuple`) for Python 3.8 compatibility.
- **GUI Library**: Either `PySimpleGUI` or `FreeSimpleGUI`, depending on which script variant you run.

## Usage

Place the launcher scripts in your `scrcpy` directory (or run `scrcpy_launcher.py` from any folder and specify the target `scrcpy` version directory in the second prompt step).

### `pythonw.exe` vs. `python.exe`

- **Recommended for Daily Use (`pythonw.exe`)**:
  - **No extra terminal window for the GUI itself**: `pythonw.exe` runs the GUI launcher without keeping an extra Python console window open in the background. Because the GUI includes a **Show console** checkbox, you can still open a dedicated console window for `scrcpy.exe` whenever you want to inspect live logs.
  - **Clean workflow from shortcuts or PowerShell**: Launching via `pythonw.exe` (or a desktop/Start shortcut pointing to `pythonw.exe`) starts the launcher cleanly without attaching a console to the GUI process itself.
- **Recommended for Debugging / Development (`python.exe`)**:
  - **Direct tracebacks**: If a syntax, import, or GUI issue occurs before or outside the error handler, `python.exe` prints tracebacks directly to the console instead of hiding them.
  - **Interactive terminal work**: Useful when running commands inside a PowerShell or `cmd.exe` window while testing edits.

### Interactive Menu Selector (`scrcpy_launcher.py` & `scrcpy_launcher.bat`)

Run `scrcpy_launcher.py` or `scrcpy_launcher.bat` from `powershell.exe` or `cmd.exe` to pick a GUI variant and launch method without editing commands each time, then enter the working directory of the target `scrcpy` version (or press `Enter` to keep the default directory):

- `[1]` launches `scrcpy_launcher_PySimpleGUI.py` via `pythonw.exe` (default when pressing `Enter`).
- `[2]` launches `scrcpy_launcher_FreeSimpleGUI.py` via `pythonw.exe`.
- `[3]` launches `scrcpy_launcher_PySimpleGUI.py` via PowerShell `Start-Process` (`pythonw.exe` with `-WorkingDirectory "Your path to \scrcpy-win64-vx.y"`).
- `[4]` launches `scrcpy_launcher_FreeSimpleGUI.py` via PowerShell `Start-Process` (`pythonw.exe` — see the exception note below).
- `[Q]` exits the menu without starting a GUI.

> **Note on PowerShell ISE:** Interactive console prompts in `scrcpy_launcher.py` are intended for standard Windows PowerShell (`powershell.exe`) or `cmd.exe`. Windows PowerShell ISE can block interactive console input (`Ctrl+C` / `Ctrl+Break` to stop).

### Direct GUI Launch & Known Exception

Both `scrcpy_launcher_PySimpleGUI.py` and `scrcpy_launcher_FreeSimpleGUI.py` can also be launched directly using `pythonw.exe`, `python.exe`, or `Start-Process`.

> **Exception (`pythonw.exe` and `-WorkingDirectory` — Option `[4]` / Direct `Start-Process`):** When launching `scrcpy_launcher.py` or the GUI scripts via `pythonw.exe` with `Start-Process` in this setup, do **not** pass `-WorkingDirectory`:
>
> ```powershell
> Start-Process -FilePath "pythonw.exe" -ArgumentList "scrcpy_launcher.py"
> ```
>
> Specifying `-WorkingDirectory` with `pythonw.exe` causes launch issues here, whereas omitting it lets `pythonw.exe` start cleanly without console detachment conflicts. This is a known quirk and may be refined later—contributions or suggestions are welcome!

### Window Title Behavior

- When launched from `scrcpy_launcher.py`, the GUI window title displays **`scrcpy vx.y Launcher`** (for example `scrcpy v5.1 Launcher` or `scrcpy v3.3.1 Launcher`) detected from `scrcpy.exe --version` or the target folder name.
- When a GUI script is launched directly without `--title`, the window title defaults to **`scrcpy Launcher`**.

## Notes on Windows 7 & Legacy Environments

- On older Windows setups or compatibility layers where hardware decoding (`d3d11va`) is unavailable, `scrcpy` may fall back to software decoding or benefit from `--render-driver=opengl --video-codec=h264` via the **OpenGL + H.264** preset button.
- Always pass clean CLI flags in **Extra flags** (for example `--video-codec=h264`), since the launcher splits extra flags on whitespace.

## Credits
-** Genymobile: https://github.com/Genymobile/scrcpy
-** used version for tests: scrcpy v5.1

- **Authors**: Med Said BARA ("Major") (`diassynthesis@gmail.com`) & Major-Bot (Gemini).
