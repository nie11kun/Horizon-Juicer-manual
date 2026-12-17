# 5.3 加工统计、砂轮记录与配件寿命管理

在 **CUSTOM 主页** 上，统计与耗材模块共同隶属于 `a_stats.com`，提供两个独立的垂直软键入口（两者在欢迎页上始终显示，若对应开关未开启则点击后自动退出）：
- **`VS5 加工统计`**（`Mask1`）：需 **`ac4` 钥匙开关 3 档** 及 `TECHNOLOGY[57] = 1`（HMI `TECHNOLOGY[58]`）开启，用于追溯换砂轮台账与修整轮寿命；
- **`VS3 配件寿命`**（`Mask3`）：**`ac7` 钥匙开关 0 档** 即可进入，需 `TECHNOLOGY[368] = 1`（HMI `TECHNOLOGY[369]`）开启，用于监控核心耗材预警与防错停机。

## 1. 加工统计主视图与修整轮生命周期（`Mask1`）

![加工统计与砂轮更换历史台账实拍](../images/sinutrain/hmi_stats_wheel.png)

### 1.1 左侧：99 组换砂轮历史加工台账
每次在磨削/修整流程（如 `B_DRESS.SPF` 中 `DRESSER[5] == 0` 切换新砂轮并**启动修整**时，或初次运行）启用新砂轮时，系统会自动将 **当前砂轮序号**（`CUR_WHEEL`）加 1（范围 `1～99` 循环覆盖），并在 **该编号记录表** 中写下两条实时数据：
- **`WHEEL_CHANGED_DATA[CUR_WHEEL]`**：本次更换启用新砂轮时的控制器年月日与时分秒时间戳；
- **`WHEEL_GRIND_CUMU[CUR_WHEEL]`**：该片砂轮服役期间**仅统计批量生产模式（`INI[26]<>0`）**下已累计完成的合格工件加工数量（环形槽按加工完成件数累计，单件调整模式不计数）。

> **管理作用**：工艺主管可直观调阅最近 99 次更换砂轮的时间跨度与单轮产出效率（件/片），识别砂轮批次质量波动或修整过度问题。

### 1.2 右侧：修整轮生命周期统计（当 `TECHNOLOGY[134] = 1` 显示）
- **`修整次数极限`**（NC：`TECHNOLOGY[135]` / HMI：`TECHNOLOGY[136]`）：设定单只金刚石滚轮/修整轮的额定修整次数上限；**修改上限值前须先打开页面内置的 `para_switch_1` 小锁**；
- **`修整次数累计`**（NC：`TECHNOLOGY[136]` / HMI：`TECHNOLOGY[137]`）与 **`修整量累计`**（NC：`TECHNOLOGY[137]` / HMI：`TECHNOLOGY[138]`）：随修整循环自动递增；当 `TECHNOLOGY[136] > TECHNOLOGY[135]` 时，触发 **`DRESSER[6]=14`**（修整轮寿命报警）；
- **`VS4 重置计数`**（需 **`ac4` 钥匙开关 3 档** 权限，且仅在 `TECHNOLOGY[134] = 1` 时显示）：更换新修整轮时按下后通过 `Mask2` 二次确认清零统计；
- **`VS1 重置统计`**（同样需 **`ac4` 钥匙开关 3 档** 权限）：清空历史砂轮加工台账表格。

## 2. 配件寿命管理表（`Mask3` & `B_SET_SERVICE_LIFE.SPF`）

当开启 `配件寿命界面显示`（NC：`TECHNOLOGY[368] = 1` / HMI：`TECHNOLOGY[369]`）时，统计模块集成 **配件寿命管理** 子画面 `Mask3`，对现场 4 种核心易损件实施寿命预警与强制停机互锁（设定寿命与报警限制范围均为 `0～1000000 次`，且 `报警限制 <= 设定寿命`）：

![配件寿命管理界面实拍（Mask3）](../images/sinutrain/hmi_stats_life.png)

| 监控配件项目与适用机型 | 设定寿命 / 报警阈值（NC / HMI） | 当前已用计数（NC / HMI） | 重置时间记录（NC / HMI） |
| :--- | :--- | :--- | :--- |
| **1. 滚轮**（全机型） | 设定：`SERVICE_LIFE[0]` / `SERVICE_LIFE[1]`<br>报警：`SERVICE_LIFE[5]` / `SERVICE_LIFE[6]` | `SERVICE_LIFE[10]`<br>`SERVICE_LIFE[11]` | `SERVICE_LIFE_TXT[0]`<br>`SERVICE_LIFE_TXT[1]` |
| **2. 夹具**（全机型） | 设定：`SERVICE_LIFE[1]` / `SERVICE_LIFE[2]`<br>报警：`SERVICE_LIFE[6]` / `SERVICE_LIFE[7]` | `SERVICE_LIFE[11]`<br>`SERVICE_LIFE[12]` | `SERVICE_LIFE_TXT[1]`<br>`SERVICE_LIFE_TXT[2]` |
| **3. 金刚笔一（外圆）**<br>*仅磨削中心（`;ifIsCenter`）* | 设定：`SERVICE_LIFE[2]` / `SERVICE_LIFE[3]`<br>报警：`SERVICE_LIFE[7]` / `SERVICE_LIFE[8]` | `SERVICE_LIFE[12]`<br>`SERVICE_LIFE[13]` | `SERVICE_LIFE_TXT[2]`<br>`SERVICE_LIFE_TXT[3]` |
| **4. 金刚笔二（端面）**<br>*仅磨削中心（`;ifIsCenter`）* | 设定：`SERVICE_LIFE[3]` / `SERVICE_LIFE[4]`<br>报警：`SERVICE_LIFE[8]` / `SERVICE_LIFE[9]` | `SERVICE_LIFE[13]`<br>`SERVICE_LIFE[14]` | `SERVICE_LIFE_TXT[3]`<br>`SERVICE_LIFE_TXT[4]` |

- **机型差异**：对于**普通外/内螺纹机型（`;ifIsNotCenter`）**，`Mask3` 表格仅显示前 2 行（**滚轮**与**夹具**），底层 `B_SET_SERVICE_LIFE.SPF` 也会自动跳过金刚笔一/二的初始化、计数与报警检查。
- **配件编码登记、`↺` 重置与超限高亮**：表格下方提供 **`滚轮编号`**（NC：`SERVICE_LIFE_TXT[5]` / HMI：`SERVICE_LIFE_TXT[6]`）、**`夹具编号`**（NC：`SERVICE_LIFE_TXT[6]` / HMI：`SERVICE_LIFE_TXT[7]`）与 **`报警提示信息`**（`SERVICE_LIFE[19]` = `1` 开启，**需 `ac4` 权限修改**）开关。当目前寿命超过报警限制时，界面数值框变为 **醒目红底背景（`#FF0000`）**。更换耗材后点击对应行右侧 **`↺` 重置** 按钮，将立即清零 `目前寿命`、把上次时间戳清空为空字符串 `""`（在**下一次循环启动**时自动写入最新启用时间戳），同时临时解锁 `滚轮编号` / `夹具编号` 输入框直至录入非空新编号。

### 自动累加与超限停机保护逻辑（`B_SET_SERVICE_LIFE.SPF`）

- **精确触发时机**：**滚轮、外圆金刚笔一、端面金刚笔二**均为**每修整一刀累计 `+1`**；**夹具**仅在**机械手每次自动装夹工件时累计 `+1`**（普通手动上下料装夹不触发夹具计数）；
- 每次主程序 `A_GRINDING.SPF` / `A_GRIND_CENTER.SPF` 启动瞬间，立即调用 `B_SET_SERVICE_LIFE(1, 0)`：
  1. 自动补齐尚未初始化（为空字符串）的 `SERVICE_LIFE_TXT[0]`～`SERVICE_LIFE_TXT[3]` 起始启用时间戳；
  2. 若 **`报警提示信息`（`SERVICE_LIFE[19] = 1`）** 且 **当前计数 > 报警限制**（如 `SERVICE_LIFE[10] > SERVICE_LIFE[5]`），系统立即弹出中文报警提示 **“滚轮/夹具/金刚笔一/金刚笔二寿命不足，请更换!”**，并执行 **`M0` + 长延时** 锁死程序，迫使操作员确认更换配件并在此界面点击对应行 **`↺` 重置** 按钮清零后才能恢复生产！

## 3. 滚轮编号历史台账（`Mask4` / `VS1`）

在 `Mask3` 按下 **`VS1 滚轮记录`** 软键可进入 **滚轮编号管理列表** `Mask4`。系统支持记录并管理多达 **100 个滚轮编号（`DRESS_WHEEL_NUM[0]`～`DRESS_WHEEL_NUM[99]`）** 及其对应装机时间（`DRESS_WHEEL_DATE[0]`～`DRESS_WHEEL_DATE[99]`）。该表**全程为只读状态（`WR3`）**，每当在 `Mask3` 中更换并填写新的 **`滚轮编号`** 时，系统会自动向列表追加一行最新记录并通过 `当前滚轮序号`（NC：`INI[161]` / HMI：`INI[162]`）追踪当前在机滚轮。

![滚轮编号历史台账界面实拍（Mask4）](../images/sinutrain/hmi_stats_wheel_id.png)
