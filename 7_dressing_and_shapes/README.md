# 第 7 章 砂轮修整、滚轮与齿形模型

在螺纹与复杂型面磨削中，砂轮截形的几何精度直接决定工件最终中径、牙型角与滚道接触角质量。`Horizon-Juicer` 将整套修整体系清晰地划分为三层画面：**修整主参数（`a_dress.com`） → 滚轮校准（`a_dressware.com`） → 齿形模型（`a_shapecommon.com`）**。

## 1. 修整主循环执行流程（`B_DRESS.SPF`）

无论通过 **手动点亮修整键（<code>&#36;A_DBB[0]</code>）** 执行独立修整，还是在 **磨削/工艺中自动触发修整**，NC 核心子程序 `B_DRESS.SPF` 均严格按以下流程运转：

1. **砂轮档案切换检测**：若当前为 **新砂轮**（`DRESSER[5] == 0`），自动将 `CUR_WHEEL` 指针递进至下一记录槽（`1~99`）并记录换轮时间、清零本轮计数；
2. **参数传递与自检初始化（`C_DRESS_CHOICE` / `C_DRESS_START`）**：判定纯修整或磨削中修整模式、计算本次修整切深，随后由 `C_DRESS_START` 将本次修整计数（`DRESSER[18]` / `DRESSER[19]` / `DRESSER[20]`）清零，并重点核对本次修整后砂轮直径是否低于 `最小磨削直径`（`DRESSER[35]`，触发 **2 号报警 `DRESSER[6]=2`**；其余超限报警由 `C_PAR_INI` 等子程序检查）；
3. **中心与轮廓位置初始化（`C_WHEL_SHAPE` / `C_DRESS_SHAPE_INIT`）**：
   - 当为插补型修整器（`DRESSER[0]==0` 或 `1`）时先调用 `C_WHEL_SHAPE` 计算修整轮水平选择位置；
   - 随后**对所有修整器类型无条件调用 `C_DRESS_SHAPE_INIT`** 初始化垂直轮廓与位置基准；
4. **启动双主轴并进场（`C_LINESPEED_GRIND` / `C_LINESPEED_DRESS` → `C_DRESS_INIT_POSITION_*`）**：判断 `UW` 力矩夹紧轴开关（`TECHNOLOGY[364]`）后分别启动 **砂轮电主轴** 与 **修整滚轮轴**，再按修整器架构分别调用 `C_DRESS_INIT_POSITION_CB`（`VW`/`XZ`/`XW`/`UW`）或 `C_DRESS_INIT_POSITION_CX`（成型/液压）进入修整起始位；
5. **循环轮廓切削（`M28` → `C_DRESS_SHAPE` → `C_DRESS_CALC`）**：
   - 每次循环先开启 **`M28`** 修整冷却液，再执行 `C_DRESS_SHAPE` 并实时监测 <code>&#36;A_DBB[2]</code> 退刀键与每 20 次刷新的线速度重算（`INI[111]=1` 且非定转速）；
   - 新砂轮模式下如开启 **独立轮廓修整参数**，先按独立进给/速度将轮廓成型后再走粗/精修；磨削中修整（`GRIND[1]==0`）期间，**每一刀精修都会在 `C_DRESS_CALC` 内同步将 `DRESSER[70]` 补偿量直接累加至 `PROCESS[13]` / `PROCESS[4]`**（并记录于 `DRESSER[71]`）；
6. **结束退回（`M29` 关冷却 → 退回停泊位 → 停滚轮）**：跳出循环后关闭 `M29` 修整冷却，调用 `C_DRESS_END_POSITION_CB` 或 `C_DRESS_END_POSITION_CX` 返回安全位置并按配置停止修整滚轮。

本章详细说明：

- [7.1 砂轮修整主参数与新/旧砂轮策略](dressing_main.md)
- [7.2 滚轮类型与修整中心校准方法](wheel_setup.md)
- [7.3 齿形参数、通用齿形模型与多线/外部轨迹](shape_profiles.md)
