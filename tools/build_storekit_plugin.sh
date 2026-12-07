#!/bin/bash
set -euo pipefail

if [[ $# != 1 || ! -f "$1/SConstruct" ]]; then
    echo 'Usage: tools/build_storekit_plugin.sh /path/to/matching-godot-source' >&2
    exit 2
fi

godot_source=$(cd "$1" && pwd)
project_root=$(cd "$(dirname "$0")/.." && pwd)
source_dir="$project_root/native/storekit"
plugin_dir="$project_root/ios/plugins"
work_dir=$(mktemp -d "${TMPDIR:-/tmp}/bubblekin-storekit.XXXXXX")
trap 'rm -rf "$work_dir"' EXIT

# Build only the generated headers used by the Godot C++ bridge.
"${SCONS:-scons}" --directory="$godot_source" platform=ios target=template_debug arch=arm64 vulkan=no \
    core/disabled_classes.gen.h core/extension/gdextension_interface.gen.h \
    core/version_generated.gen.h modules/modules_enabled.gen.h

build_slice() {
    local sdk="$1" arch="$2" target="$3"
    local slice_dir="$work_dir/$sdk-$arch" sdk_path configuration
    local -a platform_flags debug_flags

    platform_flags=()
    if [[ "$sdk" == iphonesimulator ]]; then
        platform_flags=(-DIOS_SIMULATOR)
    fi
    mkdir -p "$slice_dir"
    sdk_path=$(xcrun --sdk "$sdk" --show-sdk-path)
    xcrun --sdk "$sdk" swiftc -target "$target" -sdk "$sdk_path" -swift-version 6 \
        -module-name BubblekinStoreKit -parse-as-library -O -emit-object \
        -emit-objc-header-path "$slice_dir/BubblekinStoreKit-Swift.h" \
        "$source_dir/BubblekinStoreKit.swift" -o "$slice_dir/StoreKit.o"

    for configuration in debug release; do
        debug_flags=()
        if [[ "$configuration" == debug ]]; then
            debug_flags=(-DDEBUG_ENABLED)
        fi
        xcrun --sdk "$sdk" clang++ -target "$target" -isysroot "$sdk_path" \
            -std=gnu++17 -O2 -fobjc-arc -fno-exceptions -fblocks \
            -DIOS_ENABLED -DAPPLE_EMBEDDED_ENABLED -DUNIX_ENABLED \
            "${platform_flags[@]+${platform_flags[@]}}" "${debug_flags[@]+${debug_flags[@]}}" \
            -I"$godot_source" -I"$godot_source/platform/ios" -I"$slice_dir" \
            -c "$source_dir/bubblekin_storekit.mm" -o "$slice_dir/bridge.$configuration.o"
        xcrun libtool -static -o "$slice_dir/libBubblekinStoreKit.$configuration.a" \
            "$slice_dir/StoreKit.o" "$slice_dir/bridge.$configuration.o"
    done
}

build_slice iphoneos arm64 arm64-apple-ios15.0
build_slice iphonesimulator arm64 arm64-apple-ios15.0-simulator
build_slice iphonesimulator x86_64 x86_64-apple-ios15.0-simulator

for configuration in debug release; do
    library="libBubblekinStoreKit.$configuration.a"
    xcrun lipo -create "$work_dir/iphonesimulator-arm64/$library" \
        "$work_dir/iphonesimulator-x86_64/$library" -output "$work_dir/$library"
    xcodebuild -create-xcframework -library "$work_dir/iphoneos-arm64/$library" \
        -library "$work_dir/$library" -output "$work_dir/BubblekinStoreKit.$configuration.xcframework"
done

mkdir -p "$plugin_dir"
for configuration in debug release; do
    framework="BubblekinStoreKit.$configuration.xcframework"
    rm -rf "$plugin_dir/$framework"
    mv "$work_dir/$framework" "$plugin_dir/$framework"
done
