#!/usr/bin/env bash
set -euo pipefail

MACOS_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO_ROOT="$(cd "$MACOS_DIR/../.." && pwd)"
DIST_DIR="$REPO_ROOT/dist"
APP_NAME="SciDiscovery"
APP_BUNDLE="$DIST_DIR/${APP_NAME}.app"
CONTENTS_DIR="$APP_BUNDLE/Contents"
DMG_PATH="$DIST_DIR/${APP_NAME}-2.6.0-macOS-arm64.dmg"

# Pick working macOS SDK (handles beta CLT SDKs cleanly)
SDK_PATH="/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk"
if [[ -d "/Library/Developer/CommandLineTools/SDKs/MacOSX26.5.sdk" ]]; then
  SDK_PATH="/Library/Developer/CommandLineTools/SDKs/MacOSX26.5.sdk"
elif [[ -d "/Library/Developer/CommandLineTools/SDKs/MacOSX15.sdk" ]]; then
  SDK_PATH="/Library/Developer/CommandLineTools/SDKs/MacOSX15.sdk"
fi

echo "[1/5] Preparing clean app bundle at $APP_BUNDLE ..."
rm -rf "$APP_BUNDLE" "$MACOS_DIR/Lean4 SciDiscovery.app"
mkdir -p "$CONTENTS_DIR/MacOS" "$CONTENTS_DIR/Resources"

TMP_BUILD="$(mktemp -d)"
trap 'rm -rf "$TMP_BUILD"' EXIT

echo "[2/5] Rendering 1024px Retina Botanical-Green AppIcon.icns ..."
clang -isysroot "$SDK_PATH" -fobjc-arc -O2 \
  "$MACOS_DIR/GenerateIcon.m" \
  -framework Cocoa \
  -o "$TMP_BUILD/gen_icon"

MASTER_PNG="$TMP_BUILD/icon_1024.png"
"$TMP_BUILD/gen_icon" "$MASTER_PNG"
cp "$MASTER_PNG" "$REPO_ROOT/client/screenshots/00-mac-app-icon.png" 2>/dev/null || true

ICONSET="$TMP_BUILD/AppIcon.iconset"
mkdir -p "$ICONSET"
for sz in 16 32 128 256 512; do
  sips -z "$sz" "$sz" "$MASTER_PNG" --out "$ICONSET/icon_${sz}x${sz}.png" >/dev/null
  sz2=$((sz * 2))
  sips -z "$sz2" "$sz2" "$MASTER_PNG" --out "$ICONSET/icon_${sz}x${sz}@2x.png" >/dev/null
done
iconutil -c icns "$ICONSET" -o "$CONTENTS_DIR/Resources/AppIcon.icns"

echo "[3/5] Compiling native ARM64 Cocoa + WebKit macOS binary ..."
clang -isysroot "$SDK_PATH" -fobjc-arc -O2 \
  "$MACOS_DIR/SciDiscoveryApp.m" \
  -framework Cocoa -framework WebKit \
  -o "$CONTENTS_DIR/MacOS/${APP_NAME}"

printf "%s\n" "$REPO_ROOT" > "$CONTENTS_DIR/Resources/engine_root.txt"

cat > "$CONTENTS_DIR/Info.plist" <<'PLIST'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>CFBundleExecutable</key>
  <string>SciDiscovery</string>
  <key>CFBundleIdentifier</key>
  <string>org.scidiscovery.lean4-mac</string>
  <key>CFBundleName</key>
  <string>SciDiscovery</string>
  <key>CFBundleDisplayName</key>
  <string>SciDiscovery</string>
  <key>CFBundleIconFile</key>
  <string>AppIcon</string>
  <key>CFBundlePackageType</key>
  <string>APPL</string>
  <key>CFBundleShortVersionString</key>
  <string>2.6.0</string>
  <key>CFBundleVersion</key>
  <string>260</string>
  <key>LSMinimumSystemVersion</key>
  <string>13.0</string>
  <key>NSHighResolutionCapable</key>
  <true/>
  <key>NSSupportsAutomaticGraphicsSwitching</key>
  <true/>
  <key>NSAppTransportSecurity</key>
  <dict>
    <key>NSAllowsLocalNetworking</key>
    <true/>
  </dict>
  <key>CFBundleDocumentTypes</key>
  <array>
    <dict>
      <key>CFBundleTypeName</key>
      <string>Experimental Data or Lean 4 Source</string>
      <key>CFBundleTypeRole</key>
      <string>Viewer</string>
      <key>LSHandlerRank</key>
      <string>Alternate</string>
      <key>CFBundleTypeExtensions</key>
      <array>
        <string>lean</string>
        <string>csv</string>
        <string>tsv</string>
        <string>dat</string>
        <string>txt</string>
      </array>
    </dict>
  </array>
</dict>
</plist>
PLIST

echo "[4/5] Ad-hoc codesigning $APP_BUNDLE ..."
codesign --force --deep --sign - "$APP_BUNDLE"
codesign --verify --verbose=2 "$APP_BUNDLE"

echo "[5/5] Packaging drag-to-install macOS Disk Image ($DMG_PATH) ..."
DMG_STAGE="$TMP_BUILD/dmg_stage"
mkdir -p "$DMG_STAGE"
cp -R "$APP_BUNDLE" "$DMG_STAGE/"
ln -s /Applications "$DMG_STAGE/Applications"
rm -f "$DMG_PATH"
hdiutil create -volname "SciDiscovery for Mac" -srcfolder "$DMG_STAGE" -ov -format UDZO "$DMG_PATH" >/dev/null

echo "BUILD_COMPLETE:"
ls -lh "$CONTENTS_DIR/MacOS/${APP_NAME}" "$CONTENTS_DIR/Resources/AppIcon.icns" "$DMG_PATH"
