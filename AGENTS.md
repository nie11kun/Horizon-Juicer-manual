# Horizon-Juicer 手册工程编写与审核规范（Workspace Rules）

本仓库为基于 **HonKit + Calibre PDF** 构建的 `Horizon-Juicer` 与 `HorizonJuicerCreator` 官方中文工程手册。任何修改、扩写、重截图或构建发布，必须严格遵守以下规范：

---

## 1. 源码单一事实来源（Source of Truth）

编写与修改任何功能描述、变量下标、枚举值、报警代码、软键位与工艺公式前，必须直接核对上游工程源码（严禁凭记忆推测）：
- **NC / HMI 程序源库**：`c:\Users\Marco Nie\Development\WorkProgram\Horizon-Juicer\Source_Library\`（`.SPF` / `.MPF` / `.DEF` / `HMI/proj/*.com` / `Parameter_Index.md` / `M-sympol_Index.md`）
- **配置生成软件源码**：`c:\Users\Marco Nie\Development\WorkProgram\HorizonJuicerCreator\`（`creatorwindow.ui` / `generatepro.cpp`）

### 1.1 关键工程事实铁律（高频易错点）
1. **NC（0-based）与 HMI ACX（1-based）下标差 `+1`**：
   - `.SPF`、`MGUD.DEF` 与 `Parameter_Index.md` 采用 `0-based` 下标（如 `INI[36]`）；
   - SINUMERIK EasyScreen `.com`（`/NC/_N_NC_GD2_ACX/...`）固定使用 `1-based`（`HMI = NC + 1`，即 `INI[37]`）。
   - 核心变量表必须同时标注或明示换算关系，驱动类配置必须严格区分：`INI[36]` 内/外磨砂轮、`INI[37]` 修整轮、`INI[91]` 磨削中心外圆砂轮。
   - **禁止裸数字下标缩写**：任何变量或 PLC/NC 数组引用必须完整写出数组名与下标（如 `SHAPE_MODEL[1]` / `SHAPE_MODEL[2]`、`NC：PROCESS[45] / HMI：PROCESS[46]`、`INI[157]` / `INI[160]`、<code>&#36;A_DBB[3]</code> / <code>&#36;A_DBB[4]</code>），严禁省略数组前缀写成 `（1/2）`、`（103）`、`[160]`、`HMI 44` 等歧义缩写；涉及密集数组引用的章节应在节首注明 0-based NC 与 `+1` HMI 换算规则。
2. **SINUMERIK 访问权限与钥匙开关严格映射**：
   - **`ac1`**：制造商口令（最高口令级，向下兼容 `ac2`～`ac7`）
   - **`ac2`**：服务口令（向下兼容 `ac3`～`ac7`）
   - **`ac3`**：用户口令（解锁 `VS2 备份恢复`、`VS8→VS1 机床配置`、`a_setting` `Mask0/Mask1` 的 `VS3`、`a_info` 隐藏 `VS3`）
   - **`ac4`**：钥匙开关 **3 档**（解锁参数修改 `WR2, ac4` 及 `VS5 加工统计` / `VS1`、`VS4` 统计重置）
   - **`ac5` / `ac6` / `ac7`**：分别对应钥匙开关 **2 档 / 1 档 / 0 档（最低级）**
3. **分画面与按配置显隐的 `HS` / `VS` 软键纪律**：
   - 欢迎页 `a_custom.com` 底栏仅 `HS7 用户界面`，`VS1/2/3/5/8` 按权限与开关激活；
   - 进入加工区后，`HS4 自动对刀` 仅在勾选自动对刀时显示，`HS5 外圆 / HS6 端面 / HS7 加工选择` 仅在磨削中心（`;ifIsCenter`）显示；
   - `VS1~VS8` 各功能键归属不同子画面（`a_grind`、`a_process`、`a_dress`、`a_auto`、`a_center*`、`a_setting`、`a_stats`），示意图中严禁把不同画面的按钮混画到同一栏。
4. **两条不可省略的现场部署与刷新流程**：
   - **新设备首次导入必做重置**：导入程序包（或重建 `MGUD.DEF`）并首跑主程序后，必须在 `a_setting.com` `Mask1` 点击 **`VS3 重置数据 → Mask2 VS8 确认`** 执行 `SUB(UP6)`，初始化驱动类型（`INI[36]` / `INI[37]` / `INI[91]`）与读写权限锁；若将早期控制器升级至 `TECHNOLOGY[500]` 版 `MGUD.DEF`，激活新 `MGUD.DEF` 前必须先备份原有 GUD 数据，再重新激活与重置；
   - **语言切换热刷新步骤**：进入 **调试（Setup）** 主画面后（若当前停留在 `系统数据` 等子页或 CUSTOM 内部挂起的空白 Mask，须先点击左下角 **`^`（RECALL，HMI 坐标 `18, 536`）** 退回顶层主画面），**直接点击右侧垂直软键 `VS3 Change language`** 切换语言触发重读，**切勿点底部 `HS5 HMI`**。

---

## 2. 安全保密红线

- **严禁在任何 Markdown、图片、脚本日志或回复中出现** 口令派生公式、魔数常量、位变换名称或算出的具体解锁密码。仅描述挑战码→计算器→输入验证的交互步骤。
- **公有仓库审计脚本隔离**：含敏感词检测清单的本地审计脚本 `tools/audit_manual.py` 必须保留在 `.gitignore` 中，严禁 `git add`、提交或推送到公有 GitHub 仓库。

---

## 3. 图片采集、框选标注与原理图制作规范

1. **100% 自采与代码生成图表**：禁止复用旧版 `images/schematics/`（`hlp_pic*` / `panel_*`）或用户原始临时截图；目录 `images/schematics/` 不得存在。
2. **SinuTrain 实机采图配置与环境复原铁律**：
   - **老版 828D 模式强制要求（`systemMode = 0`）**：凡导入 VMware SinuTrain 4.8 SP4 截取画面的程序包，在 `HorizonJuicerCreator` 中**必须配置为老版 828D 模式（`systemMode = 0`）**，确保 `.com` 输出至 `System-CF-Card/siemens/sinumerik/hmi/proj/` 并保留原生 `800×600` 图标尺寸（切勿误用 `1=新828D` 或 `2=ONE`）；
   - **`HorizonJuicerCreator.json` 自动备份还原与布尔极性**：自动化调用 `HorizonJuicerCreator.exe` 生成临时包前，**必须先备份 `~/HorizonJuicerCreator.json` 并在 `finally` 块中逐字节无损还原**；修改 JSON 字段时严格区分 `generatepro.cpp` 中的反向极性（`0 = 启用`：`ifCenter=0` 磨削中心、`ifOperation=0` 自动对刀、`ifHasScrewTap=0` 丝锥、`ifHasU=0` 有 U 轴；`1 = 启用`：`ifHasWorm=1` 蜗杆、`ifHasLoadingArm=1` 机械手）；
   - **零输入法干扰的 GUD 预设切换与基线复原**：禁止通过 `SendKeys` 在 SinuTrain 全局 GUD 搜索框发送英文变量名（VM 中文输入法会吞噬字母）；应通过仅覆盖非截图页 `a_info.com` 的临时 `_tmp_gud_helper` 软键预设原子写入 `1-based ACX` 变量，采图完成后立即触发 `RST` 预设复位默认 GUD、删除临时包并重新导入基线包刷新语言。
3. **标注框与序号气泡规范（[tools/annotate_screenshots.py](tools/annotate_screenshots.py)，当前维护 7 张 Creator + 60 张 SinuTrain HMI 截图）**：
   - 所有 UI 截图均需经 `tools/annotate_screenshots.py` 框选核心参数区/软键区，并附带 `Microsoft YaHei` 底部黑底蓝分割线图例栏；支持通过 `tools/raw_overrides/` 优先覆盖 `800×600` 干净底图；
   - **序号气泡不得遮挡关键文本或输入框数值，框线不得切字**：优先使用贴边外挂模式（如 `out_l`、`out_r`、`top_r`、`bot_l`、`vleft`、`htop`）或精调坐标；对密集参数行可通过扫描原图非背景像素行区间 `[y0, y1]` 精确对齐上下框界；图例说明中同样必须书写完整数组名（如 `TECHNOLOGY[350/351]`，禁止简写为 `TECH[...]`）；
   - 如实机画面分辨率/DPI 变化或截图坐标更新，修改定义后**必须用 `read_file` 逐张全尺寸目检**确认零错位、零遮挡。
4. **2× 超采样技术示意图（[tools/generate_diagrams.py](tools/generate_diagrams.py) & [tools/build_diagrams_and_cover.py](tools/build_diagrams_and_cover.py)）**：
   - `images/diagrams/` 下架构图与原理图须以 `3200×1520` 绘制再 `LANCZOS` 降采样至 `1600×760`；
   - 使用 `msyh.ttc` / `msyhbd.ttc` 渲染混合中英文（禁用缺字终端字体与方框符号），复杂说明须经像素宽度换行防止溢出边框。
5. **新增/更新图片必须用 `tinifier.bat` 压缩**：
   - 凡在 `images/`（含 `images/sinutrain/`、`images/diagrams/`）、封面图或 HMI 帮助图包中**新增或重新生成**的 PNG/JPG 图片，经 `read_file` 目检通过后，**必须调用系统环境变量中的 `tinifier` 进行压缩**：单张改动用 `tinifier.bat <文件相对路径>`，**多张改动时一次性并发传多个目标路径/目录**（例如 `& "c:\Users\Marco Nie\Application\tinifier.exe" compress -e png -e jpg -e PNG -e JPG -r <path1> <path2> ...` 或直接传单个改动子目录给 `tinifier.bat`），避免逐张反复启动命令浪费效率；
   - **只传本次改动的目标文件路径或目录**（日常改单图时不要对整个 `images/` 目录全量重跑以免浪费 TinyPNG API 额度）；
   - 保留 `tools/raw_overrides/` 为无损干净底图，**不对底图做有损压缩**；
   - 仅单张更新截图时，通过 Python 单独调用 `annotate_image(...)`，勿运行全量 `annotate_screenshots.py` 覆盖其它已压缩成品图。

---

## 4. HonKit 排版、KaTeX 与构建验收门禁

1. **表格防断列与防截断规则**：
   - [styles/website.css](styles/website.css) 与 [styles/pdf.css](styles/pdf.css) 在桌面端采用表格 `overflow-wrap: break-word; word-break: normal;`（表内 `code` 同样不腰斩断字），并在 `@media screen and (max-width: 900px)` 窄屏下启用 `overflow-wrap: anywhere;` 兜底，同时设置 `.markdown-section { overflow-x: visible !important; }` 防止静默裁切；
   - **严禁在 Markdown 表格单元格内写入未转义的竖线 `|`**（即便包在行内反引号中，也会被 HonKit 提前拆分成多余列并遗留裸反引号）；多路径/多选项须改用顿号、`或`、`/` 或 `<br>` 分隔；
   - 撰写宽表时控制列数（通常 `<= 5` 列）与长连续路径/数组枚举（必要时用 `<br>` 分行）。
2. **KaTeX 与 HTML 转义安全**：
   - 同一段落中避免出现未转义的双 `$`（如 `$A_DBB[...]` 与 `$MN_...`）；正文中系统美元符变量统一写作 <code>&#36;A_DBB[...]</code>，或在独立代码块内书写；严禁把行内反引号 `` ` `` 跨入 `<code>...</code>` 标签。
3. **收尾必跑验证流水线**（每次修改完成后按序执行，不可跳过）：
   1. `npm run build` → 确认全部章节（当前 42 页 / 84 个资源文件）无报错生成；
   2. `python tools/audit_manual.py` → 确认全部 Markdown（42 篇）与引用图片（82 处嵌入）存在、无旧图、无敏感词、无散落 `$`、无表格断列、无裸数字下标缩写，且 `_book/**/*.html` 中 `<table>` 列数全部匹配（`td == th`）、零 `Bad <code> spans`、零残余反引号/星号与零 `katex-error`，输出 `ALL AUDITS PASSED!`；
   3. Playwright 视口表格溢出与图片加载检查 → 在 `1366/1024/800/660px` 视口扫描全部生成页，`overflows` 与 `broken_imgs`（校验 `img.complete && img.naturalWidth > 0`）均须为 `0`；
   4. `npm run pdf` → **执行 `npm run pdf` 前，以及向 `tools/vm_bridge/packages/` 生成含 `.md` 文件的临时程序包前，均必须先停止后台 `honkit serve` 进程**（防止 `chokidar` 监听 `_ebook_tmp` 或临时包内 `Parameter_Index.md` 触发并发重建导致 Node V8 堆内存 OOM），随后验证生成 `output.pdf`（大于 1 MB、`%PDF-` 头部有效，且经 PyMuPDF 校验 `right_edge_warnings == 0`）；
   5. **GitHub Pages 发布核验**：推送 `main` 前确认 `git status` 中未暂存/跟踪 `tools/audit_manual.py` 与 `tools/vm_bridge/packages/`；推送后确认 `.github/workflows/deploy.yml` 运行成功并将静态站点部署至 `gh-pages`（保持根目录 `CNAME` 为 `hj-manual.niekun.net`）。
4. 工作流详细操作手册见项目 Skill：[horizon-juicer-manual-workflow](.agents/skills/horizon-juicer-manual-workflow/SKILL.md)。
