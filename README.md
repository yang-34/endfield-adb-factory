# endfield-adb-factory

纯视觉识别 + 标准 ADB 驱动的《明日方舟：终末地》基建蓝图全自动部署 **Agent Skill / Plugin**。

> Pure-vision + standard ADB AI agent skill for importing and deploying *Arknights: Endfield* factory blueprints on Android — **no root, no memory injection, no game file modification**.

---

## 核心特性 (Features)

- **零侵入全自动触控**：仅使用标准 ADB `screencap` 与系统输入事件（类似 MAA / MaaEnd 的视觉+触控模型），不修改任何游戏文件或内存。
- **Android 10–16 无损剪贴板注入 (`ClipSet.dex`)**：解决中文输入法下 `adb shell input text` 吞掉蓝图码字符（尤其是 `0`/`1`）的痛点，配合游戏内原生「粘贴」按钮 100% 无损导入蓝图码。
- **单事件流长按拖拽 (`TouchDrag.dex`)**：通过 `IInputManager.injectInputEvent` 保持连续 `downTime`，解决原生 `adb input draganddrop` 误触成平移地图的问题，稳定实现「批量框选收纳」与「管道端点拖动」。
- **高精度网格截图 + 局部裁剪 (`cap` / `crop`)**：自动叠加以 `200px`/`100px`（`crop` 支持 `50px`）为单位的坐标系网格，精准对齐 `水泵`、`气体收集泵`、`多口暗管入口` 及浮层 `X / 🔄 / ✓` 按钮。
- **避坑经验固化 (`references/endfield_playbooks.md`)**：沉淀了一阶段与二阶段真机部署的全部踩坑经验，涵盖 `crop` 50px 浮层定位、Pipe X 光模式色标/端口核验、防 `y > 1150` 自动滚屏误拖、浮动 `↻` 万能旋转（`KEYCODE_R` 对部分物流件无效）、防全面屏侧边栏误触 (`x >= 120`)、无线 ADB 断连重连、`管道汇流器` 1 格腾挪合流、以及分阶段升级 `80/28000` 断产排障 SOP。
- **攻略视频关键帧抽取 (`extract-frames`)**：可直接从本地攻略视频抽取关键时间戳截图，辅助 AI 对照外围管线与供电桩布局。

---

## 实测效果展示 (Real-Device Deployment Showcase)

以下截图均来自真机纯视觉识别 + 标准 ADB 全自动施工现场（已裁剪底部 UID 栏），完整展示了 **武陵・旧水坝工业区（一阶段）** 与 **武陵・北部禁区（二阶段停滞排障与合流恢复）** 的全流程：

| 1. 一阶段：左侧 4 条息壤气并行接入（互不交叉） | 2. 一阶段：底部 5 路河道水管 + AI 巡检补建供电桩 |
| :---: | :---: |
| ![4 parallel Xirang gas pipes](docs/images/01_gas_pipes.jpg) | ![5 water pipes and auto-added left power pylon](docs/images/02_water_and_overview.jpg) |
| 4 座气体收集泵按独立通道正交接入 `多口暗管入口`，消除全部断连红标。 | 5 路河道水泵 1 对 1 零交叉接入蓝图；AI 巡检发现最左种植机缺电（🔌）并自动在旁补放 `息壤供电桩`。 |

| 3. 一阶段：`重建供应端口` 稳定增长至 `5990/20000` | 4. 50px 局部裁剪网格视觉定位示例 (`crop`) |
| :---: | :---: |
| ![Supply port producing and progress advancing](docs/images/03_supply_producing.jpg) | ![Fine 50px coordinate grid crop](docs/images/04_grid_crop_demo.jpg) |
| `铜封明晦元件` 持续入仓，建设进度从停滞的 `5720/20000` 实时爬升至 `5990/20000`。 | 遇到密集管口或浮层 `X / 🔄 / ✓` 按钮时自动局部裁剪，杜绝整图估算误差。 |

| 5. 二阶段：平移旋转 `废料处理机` + `管道汇流器` 疏通双精炼炉 | 6. 二阶段：打破 `80/28000` 停滞并持续增长至 `1240/28000` |
| :---: | :---: |
| ![Stage 2 waste processor shift and pipe merger fix](docs/images/05_stage2_merger_fix.jpg) | ![Stage 2 supply port recovering past 80/28000 to 1240/28000](docs/images/06_stage2_progress_1240.jpg) |
| AI 顺着下游断料逐级回溯至上游两台废液 `50/50 阻塞`（🚫）的 `精炼炉`，通过将南侧 `废料处理机` 北移 1 格并旋转朝南、正下方接入 `管道汇流器` 将双路紫色废液合流，瞬间恢复 `赤铜块 -> 阵列·晦` 供料。 | 疏通排液并核验电网为 `7555/9800 (100%)` 后，`铜封重装组件` 恢复稳定入仓，`北部建设` 打破 `80/28000` 停滞并经两次采样确认持续攀升至 `1200 -> 1240/28000`。 |

| 7. 二阶段全供电收官：裁弯取直 + 外沿补桩消除全部 `🔌` | |
| :---: | :---: |
| ![Stage 2 full power after belt straightening and pier pylon](docs/images/07_stage2_full_power.jpg) | |
| 南侧河岸桥墩补放 1 座 `息壤供电桩` 覆盖 `种植机 + 采种机`，并对 `配件机 #2` 西侧锯齿传送带做「裁弯取直」腾出 `2×2` 绿地补放 `息壤供电桩`，全厂 `🔌` 归零、电网 `7605/9800 (100%)`；`重建供应端口` 稳定「生产中」，`北部建设` 推进至 `6020 -> 6040/28000`（`63s` 间隔实测，预计 1 天后完成）。 | |

---

## 实战经验与踩坑复盘 (Field Lessons & Pitfalls)

以下是在一阶段从零部署与二阶段 `80/28000` 停产排障中总结出的硬核实战教训，均已同步固化进 [SKILL.md](skills/endfield-adb-factory/SKILL.md) 与 [endfield_playbooks.md](skills/endfield-adb-factory/references/endfield_playbooks.md)：

1. **分阶段升级的“前期缓冲假象”**：一阶段转二阶段收纳局部设备时，保留在上游的 `精炼炉` 排液管容易被连带断开；靠传送带余料，二阶段前期仍能跑出 `80/28000`，随后因上游废液 `50/50 阻塞`（`🚫`）全线停摆。**经验**：升级后务必逆流巡检保留设备的废液/废水出口，并在余料耗尽后做双窗口（间隔 30–45 秒）增长验收。
2. **未切 Pipe X 光核验端口与液种导致接错水路**：未先切入管道模式核验色标与端口朝向，误把精炼炉西侧蓝色水管桥接当作紫色废液口接进 `废料处理机`，触发 `非污水或废液废气无法进行处理`。**经验**：动管道或搬迁设备前必须先进入 Pipe X 光模式并 `crop` 核对液路颜色与真实出口。
3. **整图 `200px` 网格目测浮层 `✓` 会偏 ~100px**：受网格数字标签错觉与缩放倍率变化（默认 `~48px/格` 放大后可达 `~64–75px/格`）影响，整图估算浮层 `✓` 坐标会直接点进 `↻` 与 `✓` 之间的空隙而毫无反应。**经验**：涉及浮层 `X / ↻ / ✓` 一律先 `crop ... 50`，再用 `press x y 120` 点击 50px 网格正中心。
4. **`KEYCODE_R (46)` 并非对所有物流设备生效**：实战确认 `KEYCODE_R` 对 `管道汇流器` 无效；而 `crop` 精确定位后点按浮层 **`↻`**（每次顺时针 90°）对所有建筑与物流件均稳定生效。**经验**：旋转优先用 `press` 点浮层 `↻`，每次旋转后均用 `crop` 核对箭头方向再点 `✓`。
5. **拉管拖进 `y > 1150` 边缘会触发自动滚屏导致跨区重叠**：长距离拖拽管道时一旦进入底部 HUD 区（`y > 1150`），游戏会自动向下滚屏，后续连续 `longdrag` 会直接把管道拖到下方 `种植机 / 采种机` 上报 `与其他设备有重叠`。**经验**：拉管前先手动平移镜头，保证整条路径严格落在 `y = 200..1050` 安全区内；同时避开左上角 `弱化显示`，直接点右下角蓝色圆柱进管道视图。
6. **夹缝 `< 1` 格时用“1 格腾挪 + `管道汇流器`”优雅合流，并区分单格与整线收纳**：当 `精炼炉` 与 `明晦炉` 之间仅剩 ~40px 不足 1 格时，硬塞合流器必报重叠；将下方 `废料处理机` 向空地平移 1 格并旋转进液口朝南，在其正下方挂入向北合流的 `管道汇流器` 即可零交叉收编双路废液。裁剪多余弯头用单格 `收纳` 保留上游，清理报废死线用 `收纳整条产线`（先确认 `总长度`）。此外若供应端口提示 `进度缓慢`，多为下游并联 `配件机` 存在个别 `🔌` 缺电停机所致，巡检补桩即可提速。
7. **传送带/管道「裁弯取直」腾出 `2×2` 供电桩位 & 河岸外沿补桩**：当锯齿状折线或冗余绕行环导致 `配件机` 旁不足 `2×2` 空地时，不必硬挤窄缝或套多层外绕 U 弯——进入 `//批量选择模式` 框选收纳锯齿段并沿外沿重拉直角 `L` 弯，即可腾出完整 `2×2` 绿地直放 `息壤供电桩`；同时分区域黄线外的南侧河岸混凝土桥墩同样允许放置 `息壤供电桩`，单桩即可覆盖 `种植机 + 采种机`。

---

## 目录结构 (Repository Layout)

```text
endfield-adb-factory/
├── plugin.json                              # Antigravity Plugin 清单（也可单独抽取 skills/）
├── requirements.txt                         # Python 依赖（Pillow + 可选 opencv-python-headless）
├── LICENSE                                  # MIT License
└── skills/
    └── endfield-adb-factory/
        ├── SKILL.md                         # AI Agent 标准执行 SOP（6 阶段全流程）
        ├── references/
        │   └── endfield_playbooks.md        # 终末地移动端基建操作细则与排障指南
        └── scripts/
            ├── adb_ui.py                    # 统一视觉+ADB CLI（支持多设备防误触 & 无线自动重连）
            ├── build_dex.py                 # 跨平台编译 ClipSet.dex / TouchDrag.dex
            └── android/
                ├── ClipSet.java             # 系统剪贴板设置助手源码
                └── TouchDrag.java           # 单流长按拖拽助手源码
```

---

## 环境要求 (Prerequisites)

1. **Python 3.9+** 与依赖库：
   ```bash
   pip install -r requirements.txt
   ```
2. **ADB (`platform-tools`)**：确保终端可执行 `adb devices`，目标 Android 手机已开启「USB 调试」（使用无线调试需先 `adb connect <IP:PORT>`；部分机型如 ColorOS / HyperOS / OriginOS 需开启「USB 调试（安全设置）」以允许模拟点击与输入）。
3. **JDK 11+ 与 Android SDK Build-Tools**（仅首次编译 `clipset.dex` / `touchdrag.dex` 需要）：工具会按 `JAVA_HOME`、`ANDROID_HOME` / `ANDROID_SDK_ROOT` 与常见安装路径自动查找 `javac`、`android.jar` 和 `d8`。

---

## 快速上手 (Quick Start)

### 1. 作为 AI Agent Skill / Plugin 安装
- **Antigravity IDE**：将本仓库目录链接或复制到 `~/.gemini/config/plugins/endfield-adb-factory/`，或仅将 `skills/endfield-adb-factory/` 放到你的工作区 `.agents/skills/` 下。
- **Claude Code / Codex / Cursor / Gemini CLI**：将 `skills/endfield-adb-factory/` 复制到对应 Agent 的 `skills/` 目录中即可按 `SKILL.md` 触发。

### 2. 命令行直接体验工具链
```bash
# 查看已连接设备（多设备时必须通过 -s 指定目标，工具会拒绝盲猜设备）
python skills/endfield-adb-factory/scripts/adb_ui.py devices

# 初始化：备份手机熄屏时间、编译并推送 clipset.dex 与 touchdrag.dex
python skills/endfield-adb-factory/scripts/adb_ui.py -s <DEVICE_SERIAL_OR_IP> setup --timeout-ms 600000

# 截屏并生成带坐标网格的图片（输出在 ./.work/）
python skills/endfield-adb-factory/scripts/adb_ui.py -s <DEVICE_SERIAL_OR_IP> cap screen01

# 局部放大裁剪（50px 精细网格）
python skills/endfield-adb-factory/scripts/adb_ui.py crop screen01 1200 500 2200 1000 detail 50

# 无损写入蓝图码到手机剪贴板（切勿带前后空格或换行）
python skills/endfield-adb-factory/scripts/adb_ui.py -s <DEVICE_SERIAL_OR_IP> clip "YOUR_BLUEPRINT_CODE"

# 完成后清理手机临时 .dex 文件并自动恢复原始熄屏时间
python skills/endfield-adb-factory/scripts/adb_ui.py -s <DEVICE_SERIAL_OR_IP> cleanup
```

---

## 向 AI 助手发起任务的提示词示例 (Example Prompt)

```text
请使用 endfield-adb-factory 技能，通过 ADB 在设备 <你的设备序列号或IP:端口> 上全自动部署这份终末地基建蓝图（仅使用纯视觉识别 + 标准 ADB 触控，不动游戏文件）：
- 参考视频：<本地视频路径>
- 蓝图码：
  1. 一阶段：EF01...
  2. 二阶段：EF01...
请先核对前置解锁/电量/设备数量，导入全部蓝图码，再部署一阶段并接通外围管道与供电，最后确认供应端口进入「生产中」且进度条增长。
```

---

## English Quick Start

**endfield-adb-factory** is a pure-vision + standard ADB agent skill and plugin for *Arknights: Endfield* that lets an AI agent inspect screenshots with coordinate grids, import factory blueprint codes losslessly via `ClipSet.dex`, clear old setups via `TouchDrag.dex`, wire orthogonal gas/water pipes and power pylons, and verify live production — without touching game binaries or memory.

```bash
pip install -r requirements.txt
# 1) Check connected Android devices (requires USB/Wireless Debugging)
python skills/endfield-adb-factory/scripts/adb_ui.py devices
# 2) Build & push ClipSet.dex / TouchDrag.dex and back up screen timeout
python skills/endfield-adb-factory/scripts/adb_ui.py -s <DEVICE> setup --timeout-ms 600000
# 3) Copy skills/endfield-adb-factory/ into your AI agent's skills/ directory and prompt it with your blueprint codes
```

---

## 免责声明 (Disclaimer)

本项目仅封装标准 Android ADB 调试接口（`screencap` 与 `input`）以及系统剪贴板辅助脚本，不包含任何游戏解包、注入、内存读写或 Hook 代码。请用户在遵守对应游戏服务条款与本地法规的前提下合理使用。
