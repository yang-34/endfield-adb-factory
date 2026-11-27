#!/usr/bin/env python3
"""Pure-vision + standard ADB automation helper for Arknights: Endfield."""

import argparse
import os
import re
import subprocess
import sys
import time
from PIL import Image, ImageDraw, ImageFont

REMOTE_CLIPSET = "/data/local/tmp/clipset.dex"
REMOTE_TOUCHDRAG = "/data/local/tmp/touchdrag.dex"
WIRELESS_RE = re.compile(r"^[^:\s]+:\d+$")


def list_adb_devices():
    res = subprocess.run(["adb", "devices", "-l"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
    devices = []
    for line in res.stdout.splitlines()[1:]:
        line = line.strip()
        if not line:
            continue
        parts = line.split()
        if len(parts) >= 2:
            devices.append((parts[0], parts[1], " ".join(parts[2:])))
    return devices


def resolve_device(explicit_device):
    dev = explicit_device or os.environ.get("ENDFIELD_ADB_DEVICE", "").strip()
    if dev:
        return dev

    devices = list_adb_devices()
    online = [d for d in devices if d[1] == "device"]
    if len(online) == 1:
        return online[0][0]
    if len(online) == 0:
        raise SystemExit(
            "ERROR: No online ADB devices found. Connect a phone or pass --device <serial_or_ip:port>."
        )
    listing = "\n".join(f"  - {serial}\t{state}\t{info}" for serial, state, info in devices)
    raise SystemExit(
        "ERROR: Multiple ADB devices detected; refusing to guess target device.\n"
        f"{listing}\nPass --device <serial_or_ip:port> or set ENDFIELD_ADB_DEVICE."
    )


def run_adb(device, args, binary=False):
    cmd = ["adb", "-s", device] + args
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=not binary)
    if res.returncode != 0 and WIRELESS_RE.match(device):
        subprocess.run(["adb", "connect", device], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=not binary)
    if res.returncode != 0:
        err = res.stderr.decode("utf-8", errors="replace") if binary else res.stderr
        raise subprocess.CalledProcessError(res.returncode, cmd, output=res.stdout, stderr=err)
    return res.stdout


def get_font(size=22):
    candidates = [
        r"C:\Windows\Fonts\consola.ttf",
        r"C:\Windows\Fonts\arial.ttf",
        "/System/Library/Fonts/Menlo.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                pass
    return ImageFont.load_default()


def draw_grid(img, ox=0, oy=0, major_step=200, minor_step=100, font_size=22):
    out = img.convert("RGBA")
    overlay = Image.new("RGBA", out.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    font = get_font(font_size)
    w, h = out.size

    start_x = (ox // minor_step) * minor_step
    for gx in range(start_x, ox + w + 1, minor_step):
        lx = gx - ox
        if 0 <= lx < w:
            is_major = (gx % major_step == 0)
            color = (0, 255, 255, 160) if is_major else (255, 255, 0, 75)
            width = 2 if is_major else 1
            draw.line([(lx, 0), (lx, h - 1)], fill=color, width=width)
            if is_major:
                label = str(gx)
                bbox = draw.textbbox((0, 0), label, font=font)
                tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
                tx = min(max(lx + 3, 2), max(2, w - tw - 6))
                draw.rectangle([tx - 2, 2, tx + tw + 4, 6 + th], fill=(0, 0, 0, 190))
                draw.text((tx + 1, 3), label, fill=(0, 255, 255, 255), font=font)

    start_y = (oy // minor_step) * minor_step
    for gy in range(start_y, oy + h + 1, minor_step):
        ly = gy - oy
        if 0 <= ly < h:
            is_major = (gy % major_step == 0)
            color = (0, 255, 255, 160) if is_major else (255, 255, 0, 75)
            width = 2 if is_major else 1
            draw.line([(0, ly), (w - 1, ly)], fill=color, width=width)
            if is_major:
                label = str(gy)
                bbox = draw.textbbox((0, 0), label, font=font)
                tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
                ty = min(max(ly + 3, 2), max(2, h - th - 6))
                draw.rectangle([2, ty - 2, 8 + tw, ty + th + 4], fill=(0, 0, 0, 190))
                draw.text((5, ty + 1), label, fill=(0, 255, 255, 255), font=font)

    return Image.alpha_composite(out, overlay).convert("RGB")


def cmd_devices(_args):
    devices = list_adb_devices()
    if not devices:
        print("No ADB devices attached.")
        return
    for serial, state, info in devices:
        size_info = ""
        if state == "device":
            try:
                sz = run_adb(serial, ["shell", "wm", "size"]).strip().replace("\n", " ")
                size_info = f" [{sz}]"
            except Exception:
                pass
        print(f"{serial}\t{state}{size_info}\t{info}")


def cmd_setup(args):
    device = resolve_device(args.device)
    os.makedirs(args.work_dir, exist_ok=True)

    orig_timeout = run_adb(device, ["shell", "settings", "get", "system", "screen_off_timeout"]).strip()
    timeout_file = os.path.join(args.work_dir, "orig_timeout.txt")
    if orig_timeout.isdigit():
        with open(timeout_file, "w", encoding="utf-8") as f:
            f.write(orig_timeout)
        print(f"SAVED orig screen_off_timeout={orig_timeout} -> {timeout_file}")

    if args.timeout_ms:
        run_adb(device, ["shell", "settings", "put", "system", "screen_off_timeout", str(args.timeout_ms)])
        print(f"SET temporary screen_off_timeout={args.timeout_ms}")

    dex_dir = args.dex_dir or args.work_dir
    clip_dex = os.path.join(dex_dir, "clipset.dex")
    drag_dex = os.path.join(dex_dir, "touchdrag.dex")
    if not (os.path.isfile(clip_dex) and os.path.isfile(drag_dex)):
        try:
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            import build_dex
            build_dex.build_all(dex_dir)
        except Exception as exc:
            print(f"WARN: Could not build .dex helpers automatically ({exc}). Push prebuilt clipset.dex/touchdrag.dex manually if needed.", file=sys.stderr)
            return

    run_adb(device, ["push", clip_dex, REMOTE_CLIPSET])
    run_adb(device, ["push", drag_dex, REMOTE_TOUCHDRAG])
    print(f"PUSHED {REMOTE_CLIPSET} and {REMOTE_TOUCHDRAG} to {device}")


def cmd_cap(args):
    device = resolve_device(args.device)
    os.makedirs(args.work_dir, exist_ok=True)
    png_bytes = run_adb(device, ["exec-out", "screencap", "-p"], binary=True)
    raw_path = os.path.join(args.work_dir, f"{args.name}.png")
    with open(raw_path, "wb") as f:
        f.write(png_bytes)
    img = Image.open(raw_path)
    w, h = img.size
    font_sz = max(18, min(28, int(max(w, h) * 0.008)))
    grid_img = draw_grid(img, 0, 0, major_step=200, minor_step=100, font_size=font_sz)
    grid_path = os.path.join(args.work_dir, f"{args.name}_grid.png")
    grid_img.save(grid_path)
    print(f"SAVED {raw_path} ({w}x{h}) -> {grid_path}")


def cmd_crop(args):
    raw_path = os.path.join(args.work_dir, f"{args.name}.png")
    img = Image.open(raw_path)
    w, h = img.size
    x1 = max(0, min(args.x1, w))
    y1 = max(0, min(args.y1, h))
    x2 = max(x1 + 1, min(args.x2, w))
    y2 = max(y1 + 1, min(args.y2, h))
    cropped = img.crop((x1, y1, x2, y2))
    step = args.step
    grid_img = draw_grid(cropped, ox=x1, oy=y1, major_step=step, minor_step=max(25, step // 2), font_size=18)
    out_path = os.path.join(args.work_dir, f"{args.out}.png")
    grid_img.save(out_path)
    print(f"CROPPED ({x1},{y1})-({x2},{y2}) -> {out_path} ({grid_img.size[0]}x{grid_img.size[1]})")


def cmd_tap(args):
    device = resolve_device(args.device)
    run_adb(device, ["shell", "input", "tap", str(args.x), str(args.y)])
    print(f"TAP {args.x} {args.y}")
    if args.wait > 0:
        time.sleep(args.wait)


def cmd_press(args):
    device = resolve_device(args.device)
    run_adb(device, ["shell", "input", "swipe", str(args.x), str(args.y), str(args.x), str(args.y), str(args.dur)])
    print(f"PRESS {args.x} {args.y} ({args.dur}ms)")
    if args.wait > 0:
        time.sleep(args.wait)


def cmd_swipe(args):
    if args.x1 < 120:
        print(f"WARN: swipe starts near left edge (x1={args.x1} < 120), may trigger OEM sidebar/back gesture.", file=sys.stderr)
    device = resolve_device(args.device)
    run_adb(device, ["shell", "input", "swipe", str(args.x1), str(args.y1), str(args.x2), str(args.y2), str(args.dur)])
    print(f"SWIPE {args.x1} {args.y1} -> {args.x2} {args.y2} ({args.dur}ms)")
    if args.wait > 0:
        time.sleep(args.wait)


def cmd_longdrag(args):
    if args.x1 < 120:
        print(f"WARN: longdrag starts near left edge (x1={args.x1} < 120), may trigger OEM sidebar/back gesture.", file=sys.stderr)
    device = resolve_device(args.device)
    out = run_adb(
        device,
        ["shell", f"CLASSPATH={REMOTE_TOUCHDRAG} app_process /system/bin TouchDrag {args.x1} {args.y1} {args.x2} {args.y2} {int(args.hold * 1000)} {args.move_ms}"],
    )
    print(f"LONGDRAG ({args.x1},{args.y1})->({args.x2},{args.y2}) hold={args.hold}s -> {out.strip()}")
    if args.wait > 0:
        time.sleep(args.wait)


def cmd_clip(args):
    if args.s != args.s.strip():
        print("WARN: blueprint code contains leading/trailing whitespace!", file=sys.stderr)
    device = resolve_device(args.device)
    out = run_adb(device, ["shell", f"CLASSPATH={REMOTE_CLIPSET}", "app_process", "/system/bin", "ClipSet", args.s])
    print(out.strip())
    if args.wait > 0:
        time.sleep(args.wait)


def cmd_key(args):
    device = resolve_device(args.device)
    run_adb(device, ["shell", "input", "keyevent", str(args.code)])
    print(f"KEY {args.code}")
    if args.wait > 0:
        time.sleep(args.wait)


def cmd_extract_frames(args):
    try:
        import cv2
    except ImportError as exc:
        raise SystemExit("ERROR: opencv-python-headless is required for extract-frames (`pip install opencv-python-headless`).") from exc

    os.makedirs(args.work_dir, exist_ok=True)
    cap = cv2.VideoCapture(args.video)
    if not cap.isOpened():
        raise SystemExit(f"ERROR: Could not open video: {args.video}")

    timestamps = [float(x.strip()) for x in args.timestamps.split(",") if x.strip()]
    for ts in timestamps:
        cap.set(cv2.CAP_PROP_POS_MSEC, ts * 1000.0)
        ok, frame = cap.read()
        if not ok or frame is None:
            print(f"WARN: Failed to read frame at {ts}s", file=sys.stderr)
            continue
        label = int(ts) if ts.is_integer() else ts
        out_path = os.path.join(args.work_dir, f"{args.prefix}_{label}s.jpg")
        cv2.imwrite(out_path, frame)
        print(f"FRAME {ts}s -> {out_path}")
    cap.release()


def cmd_cleanup(args):
    device = resolve_device(args.device)
    run_adb(device, ["shell", "rm", "-f", REMOTE_CLIPSET, REMOTE_TOUCHDRAG])
    print(f"REMOVED {REMOTE_CLIPSET} and {REMOTE_TOUCHDRAG}")

    restore_ms = args.timeout_ms
    timeout_file = os.path.join(args.work_dir, "orig_timeout.txt")
    if restore_ms is None and os.path.isfile(timeout_file):
        with open(timeout_file, "r", encoding="utf-8") as f:
            val = f.read().strip()
        if val.isdigit():
            restore_ms = int(val)

    if restore_ms is not None:
        run_adb(device, ["shell", "settings", "put", "system", "screen_off_timeout", str(restore_ms)])
        cur = run_adb(device, ["shell", "settings", "get", "system", "screen_off_timeout"]).strip()
        print(f"RESTORED screen_off_timeout={cur}")
    else:
        print("INFO: No orig_timeout.txt or --timeout-ms specified; screen_off_timeout left unchanged.")


def main():
    parser = argparse.ArgumentParser(description="Pure-vision + ADB automation helper for Arknights: Endfield.")
    parser.add_argument("-s", "--device", default=None, help="Target ADB serial or ip:port (or set ENDFIELD_ADB_DEVICE)")
    parser.add_argument("--work-dir", default=os.path.join(os.getcwd(), ".work"), help="Directory for screenshots/crops")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("devices", help="List attached ADB devices").set_defaults(func=cmd_devices)

    p_setup = sub.add_parser("setup", help="Save timeout and push clipset.dex / touchdrag.dex")
    p_setup.add_argument("--timeout-ms", type=int, default=600000, help="Temporary screen_off_timeout in ms")
    p_setup.add_argument("--dex-dir", default=None, help="Directory containing/receiving .dex files")
    p_setup.set_defaults(func=cmd_setup)

    p_cap = sub.add_parser("cap", help="Capture screenshot + coordinate grid")
    p_cap.add_argument("name")
    p_cap.set_defaults(func=cmd_cap)

    p_crop = sub.add_parser("crop", help="Crop captured screenshot with fine coordinate grid")
    p_crop.add_argument("name")
    p_crop.add_argument("x1", type=int)
    p_crop.add_argument("y1", type=int)
    p_crop.add_argument("x2", type=int)
    p_crop.add_argument("y2", type=int)
    p_crop.add_argument("out")
    p_crop.add_argument("step", nargs="?", type=int, default=50)
    p_crop.set_defaults(func=cmd_crop)

    p_tap = sub.add_parser("tap", help="Tap coordinate")
    p_tap.add_argument("x", type=int)
    p_tap.add_argument("y", type=int)
    p_tap.add_argument("wait", nargs="?", type=float, default=0.8)
    p_tap.set_defaults(func=cmd_tap)

    p_press = sub.add_parser("press", help="Short hold tap via swipe-in-place")
    p_press.add_argument("x", type=int)
    p_press.add_argument("y", type=int)
    p_press.add_argument("dur", nargs="?", type=int, default=150)
    p_press.add_argument("wait", nargs="?", type=float, default=0.8)
    p_press.set_defaults(func=cmd_press)

    p_swipe = sub.add_parser("swipe", help="Drag/pan via adb input swipe")
    p_swipe.add_argument("x1", type=int)
    p_swipe.add_argument("y1", type=int)
    p_swipe.add_argument("x2", type=int)
    p_swipe.add_argument("y2", type=int)
    p_swipe.add_argument("dur", nargs="?", type=int, default=450)
    p_swipe.add_argument("wait", nargs="?", type=float, default=0.8)
    p_swipe.set_defaults(func=cmd_swipe)

    p_ld = sub.add_parser("longdrag", help="Single-stream hold + drag via TouchDrag.dex")
    p_ld.add_argument("x1", type=int)
    p_ld.add_argument("y1", type=int)
    p_ld.add_argument("x2", type=int)
    p_ld.add_argument("y2", type=int)
    p_ld.add_argument("hold", nargs="?", type=float, default=0.3)
    p_ld.add_argument("move_ms", nargs="?", type=int, default=450)
    p_ld.add_argument("wait", nargs="?", type=float, default=0.6)
    p_ld.set_defaults(func=cmd_longdrag)

    p_clip = sub.add_parser("clip", help="Set Android clipboard cleanly via ClipSet.dex")
    p_clip.add_argument("s")
    p_clip.add_argument("wait", nargs="?", type=float, default=0.3)
    p_clip.set_defaults(func=cmd_clip)

    p_key = sub.add_parser("key", help="Send Android keyevent (e.g. 46 for KEYCODE_R)")
    p_key.add_argument("code")
    p_key.add_argument("wait", nargs="?", type=float, default=0.5)
    p_key.set_defaults(func=cmd_key)

    p_vid = sub.add_parser("extract-frames", help="Extract keyframes from local guide video")
    p_vid.add_argument("video")
    p_vid.add_argument("timestamps", help="Comma-separated timestamps in seconds, e.g. 72,82,91,95")
    p_vid.add_argument("prefix", nargs="?", default="vid")
    p_vid.set_defaults(func=cmd_extract_frames)

    p_clean = sub.add_parser("cleanup", help="Remove temporary .dex helpers and restore screen timeout")
    p_clean.add_argument("--timeout-ms", type=int, default=None, help="Explicit timeout ms to restore")
    p_clean.set_defaults(func=cmd_cleanup)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
