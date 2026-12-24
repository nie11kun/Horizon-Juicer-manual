# 2.1 机床信息、系统平台与安全选项

![机床配置界面示例：外螺纹 + 蜗杆 + VW 修整器 + 老版 828D](../images/creator_config_external.png)

机床配置页面顶部与下半部分负责定义设备标识信息、目标西门子系统平台、HMI 兼容性以及通用附件功能开关。

## 1. 机床标识信息（Machine Information）

| 界面字段 | JSON 键名 | 用途与处理规则 |
| :--- | :--- | :--- |
| **机床型号** | `machineName` | 作为输出目录前缀，同时软件会自动把 `Source_Library/MPF/INFO_INIT.MPF` **重命名为 `<机床型号>.MPF`**，并同步写入 HMI 设备信息 `$85060`（`a_info.com` 显示）。生成前软件会自动对特殊字符进行规范化替换：**`*`、`×` 转为小写 `x`，`/` 转为 `_`**（例如 `SK7420*1000` 自动转为 `SK7420x1000`）。 |
| **机床名称** | `machineNameLng` | 替换源码占位符 `machineCHS`，写入 `INFO_INIT.MPF` 主程序注解、`HMI/lng/*` 及 `hlp/**/index.html` 等设备描述文本中，支持中文描述（如 `外螺纹数控丝锥磨床`、`内螺纹磨削中心`）。 |
| **机床编号** | `machineIndex` | 建议填写两位或多位数字编号（如 `01`、`02`），用于输出目录名中的 `#<编号>` 标识，并在 `INFO_INIT.MPF` 头部注释及 `a_setting.com` `SUB(UP6)` 中写入设备编号（NC：`INI[130]` / HMI：`INI[131]`）。 |
| **用户名称** | `customInfo` | 填写客户简称或项目代号，替换注释占位并拼接在输出目录名最后（如 `SK7420(#01-DemoPlant)`）。 |

> **重要提醒**：`机床型号`、`机床编号` 与 `用户名称` 会共同构成生成目标文件夹名称 `<machineName>(#<machineIndex>-<customInfo>)`。如果任意字段包含 Windows 路径非法字符，请避免使用 `:`、`?`、`"`、`<`、`>`、`|`、`\`。

## 2. 系统类型与界面语言选项

| 界面字段 | JSON 键名 & UI 枚举（索引从 `0` 起） | 底层生成差异（由 `generatepro.cpp` 控制） |
| :--- | :--- | :--- |
| **机床语言** | `lng`：`0` 中文 / `1` 多语言 | `HMI/lng`（`almc_chs.txt` / `almc_eng.txt` / `almc_rus.txt`）在两种模式下均完整拷贝；`lng=0` 仅拷贝 `hlp/chs` 与 `ico800/default/chs` 并移除 `;ifIsENG` 分支；`lng=1` 拷贝完整 `hlp/` 与 `ico800/default/eng`、将 `chs.png` 替换为 `eng.png` 并移除 `;ifIsCHS`，便于现场切换三语显示。 |
| **数控系统** | `systemMode`：`0` 老版 828D | 将 `cfg/`、`hlp/`、`ico/`（含 `800×600` 的 `ico800`）、`lng/` 写入 `System-CF-Card/oem/sinumerik/hmi/`，而将 `proj/*.com` 写入 `System-CF-Card/siemens/sinumerik/hmi/proj/`（同时配套 `user` 目录）。在 **SinuTrain 4.8 SP4** 中预览测试时**必须选择此模式**。 |
| | `1` 新版 828D | `proj/*.com` 与 `cfg/`、`hlp/`、`ico/`、`lng/` 全部输出至 `System-CF-Card/oem/sinumerik/hmi/`（不生成 `siemens` 目录，同时配套 `user`），并将 `ico800` 动态缩放转换为 `ico1024`（`1024×768` 体系，其中面板底图按 `1150×622` 等尺寸适配）。 |
| | `2` Sinumerik ONE | 同样全部输出到 `oem` + `user`，将 `ico800` 动态缩放重命名为 `ico1024`（面板底图适配 `1170×600` 宽屏），并额外执行 `oneReplace.json` 平台替换（核心将测头信号 `DB2700.DBX1.0` / `DB2700.DBX1.1` 适配为 `DB10.DBX107.0` / `DB10.DBX107.1`，并保留测试模板与 <code>&#36;A_DBB[200]</code> 占位项；常规 <code>&#36;A_DBB[...]</code> 保持不变，不再批量替换为 <code>&#36;A_IN[...]</code>）。 |
| **界面模式** | `hmiMode`：`0` 标准 / `1` 兼容 | `0 标准`：保留图标文件引用（如 `\S_003.png`）与完整软键属性（`,pa0`、`],ac`）；<br>`1 兼容`：剥离 `["\*.png",` 图标引用与 `,pa0` 修饰属性，并将 `],ac` 替换为 `,ac`（**仍完整保留 `,ac` 访问权限等级**），用于兼容部分老固件 EasyScreen 解析器。 |

## 3. 代码处理与扩展功能开关

| 界面字段 | JSON 键名 & UI 枚举（实机存储索引） | 功能说明 |
| :--- | :--- | :--- |
| **删除注释** | `ifRemoveComments`：**`0` 是 / `1` 否** | **注意索引顺序**：下拉第 1 项 **`0 = 是`**（生成完成后自动剥离 `.COM`/`.SPF`/`.MPF` 中常规 `;` 注释，保留 `;*` 与 `;\"` 等语法标记），第 2 项 **`1 = 否`**（保留全部源码注释以便现场调试核对）。 |
| **机械手** | `ifHasLoadingArm`：`0` 无 / `1` 有 | 选 `1 有` 后保留桁架机械手自动上下料交互子程序 `A_JXS_MAIN.SPF` / `B_JXS_ZJ.SPF` / `B_JXS_TEST.SPF`、`M80`～`M89` 与 `M92`～`M97` 握手代码、<code>&#36;A_DBB[30]</code>～<code>&#36;A_DBB[34]</code> 及 <code>&#36;A_DBB[60]</code>～<code>&#36;A_DBB[67]</code> 互锁及 `Z轴上料位` 显示（`M90` / `M91` 属于自动对刀测量机构 2，并非机械手代码）；选 `0 无` 则彻底裁剪。 |
| **删除厂商标识图** | `ifHasNoneTradeMark`：`0` 否 / `1` 是 | 选 `1 是` 后使用 `Source_Library/HMI/Repository/0_NoneTradeMark` 下的无品牌图片，同步替换 `ico800` 中的首页底图、菜单图标与 `custom`/`logo` 标识以及 `ico640` 中的 `splash` 启动图，实现 OEM 中性化交付；选 `0 否` 则显示标准出厂品牌图。 |
| **后期加密程序** | `ifHasEncryption`：`0` 否 / `1` 是 | 开启后在主入口 `A_GRINDING.SPF` 等处保留 `ifIsHasEncryption` 分支，运行时强校验控制器硬件序列号 <code>&#36;MN_HW_SERIAL_NUMBER</code>，不匹配时报警 `"设备未授权,请联系厂家！"` 并锁止循环。 |

> **警告**：启用 **加密保护** 时，务必提前核对目标机床 CF 卡的真实 <code>&#36;MN_HW_SERIAL_NUMBER</code>，否则程序包导入现场机床后无法启动循环！
