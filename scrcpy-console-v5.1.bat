@echo on
scrcpy.exe -v
adb --version
scrcpy.exe --pause-on-exit=if-error %*
