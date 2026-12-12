#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"

ICON_DIR="$REPO_ROOT/assets/designs-logo"
ICON_LIGHT_SVG="$ICON_DIR/app-icon-1024-light.svg"
ICON_LIGHT_PNG="$ICON_DIR/app-icon-1024-light.png"
ICON_DARK_SVG="$ICON_DIR/app-icon-1024-dark.svg"
ICON_DARK_PNG="$ICON_DIR/app-icon-1024-dark.png"
ICNS_OUT="$ICON_DIR/Orbyn-Designs.icns"

DIST_MACOS_DIR="$REPO_ROOT/studio/dist-macos"
APP_NAME="Orbyn Designs.app"
APP_DIR="$DIST_MACOS_DIR/$APP_NAME"
INSTALL_DIR="/Applications/$APP_NAME"

if [[ ! -f "$ICON_LIGHT_SVG" ]]; then
  echo "Missing light icon SVG: $ICON_LIGHT_SVG" >&2
  exit 1
fi
if [[ ! -f "$ICON_DARK_SVG" ]]; then
  echo "Missing dark icon SVG: $ICON_DARK_SVG" >&2
  exit 1
fi

echo "==> Building studio frontend (studio/dist)..."
npm --prefix "$REPO_ROOT/studio" run build

TMP_DIR="$(mktemp -d)"
cleanup() {
  rm -rf "$TMP_DIR"
}
trap cleanup EXIT

RASTERIZER_SWIFT="$TMP_DIR/rasterize-svg.swift"
RASTERIZER_BIN="$TMP_DIR/rasterize-svg"

cat > "$RASTERIZER_SWIFT" <<'EOF'
import Cocoa
import CoreGraphics
import ImageIO
import UniformTypeIdentifiers
import WebKit

@MainActor
final class SvgRasterizer: NSObject, WKNavigationDelegate {
  private let webView: WKWebView
  private let outputPath: String

  init(svgContent: String, outputPath: String) {
    self.outputPath = outputPath
    let config = WKWebViewConfiguration()
    self.webView = WKWebView(frame: NSRect(x: 0, y: 0, width: 1024, height: 1024), configuration: config)
    super.init()
    self.webView.setValue(false, forKey: "drawsBackground")
    self.webView.navigationDelegate = self

    let html = """
    <!doctype html>
    <html>
    <head>
      <meta charset="utf-8">
      <style>
        html, body {
          margin: 0;
          padding: 0;
          width: 1024px;
          height: 1024px;
          background: transparent;
          overflow: hidden;
        }
        svg {
          display: block;
          width: 1024px;
          height: 1024px;
        }
      </style>
    </head>
    <body>\(svgContent)</body>
    </html>
    """
    self.webView.loadHTMLString(html, baseURL: nil)
  }

  func webView(_ webView: WKWebView, didFinish navigation: WKNavigation!) {
    let snapConfig = WKSnapshotConfiguration()
    snapConfig.rect = CGRect(x: 0, y: 0, width: 1024, height: 1024)
    snapConfig.snapshotWidth = 1024
    snapConfig.afterScreenUpdates = true

    webView.takeSnapshot(with: snapConfig) { image, error in
      if let error {
        fputs("Snapshot error: \(error.localizedDescription)\n", stderr)
        exit(1)
      }
      guard let image,
            let cgImage = image.cgImage(forProposedRect: nil, context: nil, hints: nil) else {
        fputs("Failed to acquire CGImage from WKWebView snapshot\n", stderr)
        exit(1)
      }

      let width = 1024
      let height = 1024
      guard let colorSpace = CGColorSpace(name: CGColorSpace.sRGB),
            let ctx = CGContext(
              data: nil,
              width: width,
              height: height,
              bitsPerComponent: 8,
              bytesPerRow: width * 4,
              space: colorSpace,
              bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue
            ) else {
        fputs("Failed to create 1024x1024 RGBA CGContext\n", stderr)
        exit(1)
      }

      ctx.clear(CGRect(x: 0, y: 0, width: width, height: height))
      ctx.interpolationQuality = .high
      ctx.draw(cgImage, in: CGRect(x: 0, y: 0, width: width, height: height))

      guard let outImage = ctx.makeImage() else {
        fputs("Failed to make output CGImage\n", stderr)
        exit(1)
      }

      let outURL = URL(fileURLWithPath: self.outputPath) as CFURL
      guard let dest = CGImageDestinationCreateWithURL(outURL, UTType.png.identifier as CFString, 1, nil) else {
        fputs("Failed to create PNG destination at \(self.outputPath)\n", stderr)
        exit(1)
      }
      CGImageDestinationAddImage(dest, outImage, nil)
      if !CGImageDestinationFinalize(dest) {
        fputs("Failed to write PNG to \(self.outputPath)\n", stderr)
        exit(1)
      }
      exit(0)
    }
  }

  func webView(_ webView: WKWebView, didFail navigation: WKNavigation!, withError error: Error) {
    fputs("WebView navigation failed: \(error.localizedDescription)\n", stderr)
    exit(1)
  }
}

guard CommandLine.arguments.count == 3 else {
  fputs("Usage: rasterize-svg <input.svg> <output.png>\n", stderr)
  exit(2)
}

let inputPath = CommandLine.arguments[1]
let outputPath = CommandLine.arguments[2]
let svgContent = try String(contentsOfFile: inputPath, encoding: .utf8)

let app = NSApplication.shared
app.setActivationPolicy(.prohibited)

let rasterizer = SvgRasterizer(svgContent: svgContent, outputPath: outputPath)
withExtendedLifetime(rasterizer) {
  RunLoop.main.run(until: Date(timeIntervalSinceNow: 15))
}
fputs("Timed out rasterizing SVG\n", stderr)
exit(1)
EOF

echo "==> Rasterizing light & dark 1024x1024 PNG app icons..."
swiftc -O -swift-version 6 -framework Cocoa -framework WebKit -framework ImageIO -framework UniformTypeIdentifiers "$RASTERIZER_SWIFT" -o "$RASTERIZER_BIN"
"$RASTERIZER_BIN" "$ICON_LIGHT_SVG" "$ICON_LIGHT_PNG"
"$RASTERIZER_BIN" "$ICON_DARK_SVG" "$ICON_DARK_PNG"

echo "==> Generating Orbyn-Designs.iconset and $ICNS_OUT from light icon..."
ICONSET_DIR="$TMP_DIR/Orbyn-Designs.iconset"
mkdir -p "$ICONSET_DIR"

sips -z 16 16     "$ICON_LIGHT_PNG" --out "$ICONSET_DIR/icon_16x16.png" >/dev/null
sips -z 32 32     "$ICON_LIGHT_PNG" --out "$ICONSET_DIR/icon_16x16@2x.png" >/dev/null
sips -z 32 32     "$ICON_LIGHT_PNG" --out "$ICONSET_DIR/icon_32x32.png" >/dev/null
sips -z 64 64     "$ICON_LIGHT_PNG" --out "$ICONSET_DIR/icon_32x32@2x.png" >/dev/null
sips -z 128 128   "$ICON_LIGHT_PNG" --out "$ICONSET_DIR/icon_128x128.png" >/dev/null
sips -z 256 256   "$ICON_LIGHT_PNG" --out "$ICONSET_DIR/icon_128x128@2x.png" >/dev/null
sips -z 256 256   "$ICON_LIGHT_PNG" --out "$ICONSET_DIR/icon_256x256.png" >/dev/null
sips -z 512 512   "$ICON_LIGHT_PNG" --out "$ICONSET_DIR/icon_256x256@2x.png" >/dev/null
sips -z 512 512   "$ICON_LIGHT_PNG" --out "$ICONSET_DIR/icon_512x512.png" >/dev/null
sips -z 1024 1024 "$ICON_LIGHT_PNG" --out "$ICONSET_DIR/icon_512x512@2x.png" >/dev/null

iconutil -c icns "$ICONSET_DIR" -o "$ICNS_OUT"

echo "==> Assembling $APP_DIR..."
rm -rf "$APP_DIR"
mkdir -p \
  "$APP_DIR/Contents/MacOS" \
  "$APP_DIR/Contents/Resources/dist" \
  "$APP_DIR/Contents/Resources/server" \
  "$APP_DIR/Contents/Resources/catalog-tools"

swiftc -O -swift-version 6 -framework Cocoa -framework WebKit \
  "$REPO_ROOT/studio/macos/main.swift" \
  -o "$APP_DIR/Contents/MacOS/Orbyn Designs"

cp "$REPO_ROOT/studio/macos/Info.plist" "$APP_DIR/Contents/Info.plist"
cp "$ICNS_OUT" "$APP_DIR/Contents/Resources/Orbyn-Designs.icns"
cp -R "$REPO_ROOT/studio/dist/." "$APP_DIR/Contents/Resources/dist/"
cp "$REPO_ROOT/studio/server/index.mjs" "$APP_DIR/Contents/Resources/server/index.mjs"
cp -R "$REPO_ROOT/tools/catalog/." "$APP_DIR/Contents/Resources/catalog-tools/"

echo "==> Ad-hoc code signing $APP_DIR..."
codesign --force --deep --sign - "$APP_DIR"

echo "==> Installing to $INSTALL_DIR..."
rm -rf "$INSTALL_DIR"
cp -R "$APP_DIR" "$INSTALL_DIR"

echo "==> Done: $INSTALL_DIR"
