@echo off
rem Draconater watch face installer for Windows.
rem Usage:
rem   install_windows.bat pair    <IP:PAIRING_PORT> <6-digit-code>
rem   install_windows.bat install <IP:CONNECT_PORT>
rem   install_windows.bat logs    <IP:CONNECT_PORT>
rem   install_windows.bat store   <IP:CONNECT_PORT>   (opens Phone Battery Complication on the watch's Play Store)
setlocal
cd /d "%~dp0"
set ADB=platform-tools\adb.exe
set APK=..\Draconater-watchface.apk
set LOG=install_log.txt
if not exist "%ADB%" (
  echo Downloading Android platform-tools from dl.google.com ...
  curl.exe -L -o platform-tools.zip https://dl.google.com/android/repository/platform-tools-latest-windows.zip || goto fail
  tar -xf platform-tools.zip || goto fail
)
echo ==== %date% %time% %* > %LOG%
if /i "%1"=="pair"    %ADB% pair %2 %3 >> %LOG% 2>&1
if /i "%1"=="install" (
  %ADB% connect %2 >> %LOG% 2>&1
  timeout /t 3 /nobreak >nul
  %ADB% -s %2 install -r "%APK%" >> %LOG% 2>&1
  %ADB% -s %2 shell pm list packages draconater >> %LOG% 2>&1
)
if /i "%1"=="logs" (
  %ADB% connect %2 >> %LOG% 2>&1
  %ADB% -s %2 logcat -d -v time -t 8000 > logcat.txt 2>&1
  findstr /i "DWF draconater WearComplicationProvider" logcat.txt >> %LOG%
)
if /i "%1"=="store" (
  %ADB% connect %2 >> %LOG% 2>&1
  %ADB% -s %2 shell am start -a android.intent.action.VIEW -d "market://details?id=com.weartools.phonebattcomp" >> %LOG% 2>&1
)
type %LOG%
timeout /t 8
exit /b 0
:fail
echo Download/extract failed. >> %LOG%
type %LOG%
pause
exit /b 1
