# Endfield ADB Deployment Playbook & Troubleshooting Reference

Field-tested mechanics, guardrails, and coordinate heuristics for deploying *Arknights: Endfield* (《明日方舟：终末地》) factory blueprints on Android via standard ADB + visual inspection.

---

## 1. Visual Targeting Rules

- **Landscape Grid Scale Varies with Zoom**: On ~3136x1440 phones in top-down (`俯视`) view, **1 ground tile ≈ 48 px** at default zoom, and scales up to **~64–75 px** when zoomed in. Never hardcode pixel offsets across camera zooms—always measure the actual tile pitch on a `crop` before computing 1-tile moves.
- **Golden Rule of Floating Buttons (`crop` before `tap`/`press`)**: Floating `X` / `🔄` / `✓` circles sit close together and shift with every preview move. Guessing floating `✓` from a full-screen 200px grid caused a **~100px miss** into the gap between `↻` and `✓`. Always run `adb_ui.py crop <name> x1 y1 x2 y2 <out> 50` first and call `adb_ui.py press x y 120` on the exact 50px-grid center.
- **Avoid Tapping Top-Left `弱化显示`**: Tapping `弱化显示` near top HUD icons easily misfires into region/plan tabs (`地区建设` / `武陵工业计划`). Enter X-ray pipe/port overlay cleanly via the bottom-right blue cylinder quick button (`Pipe` mode) instead.
- **Avoid OEM Sidebars / Back Gestures**: Never begin `swipe` or `longdrag` near `x < 120` (ideally keep `x >= 200`); Android OEM skins (ColorOS/HyperOS/OriginOS) intercept edge drags as sidebar or back navigation.
- **Collapse Toolbar When Panning or Selecting Lower Machines**: The bottom build toolbar (`y ≈ 1050..1350`) absorbs map pan drags and covers lower-third devices/ports. Collapse it (`vv`) or start pan swipes inside `y = 200..950`.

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

- **Rotation**: Prefer **`adb_ui.py press <x> <y> 120`** on the **`crop`-verified floating `🔄` button** (**90° clockwise per tap**) — it works universally across machines and logistics pieces. Note that **`adb_ui.py key 46` (`KEYCODE_R`) does NOT rotate all logistics buildings** (observed as a no-op on `管道汇流器`, whereas floating `🔄` rotated it reliably). Always inspect a `crop` after rotating to confirm port arrows (`|▶` / `▲` / `◀|`) before tapping `✓`.
- **Water Pump Placement**:
  - Pump body must stay on concrete/bank (`在液体中无法放置` if too far over water) while its intake arm extends across the water lip (`水泵的取水管没有接触液体或容器` if too far back).
  - Toggle `连续放置` (top-left checkbox) when placing 4–5 river pumps in a row, then disable `连续放置` or tap `X` immediately after the last pump.

---

## 6. Orthogonal Pipe Routing Rules (`管道`)

1. **Keep the Entire Route Inside `y = 200..1050` (Avoid Edge Auto-Pan)**: When pulling long pipes, pan first so source, corridor, and target port all stay inside `y = 200..1050`. Dragging an active endpoint into the bottom edge/HUD (`y > 1150`) triggers unexpected camera **auto-pan**, causing subsequent chained `longdrag`s to drag pipes blindly across unrelated machines (`与其他设备有重叠`).
2. **Enforce >= 2-Tile Lane Spacing**: Parallel pipes placed only 1 tile apart may auto-snap or merge into an adjacent existing pipe. Leave >= 1 empty tile (`>= 90–100px` center-to-center) between parallel lanes.
3. **Enter Ports Straight & Orthogonal**: Align the pipe onto the **exact target row `y` (for side ports) or column `x` (for top/bottom ports)** at least 1–2 tiles away, verify alignment, then drag **straight** into the port. Attempting to snap into a left-facing port by dropping vertically from above fails even when coordinates appear adjacent.
4. **Recovering from `与其他设备有重叠` (1 Tile Overshoot)**: If a pipe snaps 1 tile too deep into a manifold or machine body (red pipe + `与其他设备有重叠`), pull back **1 tile** along the approach axis with `longdrag` until both `与其他设备有重叠` and `管道末端无连接` disappear, then tap `✓`.
5. **No Unintended T-Branches**: Endfield disallows branching off a straight segment mid-pipe without a `管道分流器`/`管道汇流器`. Draw dedicated 1-to-1 pipes unless a splitter/merger is explicitly needed.
6. **X-Ray Port & Liquid-Type Audit Before Moving Facilities**: Before relocating a `废料处理机` or tapping an existing bridge stub, always enter Pipe X-ray mode and `crop` the machine to verify **pipe color** (blue = clean water vs purple = waste liquid) and **true output side**. Connecting a clean-water bridge stub into a `废料处理机` triggers `非污水或废液废气无法进行处理` while leaving the true smelter waste port blocked (`🚫`).
7. **`收纳` vs `收纳整条产线`, and 1-Tile Shift + `管道汇流器` Merge Pattern**:
   - In a pipe tile's modal, `收纳` stashes only **one tile** (safe for trimming 1–2 elbow stubs while keeping the upstream line intact), whereas `收纳整条产线` stashes the entire connected segment at once (verify `总长度` first—great for clearing a dead severed run cleanly).
   - When adjacent upstream machines leave `< 1` full grid tile between corners (`< ~60–64px`), forcing a merger into that narrow gap fails. Instead, shift a downstream `废料处理机` by 1 tile onto open bank/grass, rotate its inlet toward the open corridor (`▲`), and snap a `管道汇流器` (`↑`) directly onto its mouth to merge two smelters cleanly with zero crossings.
8. **Conveyor/Pipe Straightening (`裁弯取直`) to Free `2×2` Pylon Pockets & Outer Pier Pylons**:
   - When a `2×2` `息壤供电桩` cannot fit beside an unpowered machine (e.g., `配件机 #2`) because of stair-stepped/zig-zag belts or multi-bend detour loops, do not force pylons into sub-2-tile gaps or wrap complex outer arches around them. Instead, enter `//批量选择模式`, box-select (`longdrag`) and stash only the zig-zag/detour segment, re-pull a clean 90° L-turn hugging the outer edge, and drop the `息壤供电桩` cleanly into the newly freed `2×2` grass pocket.
   - `息壤供电桩` can also be placed on outer concrete piers outside the yellow sub-zone border to cover southern peripheral machines (`种植机`/`采种机`) with a single pylon.

---

## 7. Status Icon Diagnostic Table

| Icon / State | Meaning | Action |
| :--- | :--- | :--- |
| Red `🚫` on pump / smelter | Missing pipe, full `50/50` waste-liquid back-pressure (`阻塞`), or full downstream manifold while consumer idle | Open machine modal to inspect `输出/废水`; in Pipe X-ray mode trace waste outlet to `废料处理机` |
| Orange `🔌` on machine | Machine outside power coverage radius | Place a `供电桩` / `息壤供电桩` within ~5–6 tiles on open grass/bank (crop preview `✓` before confirming) |
| Blue `Zzz` + `非污水或废液废气无法进行处理` | `废料处理机` wired to clean water instead of waste liquid | Stash wrong stub (`收纳`), verify purple vs blue pipes in Pipe X-ray mode, and reconnect true waste outlet |
| Blue `Zzz` on machine | Idle / paused waiting for input material or output clearance | Trace belts/pipes upstream to verify ore, seeds, gas, water, or waste drainage |
| Top HUD `电力 < 100%` | Power grid overloaded | Add `热能池` / generators or stash redundant idle `废料处理机` (`-50W`) before continuing |
| `重建供应端口` shows `进度缓慢` | Primary line running, but parallel sub-branch (e.g. 1 of 3 `配件机`) is unpowered (`🔌`) or starved | Patrol downstream `配件机`/`封装机` for stray `🔌`/`Zzz` icons if higher throughput is desired |
| `阻塞` inside `暗管入口` | Underground buffer full (`~250`) because downstream blueprint machines haven't started consuming | Normal before final water/power connection; clears once factory runs |

---

## 8. Staged Blueprint Upgrade & Stall Diagnosis (`分阶段升级断产排障`)

When deploying a multi-stage blueprint (e.g., Stage 1 -> Stage 2 `重建禁区二阶段`):

1. **Buffer Masking Trap**: Stashing partial Stage-1 blocks often severs waste-liquid drain pipes on retained upstream `精炼炉`s. Residual belt buffers keep Stage 2 running briefly (for example, climbing to `80/28000` before `进度停滞`), masking the upstream blockage during a short initial check.
2. **Upstream-to-Downstream Audit**: Whenever a supply port stalls after initial progress:
   - Inspect the stalled consumer (`封装机`) to identify which input item is `0` or starved.
   - Trace backward (`配件机` -> `明晦炉` -> `精炼炉`) until you hit the first bottleneck—commonly a retained `精炼炉` showing solid output `0` + waste liquid `50/50 阻塞` (`🚫`).
   - Switch to Pipe X-ray mode, identify true waste outlets vs water bridges, merge or re-route into `废料处理机`, and verify with **two** `重建供应端口` snapshots separated by `30–45s` *after* clearing initial back-pressure.
