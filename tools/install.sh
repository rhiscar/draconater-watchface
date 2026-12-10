#!/usr/bin/env bash
# Draconater watch face installer for macOS/Linux (needs `adb` on PATH: brew install android-platform-tools / apt install adb).
# Usage: ./install.sh pair IP:PAIRING_PORT CODE | install IP:CONNECT_PORT | logs IP:CONNECT_PORT | store IP:CONNECT_PORT
set -euo pipefail
cd "$(dirname "$0")"
APK=../Draconater-watchface.apk
case "${1:-}" in
  pair)    adb pair "$2" "$3" ;;
  install) adb connect "$2"; sleep 2; adb -s "$2" install -r "$APK"; adb -s "$2" shell pm list packages draconater ;;
  logs)    adb connect "$2"; adb -s "$2" logcat -d -v time -t 8000 | grep -iE "DWF|draconater|WearComplicationProvider" ;;
  store)   adb connect "$2"; adb -s "$2" shell am start -a android.intent.action.VIEW -d "market://details?id=com.weartools.phonebattcomp" ;;
  *) echo "usage: $0 pair|install|logs|store ..."; exit 1 ;;
esac
