#!/usr/bin/env python3
"""Compile ClipSet.java and TouchDrag.java into Android .dex helpers."""

import argparse
import glob
import os
import re
import shutil
import subprocess
import tempfile


def _version_key(path):
    base = os.path.basename(path)
    nums = [int(n) for n in re.findall(r"\d+", base)]
    return nums if nums else [0]


def find_javac(jdk_hint=None):
    candidates = []
    if jdk_hint:
        candidates.append(os.path.join(jdk_hint, "bin", "javac.exe"))
        candidates.append(os.path.join(jdk_hint, "bin", "javac"))
    java_home = os.environ.get("JAVA_HOME")
    if java_home:
        candidates.append(os.path.join(java_home, "bin", "javac.exe"))
        candidates.append(os.path.join(java_home, "bin", "javac"))
    which = shutil.which("javac")
    if which:
        candidates.append(which)
    if os.name == "nt":
        for root in (r"C:\Program Files\Java", r"D:\Program Files\Java", r"C:\Program Files\Eclipse Adoptium"):
            for p in sorted(glob.glob(os.path.join(root, "*", "bin", "javac.exe")), reverse=True):
                candidates.append(p)
    for c in candidates:
        if c and os.path.isfile(c):
            return c
    return None


def find_android_sdk(sdk_hint=None):
    candidates = [
        sdk_hint,
        os.environ.get("ANDROID_HOME"),
        os.environ.get("ANDROID_SDK_ROOT"),
    ]
    if os.name == "nt":
        local_app = os.environ.get("LOCALAPPDATA", "")
        candidates.extend([
            os.path.join(local_app, "Android", "Sdk") if local_app else None,
            r"D:\Android\Sdk",
            r"C:\Android\Sdk",
        ])
    else:
        home = os.path.expanduser("~")
        candidates.extend([
            os.path.join(home, "Android", "Sdk"),
            os.path.join(home, "Library", "Android", "sdk"),
        ])
    for c in candidates:
        if c and os.path.isdir(c) and os.path.isdir(os.path.join(c, "platforms")):
            return c
    return None


def find_android_jar(sdk_dir):
    jars = glob.glob(os.path.join(sdk_dir, "platforms", "android-*", "android.jar"))
    jars.sort(key=lambda p: _version_key(os.path.dirname(p)), reverse=True)
    return jars[0] if jars else None


def find_d8(sdk_dir):
    names = ["d8.bat", "d8"] if os.name == "nt" else ["d8"]
    bt_dirs = glob.glob(os.path.join(sdk_dir, "build-tools", "*"))
    bt_dirs.sort(key=_version_key, reverse=True)
    for bt in bt_dirs:
        for name in names:
            cand = os.path.join(bt, name)
            if os.path.isfile(cand):
                return cand
    return shutil.which("d8.bat") if os.name == "nt" else shutil.which("d8")


def compile_dex(java_src, out_dex, javac_bin, android_jar, d8_bin):
    out_dir = os.path.dirname(os.path.abspath(out_dex))
    os.makedirs(out_dir, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="endfield_dex_") as tmp:
        cls_dir = os.path.join(tmp, "cls")
        dex_out_dir = os.path.join(tmp, "dex")
        os.makedirs(cls_dir, exist_ok=True)
        os.makedirs(dex_out_dir, exist_ok=True)

        subprocess.run(
            [javac_bin, "--release", "11", "-cp", android_jar, "-d", cls_dir, java_src],
            check=True,
        )
        class_files = glob.glob(os.path.join(cls_dir, "*.class"))
        if not class_files:
            raise RuntimeError(f"No .class files produced for {java_src}")

        subprocess.run(
            [d8_bin, "--output", dex_out_dir] + class_files,
            check=True,
        )
        produced = os.path.join(dex_out_dir, "classes.dex")
        if not os.path.isfile(produced):
            raise RuntimeError(f"d8 did not produce classes.dex in {dex_out_dir}")
        shutil.copy2(produced, out_dex)


def build_all(out_dir, sdk_hint=None, jdk_hint=None):
    javac_bin = find_javac(jdk_hint)
    if not javac_bin:
        raise FileNotFoundError("javac not found. Set JAVA_HOME or pass --jdk.")
    sdk_dir = find_android_sdk(sdk_hint)
    if not sdk_dir:
        raise FileNotFoundError("Android SDK not found. Set ANDROID_HOME / ANDROID_SDK_ROOT or pass --sdk.")
    android_jar = find_android_jar(sdk_dir)
    if not android_jar:
        raise FileNotFoundError(f"No android.jar found under {sdk_dir}/platforms")
    d8_bin = find_d8(sdk_dir)
    if not d8_bin:
        raise FileNotFoundError(f"d8 not found under {sdk_dir}/build-tools")

    android_src_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "android")
    targets = [
        (os.path.join(android_src_dir, "ClipSet.java"), os.path.join(out_dir, "clipset.dex")),
        (os.path.join(android_src_dir, "TouchDrag.java"), os.path.join(out_dir, "touchdrag.dex")),
    ]
    results = []
    for src, dst in targets:
        compile_dex(src, dst, javac_bin, android_jar, d8_bin)
        results.append(os.path.abspath(dst))
    return results


def main():
    parser = argparse.ArgumentParser(description="Build clipset.dex and touchdrag.dex Android helpers.")
    parser.add_argument("--out-dir", default=os.path.join(os.getcwd(), ".work"), help="Output directory for .dex files")
    parser.add_argument("--sdk", default=None, help="Android SDK root directory")
    parser.add_argument("--jdk", default=None, help="JDK home directory containing bin/javac")
    args = parser.parse_args()

    built = build_all(args.out_dir, sdk_hint=args.sdk, jdk_hint=args.jdk)
    for path in built:
        print(f"BUILT {path} ({os.path.getsize(path)} bytes)")


if __name__ == "__main__":
    main()
