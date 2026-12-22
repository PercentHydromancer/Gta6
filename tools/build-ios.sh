#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
mkdir -p build
python3 tools/build.py
if [ "$(uname)" = Darwin ]; then
 xcrun --sdk iphoneos clang -arch arm64 -miphoneos-version-min=16.0 -fobjc-arc -Os -framework UIKit -framework WebKit -framework Foundation ios/main.m -o build/NorthCape
else
 : "${ZIG:=zig}" "${LD64:=ld64.lld}"
 "$ZIG" cc -target aarch64-ios.16.0 -fobjc-arc -fno-stack-protector -Os -c ios/main.m -o build/main.o
 "$LD64" -arch arm64 -platform_version ios 16.0 18.0 -no_adhoc_codesign -o build/NorthCape build/main.o ios/links/*.tbd
fi
python3 tools/package.py
