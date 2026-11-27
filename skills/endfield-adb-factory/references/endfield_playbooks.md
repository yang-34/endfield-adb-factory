# Endfield ADB Deployment Playbook & Troubleshooting Reference

Field-tested mechanics, guardrails, and coordinate heuristics for deploying *Arknights: Endfield* (《明日方舟：终末地》) factory blueprints on Android via standard ADB + visual inspection.

---

## 1. Visual Targeting Rules

- **Landscape Grid Scale**: On ~3136x1440 phones at default top-down (`俯视`) zoom, **1 ground tile ≈ 48 px** (`~3.3%` of screen height). Scale linearly on 1080p/720p displays (`~36 px` / `~24 px` per tile).
- **Golden Rule of Floating Buttons (`crop` before `tap`)**: Floating `X` / `🔄` / `✓` circles and multi-port manifold inlets sit close together and shift with placement position. **Never guess coordinates from a full-screen 200px grid**; run `adb_ui.py crop <name> x1 y1 x2 y2 <out> 50` first and read exact 50px grid centers.
- **Avoid OEM Sidebars / Back Gestures**: Never begin `swipe` or `longdrag` near `x < 120` (ideally keep `x >= 200`); Android OEM skins (ColorOS/HyperOS/OriginOS) intercept edge drags as sidebar or back navigation.
- **Collapse Toolbar When Panning**: The bottom build toolbar (`y ≈ 1100..1350`) absorbs map pan drags. Collapse it (`vv`) or start pan swipes above `y = 950`.

---

## 2. Clipboard Blueprint Import (`ClipSet.dex`)

- **Never use `adb shell input text` for blueprint codes**: Android CJK IMEs (e.g., WeType, Gboard Pinyin, Sogou) frequently drop digits (`0`, `1`) or scramble hardware-keyboard keyevents.
- **Standard Flow**:
  1. Strip all leading/trailing whitespace and newlines from every blueprint string (game rejects codes with trailing spaces/LF).
  2. Push the code via `adb_ui.py clip <CODE>` (`ClipSet.dex` invokes `IClipboard.setPrimaryClip`).
  3. Open `蓝图 -> 共享蓝图 -> 导入蓝图`, tap the text input field, then tap the **in-game `粘贴` button** (`Paste`) -> verify preview dimensions -> `保存`.

---

## 3. Box-Select Clearing & `TouchDrag.dex`

- Calling `adb shell input draganddrop` or separate `input motionevent DOWN/MOVE/UP` commands resets `downTime` between shell calls, which Endfield interprets as **panning the camera** rather than box-selecting.
- **Solution**: In `工具箱 -> 批量操作` (`//批量选择模式`), use `adb_ui.py longdrag x1 y1 x2 y2 0.9` (`TouchDrag.java` injects a single `downTime` stream via `IInputManager.injectInputEvent`) to box-select stray conveyors/devices and tap `收纳设备` (losslessly returning items to warehouse without destroying inventory).

---

## 4. Camera Orientation & Blueprint Alignment

- Rotate top-down view with the left-side `转视角` button (90° per tap) to match the creator's video orientation (e.g., keeping river canals at bottom and gas/ore vents on a fixed edge).
- **Check Boundary Overlap Before Placing**:
  - Moving the `次级核心` flush to an unused corner frees continuous `60×60` sub-zone area.
  - Even 1 hidden `1×1` stray belt tile under old machines triggers `与其他设备有重叠` (red aura). Inspect with `crop`, stash stray tiles with `longdrag`, then align the blueprint until **solid blue** (`可放置`).
- **Missing Devices Pre-check**: Verify required facilities exist in `设备列表` / warehouse (craft or craft-on-place if prompt shows `将消耗当前拥有的材料制造设备并放置`).

---

## 5. Building Rotation & River Pumps (`水泵`)

- **Rotation**: When tapping the floating `🔄` circle fails (0ms `input tap` is sometimes ignored by floating preview icons), send **`adb_ui.py key 46`** (`KEYCODE_R`), which reliably rotates the active preview **90° clockwise** per keypress. (Or use `adb_ui.py press x y 150` on exact `crop`-verified button centers.)
- **Water Pump Placement**:
  - Pump body must stay on concrete/bank (`在液体中无法放置` if too far over water) while its intake arm extends across the water lip (`水泵的取水管没有接触液体或容器` if too far back).
  - Toggle `连续放置` (top-left checkbox) when placing 4–5 river pumps in a row, then disable `连续放置` or tap `X` immediately after the last pump.

---

## 6. Orthogonal Pipe Routing Rules (`管道`)

1. **Do Not Pan Past the Active Tip**: When pulling long pipes across screens, pan the camera in controlled `~600px` steps so the active white bracket `[v]` / `[>]` remains inside `y = 200..1150`. Dragging a pipe clipped under top/bottom HUD bars grabs the map instead of the endpoint.
2. **Enforce >= 2-Tile Lane Spacing**: Parallel pipes placed only 1 tile apart may auto-snap or merge into an adjacent existing pipe. Leave >= 1 empty tile (`>= 90–100px` center-to-center) between parallel lanes.
3. **Enter Ports Straight & Orthogonal**: Align the pipe onto the **exact target row `y` (for side ports) or column `x` (for top/bottom ports)** at least 1–2 tiles away, verify alignment, then drag **straight** into the port. Attempting to snap into a left-facing port by dropping vertically from above fails even when coordinates appear adjacent.
4. **Recovering from `与其他设备有重叠` (1 Tile Overshoot)**: If a pipe snaps 1 tile too deep into a manifold or machine body (red pipe + `与其他设备有重叠`), pull back **1 tile (~48px)** along the approach axis with `longdrag` until both `与其他设备有重叠` and `管道末端无连接` disappear, then tap `✓`.
5. **No Unintended T-Branches**: Endfield disallows branching off a straight segment mid-pipe without a `管道分流器`. Draw dedicated 1-to-1 pipes from each pump outlet unless a splitter/combiner is part of the blueprint.

---

## 7. Status Icon Diagnostic Table

| Icon / State | Meaning | Action |
| :--- | :--- | :--- |
| Red `🚫` on pump | Either no pipe attached yet, or downstream manifold/buffer is full (back-pressure while consumer idle) | Check pipe connection; if already flowing, check downstream water/power consumers |
| Orange `🔌` on machine | Machine outside power coverage radius | Place an `息壤供电桩` (or `中继器`) within ~5–6 tiles on open grass/bank; ensure it doesn't overlap pipes |
| Blue `Zzz` on machine | Idle / paused waiting for input material or output clearance | Trace belts/pipes upstream to verify ore, seeds, gas, water, or power |
| Top HUD `电力 < 100%` | Power grid overloaded | Add `热能池` / generators before continuing |
| `阻塞` inside `暗管入口` | Underground buffer full (`~250`) because downstream blueprint machines haven't started consuming | Normal before final water/power connection; clears once factory runs |
