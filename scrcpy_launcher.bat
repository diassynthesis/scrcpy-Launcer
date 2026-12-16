@echo off
setlocal
cd /d "%~dp0"

:menu
cls
echo ====================================================================
echo                   scrcpy Launcher - GUI Menu Selector
echo ====================================================================
echo  [1] PySimpleGUI   (pythonw.exe)  - scrcpy_launcher_PySimpleGUI.py
echo  [2] FreeSimpleGUI (pythonw.exe)  - scrcpy_launcher_FreeSimpleGUI.py
echo  [3] PySimpleGUI   (Start-Process) - scrcpy_launcher_PySimpleGUI.py
echo  [4] FreeSimpleGUI (Start-Process) - scrcpy_launcher_FreeSimpleGUI.py
echo  [Q] Quit
echo.
set /p "choice=Select option [1/2/3/4/Q] (default 1): "

if /i "%choice%"=="" set "choice=1"
if "%choice%"=="1" goto launch_pysg
if "%choice%"=="2" goto launch_freesg
if "%choice%"=="3" goto launch_ps_pysg
if "%choice%"=="4" goto launch_ps_freesg
if /i "%choice%"=="q" goto done

echo Invalid selection. Please enter 1, 2, 3, 4, or Q.
timeout /t 1 >nul
goto menu

:launch_pysg
if not exist "scrcpy_launcher_PySimpleGUI.py" (
    echo File not found: scrcpy_launcher_PySimpleGUI.py
    pause
    goto menu
)
start "" pythonw.exe "scrcpy_launcher_PySimpleGUI.py"
goto done

:launch_freesg
if not exist "scrcpy_launcher_FreeSimpleGUI.py" (
    echo File not found: scrcpy_launcher_FreeSimpleGUI.py
    pause
    goto menu
)
start "" pythonw.exe "scrcpy_launcher_FreeSimpleGUI.py"
goto done

:launch_ps_pysg
if not exist "scrcpy_launcher_PySimpleGUI.py" (
    echo File not found: scrcpy_launcher_PySimpleGUI.py
    pause
    goto menu
)
powershell.exe -NoProfile -Command "Start-Process -FilePath 'pythonw.exe' -ArgumentList 'scrcpy_launcher_PySimpleGUI.py' -WorkingDirectory '%CD%'"
goto done

:launch_ps_freesg
if not exist "scrcpy_launcher_FreeSimpleGUI.py" (
    echo File not found: scrcpy_launcher_FreeSimpleGUI.py
    pause
    goto menu
)
powershell.exe -NoProfile -Command "Start-Process -FilePath 'pythonw.exe' -ArgumentList 'scrcpy_launcher_FreeSimpleGUI.py' -WorkingDirectory '%CD%'"
goto done

:done
endlocal