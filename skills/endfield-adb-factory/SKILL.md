---
name: endfield-adb-factory
description: >-
  Pure-vision + standard ADB automation workflow for deploying Arknights: Endfield
  (明日方舟：终末地) factory blueprints on Android devices. Use when the user asks to
  import blueprint codes, extract layout frames from a guide video, place base/factory
  blueprints, wire gas/water pipes and power pylons, or verify end-to-end production
  on an Android phone via ADB without game memory or file modifications.
---

# Endfield ADB Factory Deployment

Deploy *Arknights: Endfield* blueprints cleanly using only screen captures (`screencap`) and standard Android input/ADB shell helpers—never patch game files, APKs, or memory.

Always read [references/endfield_playbooks.md](./references/endfield_playbooks.md) before routing pipes or placing rotated facilities.

## Scripts & Helpers

- Main CLI: [scripts/adb_ui.py](./scripts/adb_ui.py) (`--device` / `ENDFIELD_ADB_DEVICE`, `--work-dir`)
- DEX compiler: [scripts/build_dex.py](./scripts/build_dex.py)
- Android sources: [scripts/android/ClipSet.java](./scripts/android/ClipSet.java), [scripts/android/TouchDrag.java](./scripts/android/TouchDrag.java)

---

## Workflow

### Phase 0: Device Selection & Setup
1. Identify the exact target phone first:
   ```bash
   python scripts/adb_ui.py devices
   ```
   Always pass `-s <serial_or_ip:port>` (or export `ENDFIELD_ADB_DEVICE`) whenever more than one device is attached—never guess a device.
2. Save the device's original `screen_off_timeout` and push `clipset.dex` + `touchdrag.dex` to `/data/local/tmp/`:
   ```bash
   python scripts/adb_ui.py -s <DEVICE> setup --timeout-ms 600000
   ```
   (If prebuilt `.dex` files aren't cached, `setup` compiles them automatically using `build_dex.py`.)
3. If the user provides a local guide video, extract keyframes around pipe/pump/pylon explanations:
   ```bash
   python scripts/adb_ui.py extract-frames "<VIDEO_PATH>" "72,82,91,95" vid
   ```

### Phase 1: Prerequisites & Orientation Audit
Capture the game screen (`cap`) and verify before modifying the base:
1. Target region, stage/tech-tree prerequisites, warehouse ore supply, and available power margin (`< 100%` means overloaded—fix power first).
2. In Top-Down View (`俯视`), align camera rotation via `转视角` to match the blueprint's orientation (e.g., river edge and vents on expected sides).

### Phase 2: Lossless Blueprint Import
For each clean blueprint code (**zero leading/trailing spaces or newlines**):
1. `python scripts/adb_ui.py -s <DEVICE> clip "<CODE>"`
2. Open `蓝图 -> 共享蓝图 -> 导入蓝图`, tap the text box, and tap the **in-game Paste (`粘贴`) button** (never use `adb input text`, which loses digits under CJK IMEs).
3. Inspect dimension/preview and save cleanly.

### Phase 3: Clear & Place Blueprint
1. Check required device counts against inventory; craft missing buildings if needed.
2. If old temporary belts/devices block placement, enter `工具箱 -> 批量操作` and use `longdrag` (single-stream `TouchDrag.dex`) to box-select and **stash** (`收纳设备`)—never bulk-destroy unrelated bases.
3. Align the blueprint flush to the target corner/boundary. If `与其他设备有重叠` persists, `crop` the overlapping corner for hidden `1×1` stray belts/pipes, stash them, verify the aura turns **solid blue**, and confirm placement.

### Phase 4: Wire Peripherals (Pumps, Pylons & Pipes)
1. **Crop first**: Run `adb_ui.py crop` around every manifold inlet, pump outlet, and floating `X / 🔄 / ✓` button group before tapping or dragging.
2. **Place pumps & power**:
   - Rotate previews with `adb_ui.py -s <DEVICE> key 46` (`KEYCODE_R`) if floating `🔄` taps do not trigger.
   - Power peripheral pumps and edge machines (check for any orange `🔌` icon on blueprint corners) using `息壤供电桩`.
3. **Route 1-to-1 non-crossing pipes**:
   - Pan incrementally while keeping the active endpoint `[v]/[>]` inside `y = 200..1150`.
   - Keep `>= 2` tiles spacing between parallel pipe lanes.
   - Align orthogonally onto the exact inlet row/column BEFORE dragging straight into the port.
   - Pull back 1 tile along the approach axis if `与其他设备有重叠` appears, and confirm (`✓`) only when both red overlap and yellow `管道末端无连接` warnings disappear.

### Phase 5: End-to-End Production Verification
1. Exit build mode and open the blueprint's output/supply terminal (e.g., `重建供应端口`).
2. Verify status shows active production (`生产中`), target materials arriving, and record current progress (`cap verify1`).
3. Wait 25–30 seconds and capture again (`cap verify2`): confirm reconstruction/output count **visibly increased**, top HUD power remains below max (`100%`), and overview shows zero unexpected `🔌` or `Zzz` stops.

### Phase 6: Device Cleanup
Always clean temporary device helpers and restore the original screen timeout:
```bash
python scripts/adb_ui.py -s <DEVICE> cleanup
```
Verify `cleanup` prints the restored `screen_off_timeout` matching `.work/orig_timeout.txt`.
