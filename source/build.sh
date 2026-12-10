#!/usr/bin/env bash
# Rebuild Draconater-watchface.apk from source (Debian/Ubuntu).
# Requires: apt: aapt apksigner zipalign android-sdk-platform-23 fontconfig
#           pip:  cairocffi pillow xmlschema
set -euo pipefail
cd "$(dirname "$0")"

# Personal settings (package name, publisher, signing key) live in local.env, which is NOT committed.
# Copy local.env.example to local.env and edit it. Without it, defaults below are used.
if [ -f local.env ]; then set -a; . ./local.env; set +a; fi
: "${PACKAGE_NAME:=com.example.draconater.watchface}"
: "${PUBLISHER:=Draconater}"
: "${KEYSTORE:=debug.jks}"
: "${KEY_ALIAS:=debug}"
: "${KEYSTORE_PASS:=android}"
: "${KEY_PASS:=$KEYSTORE_PASS}"
export PACKAGE_NAME PUBLISHER KEYSTORE KEY_ALIAS KEYSTORE_PASS KEY_PASS
if [ ! -f "$KEYSTORE" ]; then
  echo "No keystore found, creating $KEYSTORE (keep it to be able to update installed copies)"
  keytool -genkeypair -keystore "$KEYSTORE" -alias "$KEY_ALIAS" -keyalg RSA -keysize 2048 -validity 10000 \
    -storepass "$KEYSTORE_PASS" -keypass "$KEY_PASS" -dname "CN=$PUBLISHER"
fi
OUT=build
mkdir -p "$OUT" assets ~/.fonts
cp fonts/*.ttf ~/.fonts/ && fc-cache -f >/dev/null

# 1. Render bitmaps (background layers, eye states, previews)
python3 gen_assets.py assets
cp assets/{bg_base,bg_tint,eye_open,eye_half,eye_closed}.png proj/res/drawable-nodpi/
python3 -c "from PIL import Image; Image.open('assets/preview.png').resize((300,300), Image.LANCZOS).save('proj/res/drawable-nodpi/preview.png')"
cp fonts/{orbitron_bold,rajdhani_semibold,rajdhani_bold}.ttf proj/res/font/

# 2. Generate watchface.xml, strings, manifest
python3 gen_xml.py proj

# 3. Validate (optional: needs a clone of github.com/google/watchface)
if [ -d "${WFF_REPO:-}" ]; then python3 validate.py proj/res/raw/watchface.xml "$WFF_REPO"; fi

# 4. Package, align, sign (APK Signature Scheme v2/v3)
aapt package -f -M proj/AndroidManifest.xml -S proj/res \
  -I /usr/lib/android-sdk/platforms/android-23/android.jar \
  -F "$OUT/unsigned.apk" --min-sdk-version 34 --target-sdk-version 34
zipalign -f -p 4 "$OUT/unsigned.apk" "$OUT/aligned.apk"
apksigner sign --ks "$KEYSTORE" --ks-key-alias "$KEY_ALIAS" --ks-pass env:KEYSTORE_PASS --key-pass env:KEY_PASS \
  --min-sdk-version 34 --out "$OUT/Draconater-watchface.apk" "$OUT/aligned.apk"
apksigner verify "$OUT/Draconater-watchface.apk"
echo "Built $OUT/Draconater-watchface.apk"
