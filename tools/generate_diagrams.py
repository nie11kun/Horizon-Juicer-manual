"""Generate 6 high-DPI custom technical diagrams into images/diagrams/ (2x supersampled)."""

import math
import os
from PIL import Image, ImageDraw, ImageFont

MANUAL_DIR = os.path.abspath(r"c:\Users\Marco Nie\Development\WorkProgram\Horizon-Juicer-manual")
OUT_DIR = os.path.join(MANUAL_DIR, "images", "diagrams")

FONT_REG = r"C:\Windows\Fonts\msyh.ttc"
FONT_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"

W2, H2 = 3200, 1520
W1, H1 = 1600, 760

C_BG = (248, 250, 252)
C_DARK = (15, 23, 42)
C_SLATE = (51, 65, 85)
C_MUTED = (100, 116, 139)
C_BORDER = (203, 213, 225)
C_CARD = (255, 255, 255)
C_BLUE = (37, 99, 235)
C_BLUE_BG = (239, 246, 255)
C_TEAL = (5, 150, 105)
C_TEAL_BG = (236, 253, 245)
C_AMBER = (217, 119, 6)
C_AMBER_BG = (255, 251, 235)
C_RED = (220, 38, 38)
C_RED_BG = (254, 242, 242)
C_PURPLE = (124, 58, 237)
C_PURPLE_BG = (245, 243, 255)


def f_reg(sz):
    return ImageFont.truetype(FONT_REG, sz)


def f_bold(sz):
    return ImageFont.truetype(FONT_BOLD, sz)


def f_mono(sz, bold=False):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, sz)


def new_canvas(title, subtitle):
    im = Image.new("RGB", (W2, H2), C_BG)
    dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, W2, 136], fill=C_DARK)
    dr.rectangle([0, 136, W2, 144], fill=C_BLUE)
    dr.text((56, 24), title, font=f_bold(46), fill=(255, 255, 255))
    dr.text((58, 86), subtitle, font=f_reg(26), fill=(191, 219, 254))
    return im, dr


def rbox(dr, xy, radius=20, fill=C_CARD, outline=C_BORDER, width=3):
    dr.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)


def arrow(dr, x0, y0, x1, y1, color, width=5, head=18):
    dr.line([(x0, y0), (x1, y1)], fill=color, width=width)
    ang = math.atan2(y1 - y0, x1 - x0)
    a1 = ang + math.pi * 0.82
    a2 = ang - math.pi * 0.82
    p1 = (x1 + head * math.cos(a1), y1 + head * math.sin(a1))
    p2 = (x1 + head * math.cos(a2), y1 + head * math.sin(a2))
    dr.polygon([(x1, y1), p1, p2], fill=color)


def badge(dr, x, y, text, bg=C_BLUE, fg=(255, 255, 255), r=24):
    dr.ellipse([x - r, y - r, x + r, y + r], fill=bg)
    bb = dr.textbbox((0, 0), text, font=f_bold(26))
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    dr.text((x - tw / 2, y - th / 2 - 4), text, font=f_bold(26), fill=fg)


def wrap_text_px(dr, text, font, max_w):
    """Wrap mixed CJK/ASCII text cleanly without splitting ASCII identifiers or numbers mid-token."""
    tokens = []
    buf = ""
    for ch in text:
        if ch.isascii() and (ch.isalnum() or ch in "_[]/.-"):
            buf += ch
        else:
            if buf:
                tokens.append(buf)
                buf = ""
            tokens.append(ch)
    if buf:
        tokens.append(buf)

    lines = []
    cur = ""
    for tok in tokens:
        cand = cur + tok
        if dr.textbbox((0, 0), cand, font=font)[2] <= max_w or not cur:
            cur = cand
        else:
            lines.append(cur.rstrip())
            cur = tok.lstrip()
    if cur:
        lines.append(cur.rstrip())
    return lines


def save_downsampled(im, fname):
    out_path = os.path.join(OUT_DIR, fname)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    im.resize((W1, H1), Image.Resampling.LANCZOS).save(out_path, optimize=True)
    print(f"Generated diagram: {out_path}")


def draw_mcp_keys():
    im, dr = new_canvas(
        "图 4-1 / 5-1  SINUMERIK 操作面板（OP + MCP）关键功能键与权限层级映射",
        "依据 SINUMERIK Operate 权限等级（ac1~ac7）与 Horizon-Juicer 各画面软键配置绘制",
    )
    # Left panel: HMI OP Softkeys separated strictly by screen
    rbox(dr, [56, 176, 1584, 1470], fill=C_CARD, outline=C_BORDER)
    dr.text((88, 200), "一、SINUMERIK Operate 显示单元（OP）硬键与分画面软键区", font=f_bold(32), fill=C_DARK)

    # Card A: CUSTOM Welcome Page (a_custom.com)
    rbox(dr, [88, 258, 824, 648], radius=14, fill=C_BLUE_BG, outline=C_BLUE, width=3)
    dr.rectangle([88, 258, 824, 312], fill=(30, 64, 175))
    dr.text((108, 269), "A. CUSTOM 欢迎主页 (a_custom.com)", font=f_bold(23), fill=(255, 255, 255))
    custom_lines = [
        ("底栏 HS：仅设 HS7 用户界面 (ac7)", "HS1~6、HS8 在欢迎页为空", C_RED),
        ("VS1 出厂信息 (ac7)：", "查看机型与编号 (隐藏 VS3 改号需 ac3)", C_DARK),
        ("VS2 备份恢复 (ac3)：", "需用户口令及开关 TECHNOLOGY[56]=1", C_TEAL),
        ("VS3 配件寿命 (ac7)：", "需开启开关 TECHNOLOGY[368]=1", C_DARK),
        ("VS5 加工统计 (ac4)：", "需钥匙开关 3 档及 TECHNOLOGY[57]=1", C_PURPLE),
        ("VS8 扩展菜单 (ac3)：", "展开 MENU_1 -> VS1 机床配置 (ac3)", C_BLUE),
        ("VS4 / VS6 / VS7：", "主层留空（无按钮）", C_MUTED),
    ]
    for idx, (k, v, col) in enumerate(custom_lines):
        yy = 330 + idx * 43
        dr.text((108, yy), k, font=f_bold(19), fill=col)
        kw = dr.textbbox((0, 0), k, font=f_bold(19))[2]
        dr.text((108 + kw + 6, yy), v, font=f_reg(19), fill=C_SLATE)

    # Card B: Bottom HS Bar inside User Interface (config-dependent)
    rbox(dr, [844, 258, 1552, 648], radius=14, fill=C_TEAL_BG, outline=C_TEAL, width=3)
    dr.rectangle([844, 258, 1552, 312], fill=C_TEAL)
    dr.text((864, 269), "B. 进入「用户界面」后底栏 HS 导航（按配置显隐）", font=f_bold(23), fill=(255, 255, 255))

    hs_items = [
        ("HS1\n磨削", (219, 234, 254), C_BLUE),
        ("HS2\n工艺", (219, 234, 254), C_BLUE),
        ("HS3\n修整", (219, 234, 254), C_BLUE),
        ("HS4\n对刀*", (254, 243, 199), C_AMBER),
        ("HS5\n外圆†", (237, 233, 254), C_PURPLE),
        ("HS6\n端面†", (237, 233, 254), C_PURPLE),
        ("HS7\n选择†", (237, 233, 254), C_PURPLE),
        ("HS8\n返回", (219, 234, 254), C_BLUE),
    ]
    for i, (lbl, bgc, bd) in enumerate(hs_items):
        bx = 862 + i * 84
        rbox(dr, [bx, 330, bx + 78, 404], radius=8, fill=bgc, outline=bd, width=2)
        dr.multiline_text((bx + 12, 342), lbl, font=f_bold(18), fill=C_DARK, spacing=2)

    hs_notes = [
        ("• 蓝底 HS1~3/HS8：", "全机型常驻底栏菜单", C_BLUE),
        ("• * 橙底 HS4 自动对刀：", "未配置自动对刀时动态隐藏 (无此键)", C_AMBER),
        ("• † 紫底 HS5~HS7：", "仅内螺纹磨削中心 (;ifIsCenter) 存在，", C_PURPLE),
        ("  ", "普通外螺纹 / 纯内螺纹均无 HS5~HS7！", C_RED),
        ("• para_switch 锁：", "解锁黄/白底可输(ac4)；锁定灰底只读", C_TEAL),
        ("• 坐标与偏移：", "$AA_IM[X/Z] 实时坐标 / $AC_DRF 手轮增量", C_SLATE),
    ]
    for idx, (k, v, col) in enumerate(hs_notes):
        yy = 420 + idx * 36
        dr.text((864, yy), k, font=f_bold(18), fill=col)
        kw = dr.textbbox((0, 0), k, font=f_bold(18))[2]
        dr.text((864 + kw + 4, yy), v, font=f_reg(18), fill=C_DARK)

    # Card C: Per-screen VS Softkey Allocation
    rbox(dr, [88, 668, 1552, 1144], radius=14, fill=(248, 250, 252), outline=C_SLATE, width=3)
    dr.text((112, 686), "C. 各画面右侧 VS 软键归属速查（不同画面完全不同，受机型与 a_setting 开关显隐）", font=f_bold(23), fill=C_DARK)

    vs_rows = [
        ("HS1 磨削", C_BLUE,
         "VS1/2 机械手/模拟(仅非中心+机械手) · VS3 空运行 · VS4 分段补偿 · VS5 螺距变换 · VS6 自磨夹具(仅内螺纹) · VS7 反向孔倒角 · VS8 变径磨削"),
        ("HS2 工艺", (8, 145, 178),
         "VS1 批量 · VS2 单件 · VS4 附加配置(开关) · VS5 Y轴设置(开关) · VS6 挡块设置(仅 UW 修整器) · VS7 修整后空刀一次 (VS3/VS8 留空)"),
        ("HS3 修整", C_AMBER,
         "VS1/2 三角/梯形(全齿形) · VS3 双圆弧 · VS4/6 单/方滚轮 · VS5 双滚轮 · VS7 滚压轮 · VS8 扩展->行星齿(外磨全齿形+附加) / 滚轮页 VS8 摆缸(液压)"),
        ("HS4 对刀", C_TEAL,
         "Mask22 外螺纹无 VS；中心开关 Mask23：VS1 右端/VS2 跳动/VS3 左端；中心测头 Mask24：VS1 跳动/VS2 左端；Mask25~27 专项探测"),
        ("磨削中心", C_PURPLE,
         "HS7 加工选择：VS1/2 机械手(选配)、VS3~7 外圆/右端/左端/台阶/内螺纹；HS5 外圆：VS1~3、VS5/6 台阶；HS6 端面：VS1~3"),
        ("系统管理", C_RED,
         "a_setting 机床配置：Mask0 隐藏 VS3 取挑战码(ac3) / Mask1 VS3 重置数据(ac3) / Mask2 VS7/8；a_stats 统计：VS1/4 重置(ac4)、Mask3 VS1 滚轮"),
    ]
    for idx, (tag, col, desc) in enumerate(vs_rows):
        yy = 730 + idx * 67
        rbox(dr, [112, yy + 4, 246, yy + 52], radius=8, fill=col, outline=col)
        dr.text((126, yy + 15), tag, font=f_bold(19), fill=(255, 255, 255))
        wrapped = wrap_text_px(dr, desc, f_reg(18), 1265)
        if len(wrapped) == 1:
            dr.text((262, yy + 15), wrapped[0], font=f_reg(18), fill=C_DARK)
        else:
            for li, ln in enumerate(wrapped[:2]):
                dr.text((262, yy + 4 + li * 26), ln, font=f_reg(18), fill=C_DARK)

    # Card D: Physical OP Hardkeys
    rbox(dr, [88, 1166, 1552, 1442], radius=14, fill=C_AMBER_BG, outline=C_AMBER, width=3)
    dr.text((116, 1184), "D. OP 面板物理功能键导航速查：", font=f_bold(24), fill=C_AMBER)
    op_lines = [
        ("• [CUSTOM] / Shift+F8：任意界面一键直达 Horizon-Juicer 欢迎主页 (a_custom.com)", C_DARK),
        ("• [MENU SELECT] (F10)：打开底部主区域切换栏（加工 / 参数 / 程序 / 调试）", C_DARK),
        ("• [SELECT]：在下拉枚举框中切换选项（如 批量/单件、右旋/左旋、参数锁开关）", C_DARK),
        ("• [HELP]：选中任意参数后按下，下半屏弹出上下文在线帮助（全屏/目录/搜索）", C_BLUE),
        ("• [INPUT] / [ENTER]：写入当前输入框数值；未按 INPUT 确认前参数不生效", C_RED),
    ]
    for idx, (txt, col) in enumerate(op_lines):
        dr.text((116, 1226 + idx * 41), txt, font=f_reg(20), fill=col)

    # Right panel: MCP Machine Control Panel
    rbox(dr, [1608, 176, 3144, 1470], fill=C_CARD, outline=C_BORDER)
    dr.text((1644, 200), "二、MCP 机床控制面板权限等级、手轮与循环控制", font=f_bold(32), fill=C_DARK)

    # Keyswitch + Password levels (ac1..ac7 exact mapping)
    rbox(dr, [1644, 258, 3104, 728], radius=14, fill=C_RED_BG, outline=C_RED, width=3)
    badge(dr, 1694, 304, "1", bg=C_RED)
    dr.text((1736, 284), "SINUMERIK 权限等级（ac1~ac7）与钥匙开关映射（序号越小权限越高）", font=f_bold(25), fill=C_RED)
    levels = [
        ("ac1 制造商口令", "客户侧最高口令级：向下兼容全部 ac2~ac7 界面、软键与参数", C_PURPLE),
        ("ac2 服务口令", "调试/售后服务口令级：向下兼容全部 ac3~ac7 界面与软键", C_BLUE),
        ("ac3 用户口令", "解锁 VS2 备份恢复、VS8->VS1 机床配置、a_setting VS3 与 a_info VS3", C_TEAL),
        ("ac4 钥匙开关 3 档", "日常改参默认位！解锁磨削/工艺/修整/对刀/中心参数输入与加工统计", C_RED),
        ("ac5 钥匙开关 2 档", "中间操作级（权限低于 ac4，无法修改 ac4 参数）", C_AMBER),
        ("ac6 钥匙开关 1 档", "初级操作级（权限低于 ac4，无法修改 ac4 参数）", C_SLATE),
        ("ac7 钥匙开关 0 档", "常规导航、日常微调(中径/偏刀/全长补偿/对刀调整/修整基本项)及出厂/寿命", C_MUTED),
    ]
    for idx, (lv, desc, col) in enumerate(levels):
        yy = 348 + idx * 52
        rbox(dr, [1676, yy, 1948, yy + 41], radius=8, fill=col, outline=col)
        dr.text((1692, yy + 7), lv, font=f_bold(19), fill=(255, 255, 255))
        dr.text((1966, yy + 7), desc, font=f_reg(19), fill=C_DARK)

    # Mode + DRF block
    rbox(dr, [1644, 748, 2354, 1136], radius=14, fill=C_BLUE_BG, outline=C_BLUE, width=3)
    badge(dr, 1694, 796, "2", bg=C_BLUE)
    dr.text((1736, 774), "工作方式与 DRF 手轮补偿", font=f_bold(26), fill=C_BLUE)
    dr.text((1678, 844), "• [JOG] + [1/10/100]：手动点动对刀与找正", font=f_reg(22), fill=C_DARK)
    dr.text((1678, 890), "• [MDA]：手动输入执行单段 NC/复位指令", font=f_reg(22), fill=C_DARK)
    dr.text((1678, 936), "• [AUTO] + [DRF 有效]：关键调试技巧！", font=f_bold(22), fill=C_RED)
    dr.text((1698, 978), "在 AUTO 磨削循环期间打开手轮 DRF，", font=f_reg(21), fill=C_SLATE)
    dr.text((1698, 1012), "旋转手轮直接微调 X/Z（即画面上", font=f_reg(21), fill=C_SLATE)
    dr.text((1698, 1046), "红色 X_DRF / Z_DRF 实时增量，", font=f_reg(21), fill=C_SLATE)
    dr.text((1698, 1080), "磨削与对刀位置同步生效）。", font=f_reg(21), fill=C_SLATE)

    # Cycle Start / Feed Override
    rbox(dr, [2386, 748, 3104, 1136], radius=14, fill=C_TEAL_BG, outline=C_TEAL, width=3)
    badge(dr, 2436, 796, "3", bg=C_TEAL)
    dr.text((2478, 774), "循环控制与 MCP 执行优先级", font=f_bold(26), fill=C_TEAL)
    dr.text((2416, 840), "• [CYCLE START] 执行优先级（高->低）：", font=f_bold(21), fill=C_DARK)
    prio_lines = wrap_text_px(dr, "备份恢复 > 空运行 > C轴旋转 > 自磨夹具 > 修整 > 自动对刀 > 手动对刀 > 正常磨削", f_reg(19), 650)
    for pi, pln in enumerate(prio_lines[:2]):
        dr.text((2432, 874 + pi * 28), pln, font=f_reg(19), fill=C_BLUE)
    dr.text((2416, 940), "• [CYCLE STOP] / [RESET]：暂停或终止循环", font=f_reg(21), fill=C_DARK)
    dr.text((2416, 986), "• [单段 SINGLE BLOCK]：首次试磨建议开启", font=f_reg(21), fill=C_DARK)
    dr.text((2416, 1032), "• [倍率旋钮]：对刀/首件校验将进给与快速", font=f_bold(21), fill=C_RED)
    dr.text((2436, 1070), "倍率调至 20%~50% 确认无干涉！", font=f_reg(21), fill=C_SLATE)

    # Bottom signal summary (fixed INI[36]/INI[37]/INI[91] & full $A_DBB names)
    rbox(dr, [1644, 1158, 3104, 1442], radius=14, fill=C_PURPLE_BG, outline=C_PURPLE, width=3)
    badge(dr, 1694, 1206, "4", bg=C_PURPLE)
    dr.text((1736, 1184), "PLC 与 NC 变量核心联动点（调试必查）", font=f_bold(26), fill=C_PURPLE)
    sig_txt = "• 关键 PLC-NC 信号：$A_DBB[0]修整 · $A_DBB[1]手动对刀 · $A_DBB[5]自动对刀 · $A_DBB[6]C轴旋转 · $A_DBB[2]退刀中断 · $A_DBB[80]侧门"
    sig_lines = wrap_text_px(dr, sig_txt, f_reg(20), 1390)
    for si, sln in enumerate(sig_lines[:2]):
        dr.text((1680, 1244 + si * 30), sln, font=f_reg(20), fill=C_DARK)
    dr.text((1680, 1312), "• 驱动模式 INI[36]/INI[37]/INI[91]：首次导入后必须执行 VS3->Mask2 重置才能与", font=f_reg(20), fill=C_DARK)
    dr.text((1700, 1344), "HorizonJuicerCreator 配置的 伺服(M1=3 S1=) / 变频器(R299+M13) 输出格式匹配！", font=f_bold(20), fill=C_RED)
    dr.text((1680, 1384), "• 急停 [EMERGENCY STOP]：任何碰撞风险下直接拍下，确认后先 RESET 再回参考点", font=f_reg(20), fill=C_DARK)

    save_downsampled(im, "diag_mcp_keys.png")


def draw_taper_convention():
    im, dr = new_canvas(
        "图 6-1  外螺纹与内螺纹锥度符号、左右端坐标及导程/锥度补偿方向图解",
        "依据 Source_Library GUD 变量 INI[1]/INI[2]（Z 端点）、INI[14]（单位锥度）与 INI[141]/INI[24]（全长补偿）绘制",
    )
    rbox(dr, [56, 184, 1570, 1180], fill=C_CARD, outline=C_BLUE, width=4)
    dr.text((92, 214), "一、外螺纹磨削（machineType=0）锥度与坐标约定", font=f_bold(32), fill=C_BLUE)

    arrow(dr, 220, 740, 1440, 740, C_SLATE, width=4)
    dr.text((1448, 722), "+Z", font=f_bold(28), fill=C_SLATE)
    arrow(dr, 260, 960, 260, 320, C_SLATE, width=4)
    dr.text((240, 276), "+X (砂轮退刀方向)", font=f_bold(26), fill=C_SLATE)

    # 左粗右细外螺纹 (右->左小头往大头磨时 ΔX > 0)
    pts_ext = [(420, 520), (1180, 620), (1180, 860), (420, 960)]
    dr.polygon(pts_ext, fill=(219, 234, 254), outline=C_BLUE, width=4)
    dr.line([(360, 740), (1240, 740)], fill=C_DARK, width=3)

    dr.line([(420, 410), (420, 990)], fill=C_RED, width=3)
    dr.text((340, 344), "工件左端 Z\nINI[1] (HMI: INI[2])", font=f_bold(22), fill=C_RED)
    dr.line([(1180, 410), (1180, 990)], fill=C_TEAL, width=3)
    dr.text((1090, 344), "工件右端 Z\nINI[2] (HMI: INI[3])", font=f_bold(22), fill=C_TEAL)

    dr.line([(420, 620), (1180, 620)], fill=C_AMBER, width=3)
    arrow(dr, 420, 620, 420, 520, C_AMBER, width=5)
    dr.text((456, 464), "ΔX = INI[14] × (Z右 - Z左) + INI[141]", font=f_bold(23), fill=C_AMBER)

    rbox(dr, [96, 1004, 1528, 1152], radius=12, fill=C_BLUE_BG, outline=C_BLUE, width=2)
    dr.text((120, 1018), "外螺纹符号判定（以砂轮架位于 +X 侧为例）：", font=f_bold(23), fill=C_DARK)
    dr.text((120, 1054), "• INI[14] 为单位长度锥度(mm/mm，半径增量)；INI[141] 为全长锥度补偿(mm，半径总增量)", font=f_reg(21), fill=C_SLATE)
    dr.text((120, 1086), "• 外螺纹从右往左磨时（小头->大头）：左粗右细输正值（ΔX > 0），右粗左细输负值", font=f_reg(21), fill=C_SLATE)
    dr.text((120, 1118), "• 区分前置/后置及正反螺旋方向；首件试磨建议先输 ±0.002 mm 实测中径斜率后再放量！", font=f_bold(21), fill=C_RED)

    rbox(dr, [1630, 184, 3144, 1180], fill=C_CARD, outline=C_TEAL, width=4)
    dr.text((1666, 214), "二、内螺纹磨削（machineType=1）孔内锥度与退刀方向", font=f_bold(32), fill=C_TEAL)

    arrow(dr, 1790, 740, 3010, 740, C_SLATE, width=4)
    dr.text((3020, 722), "+Z", font=f_bold(28), fill=C_SLATE)
    arrow(dr, 1830, 960, 1830, 320, C_SLATE, width=4)
    dr.text((1810, 276), "+X (离开下孔壁 / 退向中心 INI[10])", font=f_bold(25), fill=C_SLATE)

    # 右大左小内孔截面，砂轮位于下孔壁处（默认 WORK[7]=0: -X 进刀，+X 退刀）
    dr.polygon([(1980, 440), (2780, 440), (2780, 560), (1980, 620)], fill=(209, 250, 229), outline=C_TEAL, width=4)
    dr.polygon([(1980, 860), (2780, 920), (2780, 1000), (1980, 1000)], fill=(209, 250, 229), outline=C_TEAL, width=4)
    rbox(dr, [2120, 804, 2320, 870], radius=8, fill=(254, 215, 170), outline=C_AMBER, width=3)
    dr.text((2160, 822), "内磨砂轮", font=f_bold(22), fill=C_DARK)

    dr.line([(1980, 400), (1980, 1000)], fill=C_RED, width=3)
    dr.text((1920, 356), "Z左 INI[1]", font=f_bold(22), fill=C_RED)
    dr.line([(2780, 400), (2780, 1000)], fill=C_BLUE, width=3)
    dr.text((2710, 356), "Z右 INI[2]", font=f_bold(22), fill=C_BLUE)

    arrow(dr, 2220, 802, 2220, 742, C_RED, width=5)
    dr.text((2336, 756), "磨削结束先退回工件中心 INI[10]\n再沿 Z 退至 INI[28] -> 安全位 INI[23]", font=f_bold(20), fill=C_RED)
    arrow(dr, 2120, 837, 2030, 837, C_TEAL, width=4)
    dr.text((2015, 760), "大头->小头", font=f_bold(19), fill=C_TEAL)

    rbox(dr, [1670, 1004, 3102, 1152], radius=12, fill=C_TEAL_BG, outline=C_TEAL, width=2)
    dr.text((1694, 1018), "内螺纹符号判定要点（从大头 -> 小头磨输正值 INI[14] > 0）：", font=f_bold(23), fill=C_DARK)
    dr.text((1694, 1052), "• 内螺纹磨削始终使用 X 轴：进/退刀方向由 WORK[7] 决定（0 默认 -X 进/+X 退；1 正向 +X 进/-X 退），", font=f_reg(20), fill=C_SLATE)
    dr.text((1712, 1082), "退刀轨迹由 INI[84] 选 0 直接退出或 1 螺旋退出（磨削结束退回工件中心 INI[10]）", font=f_reg(20), fill=C_SLATE)
    dr.text((1694, 1114), "• 全长锥度补偿 INI[141] (HMI: INI[142]) 直接叠加在 Z 左/右行程全长 X 增量上，单位 mm（半径值）", font=f_bold(20), fill=C_TEAL)

    rbox(dr, [56, 1214, 3144, 1464], fill=C_AMBER_BG, outline=C_AMBER, width=3)
    dr.text((92, 1240), "关键参数索引对照表（切勿混淆「NC 0基数组下标」与「HMI 1基显示下标」）：", font=f_bold(28), fill=C_AMBER)
    dr.text((92, 1296), "• 工件左端 Z / 右端 Z：NC 程序读 INI[1] / INI[2]   <->   HMI 界面绑定 INI[2] / INI[3]", font=f_mono(24), fill=C_DARK)
    dr.text((92, 1340), "• 单位长度锥度(半径)：NC 程序读 INI[14] (mm/mm) <->   HMI 界面绑定 INI[15]   |   工件螺距：INI[4] <-> INI[5]", font=f_mono(24), fill=C_DARK)
    dr.text((92, 1384), "• 全长导程补偿 INI[24] (HMI: INI[25]) 修正 C 总转角 360*(L-INI[24])/导程(正值导程变大)；全长锥度补偿 INI[141] (HMI: INI[142]) 叠加到 X 增量", font=f_mono(21), fill=C_DARK)

    save_downsampled(im, "diag_taper_convention.png")


def draw_var_dia_multipitch():
    im, dr = new_canvas(
        "图 6-2  Mask56 两端变径磨削曲线 与 Mask50 / Mask58 单/多段变螺距分段模型",
        "依据 a_grind.com Mask50 / Mask56 / Mask58 与 Source_Library 插补逻辑绘制（图中下标为 NC 0-based 下标，HMI 显示 +1）",
    )
    rbox(dr, [56, 184, 1570, 1460], fill=C_CARD, outline=C_BLUE, width=4)
    dr.text((92, 214), "一、螺纹两端变径磨削（Mask56，开关 TECHNOLOGY[109]）", font=f_bold(32), fill=C_BLUE)

    rbox(dr, [96, 286, 1530, 820], radius=12, fill=C_BLUE_BG, outline=C_BORDER, width=2)
    arrow(dr, 140, 720, 1490, 720, C_SLATE, width=4)
    dr.text((1400, 738), "+Z (全长)", font=f_bold(21), fill=C_SLATE)
    arrow(dr, 180, 750, 180, 320, C_SLATE, width=4)
    dr.text((196, 306), "+X 退刀方向 (两端正值均向后退刀/牙变浅)", font=f_bold(22), fill=C_SLATE)

    # 0 = 平顺加工 (TECHNOLOGY[154]=0): 无效牙段保持在退让量 y=440，经斜坡平顺落入正常深度 y=600
    pts_smooth = [
        (220, 440),
        (360, 440),
        (560, 600),
        (1060, 600),
        (1260, 440),
        (1400, 440),
    ]
    dr.line(pts_smooth, fill=C_RED, width=7)

    # 1 = 等大加工 (TECHNOLOGY[154]=1): 无效牙段保持正常牙深 y=600，在过渡边界阶跃至 y=440 后斜坡入正常段
    dr.line([(220, 608), (360, 608), (360, 448), (560, 608)], fill=C_TEAL, width=4)
    dr.line([(1060, 608), (1260, 448), (1260, 608), (1400, 608)], fill=C_TEAL, width=4)

    for vx in [360, 560, 1060, 1260]:
        dr.line([(vx, 395), (vx, 726)], fill=C_MUTED, width=2)
    for mx, lbl in [
        (290, "左无效牙\nTECHNOLOGY[139]"),
        (460, "左过渡角\nTECHNOLOGY[117]"),
        (1160, "右过渡角\nTECHNOLOGY[115]"),
        (1330, "右无效牙\nTECHNOLOGY[138]"),
    ]:
        bb = dr.textbbox((0, 0), lbl, font=f_reg(16))
        dr.text((mx - (bb[2] - bb[0]) // 2, 742), lbl, font=f_reg(16), fill=C_DARK)

    dr.line([(1400, 440), (1480, 440)], fill=C_AMBER, width=2)
    dr.line([(1400, 600), (1480, 600)], fill=C_AMBER, width=2)
    arrow(dr, 1450, 600, 1450, 440, C_AMBER, width=4)
    dr.text((1205, 488), "右变径量\nTECHNOLOGY[114]", font=f_bold(18), fill=C_AMBER)

    arrow(dr, 240, 600, 240, 440, C_PURPLE, width=4)
    dr.text((254, 492), "左变径量\nTECHNOLOGY[116]", font=f_bold(18), fill=C_PURPLE)

    dr.text((690, 552), "标准等径工作段 (X 增量 = 0)", font=f_bold(23), fill=C_BLUE)
    dr.line([(215, 355), (275, 355)], fill=C_RED, width=6)
    dr.text((285, 342), "红线：0 平顺加工", font=f_bold(19), fill=C_RED)
    dr.line([(530, 355), (590, 355)], fill=C_TEAL, width=4)
    dr.text((600, 342), "绿线：1 等大加工(边界阶跃)", font=f_bold(19), fill=C_TEAL)

    rbox(dr, [96, 854, 1530, 1420], radius=12, fill=C_CARD, outline=C_BLUE, width=2)
    dr.text((124, 878), "Mask56 核心控制与首次调试要点：", font=f_bold(28), fill=C_BLUE)
    lines56 = [
        ("1. 使能与平滑曲线：", "TECHNOLOGY[109]=1 启用；首次对位置时关闭平滑轨迹 TECHNOLOGY[300]=0，待位置标定好后再开启！", C_RED),
        ("2. 无效牙位置模式：", "TECHNOLOGY[154]：0=平顺加工（无效牙保持退让量 y=X_DIS）；1=等大加工（无效牙按正常牙深，边界垂直跳变）。", C_DARK),
        ("3. 四组核心几何参数：", "左/右端均遵循正值向后退刀（-2~2 mm）：左端 TECHNOLOGY[116] / TECHNOLOGY[117] / TECHNOLOGY[139]；右端 TECHNOLOGY[114] / TECHNOLOGY[115] / TECHNOLOGY[138]。", C_DARK),
        ("4. 独立变径模式：", "TECHNOLOGY[378]=0 螺纹+变径同步磨；=1 单独变径（正常磨削后按 TECHNOLOGY[379] 次数单独修磨两端）。", C_TEAL),
    ]
    for i, (h, t, col) in enumerate(lines56):
        yy = 944 + i * 112
        dr.text((124, yy), h, font=f_bold(23), fill=col)
        wrapped = wrap_text_px(dr, t, f_reg(20), 1340)
        for li, ln in enumerate(wrapped[:2]):
            dr.text((146, yy + 38 + li * 31), ln, font=f_reg(20), fill=C_SLATE)

    rbox(dr, [1630, 184, 3144, 1460], fill=C_CARD, outline=C_PURPLE, width=4)
    dr.text((1666, 214), "二、螺距变换：Mask50 单段 vs Mask58 五段分段变螺距", font=f_bold(32), fill=C_PURPLE)

    rbox(dr, [1670, 286, 3104, 820], radius=12, fill=C_PURPLE_BG, outline=C_BORDER, width=2)
    arrow(dr, 1730, 720, 3060, 720, C_SLATE, width=4)
    dr.text((2995, 738), "Z 位置", font=f_bold(21), fill=C_SLATE)
    arrow(dr, 1760, 750, 1760, 320, C_SLATE, width=4)
    dr.text((1780, 308), "各分段常值螺距 P(z)（7 段阶梯常值，非斜坡插补）", font=f_bold(22), fill=C_SLATE)

    # 7-segment piecewise constant step profile: start->POS_1 (P0), P1..P5, POS_6->end (P0)
    z_ticks = [1800, 1955, 2145, 2335, 2525, 2715, 2905, 3035]
    p_vals = [635, 560, 480, 415, 505, 585, 635]
    for si in range(7):
        x_a, x_b = z_ticks[si], z_ticks[si + 1]
        yy = p_vals[si]
        col_seg = C_MUTED if si in (0, 6) else C_PURPLE
        dr.line([(x_a, yy), (x_b, yy)], fill=col_seg, width=7)
        if si < 6:
            dr.line([(x_b, yy), (x_b, p_vals[si + 1])], fill=C_PURPLE, width=3)
    for idx_n in range(1, 7):
        px = z_ticks[idx_n]
        dr.line([(px, 380), (px, 726)], fill=C_MUTED, width=2)
        dr.ellipse([px - 8, p_vals[idx_n - 1] - 8, px + 8, p_vals[idx_n - 1] + 8], fill=C_AMBER, outline=C_DARK, width=2)
        tag = f"位置{idx_n}\n(手动)" if idx_n == 1 else f"位置{idx_n}\n(自动)"
        dr.text((px - 34, 736), tag, font=f_bold(17), fill=C_RED if idx_n == 1 else C_DARK)
    dr.text((1845, 584), "正常\nP0", font=f_bold(18), fill=C_SLATE)
    dr.text((2935, 584), "正常 P0", font=f_bold(18), fill=C_SLATE)
    for si in range(1, 6):
        mx = (z_ticks[si] + z_ticks[si + 1]) // 2 - 42
        dr.text((mx, p_vals[si] - 58), f"段{si}: P{si}\n(角度{si})", font=f_bold(17), fill=C_PURPLE)

    rbox(dr, [1670, 854, 2370, 1420], radius=12, fill=C_AMBER_BG, outline=C_AMBER, width=3)
    dr.text((1698, 882), "Mask50 单段变螺距\n(a_setting TOOL_SET[61]=1)", font=f_bold(24), fill=C_AMBER)
    dr.text((1698, 968), "• 使能：TOOL_SET[59]", font=f_mono(20), fill=C_DARK)
    dr.text((1698, 1006), "• 模式：TOOL_SET[60]", font=f_mono(20), fill=C_DARK)
    dr.text((1716, 1044), "0 = 给定角度 (TOOL_SET[67])", font=f_reg(19), fill=C_SLATE)
    dr.text((1716, 1078), "1 = 终点变换 (位2自动=INI[7])", font=f_reg(19), fill=C_SLATE)
    dr.text((1698, 1122), "• 坐标变换位 1：TOOL_SET[64] (手输)", font=f_mono(19), fill=C_DARK)
    dr.text((1698, 1158), "• 坐标变换位 2：TOOL_SET[65] (只读!)", font=f_mono(19), fill=C_RED)
    dr.text((1698, 1196), "• 变换后螺距：TOOL_SET[66]", font=f_mono(20), fill=C_DARK)
    dr.text((1698, 1246), "• 同样受平滑曲线开关", font=f_bold(20), fill=C_RED)
    dr.text((1716, 1280), "TECHNOLOGY[301]=1 控制！", font=f_mono(20), fill=C_RED)

    rbox(dr, [2404, 854, 3104, 1420], radius=12, fill=C_TEAL_BG, outline=C_TEAL, width=3)
    dr.text((2432, 882), "Mask58 五段多段变螺距\n(a_setting TOOL_SET[61]=2)", font=f_bold(24), fill=C_TEAL)
    dr.text((2432, 968), "• 6 个 Z 节点分出 5 段变螺距：", font=f_bold(21), fill=C_DARK)
    dr.text((2452, 1004), "位置1: TOOL_SET[64] (唯一手输)", font=f_mono(19), fill=C_DARK)
    dr.text((2452, 1038), "位置2~5: TECHNOLOGY[417..420](只读)", font=f_mono(18), fill=C_DARK)
    dr.text((2452, 1072), "位置6: TOOL_SET[65] (只读推算)", font=f_mono(19), fill=C_DARK)
    dr.text((2432, 1118), "• 5 段对应角度与变螺距值：", font=f_bold(21), fill=C_DARK)
    dr.text((2452, 1154), "角度1~5: TECHNOLOGY[421..425]", font=f_mono(19), fill=C_DARK)
    dr.text((2452, 1188), "螺距1~5: TECHNOLOGY[426..430]", font=f_mono(19), fill=C_DARK)
    dr.text((2432, 1244), "• 未使用段将对应「角度」设为 0；", font=f_reg(20), fill=C_SLATE)
    dr.text((2452, 1278), "外侧节点超限会触发报警 10。", font=f_reg(20), fill=C_SLATE)

    save_downsampled(im, "diag_var_dia_multipitch.png")


def draw_roller_calibration():
    im, dr = new_canvas(
        "图 7-1  修整中心、径向初始接触与三类插补滚轮/滚压轮标定原理图",
        "依据 a_dressware.com（Mask4/5/6/11/16/17/19）、DRESSER[2]/DRESSER[21] 与 WHEEL[] 变量绘制（图中下标为 NC 0-based 下标）",
    )
    cols = [
        (56, 1040, "区块 A：水平轴修整中心 DRESSER[21] 对称轻碰标定", C_BLUE, C_BLUE_BG),
        (1080, 2110, "区块 B：径向初始接触与内螺纹修整中心距", C_TEAL, C_TEAL_BG),
        (2150, 3144, "区块 C：3 类插补滚轮 + 滚压轮与转速公式", C_AMBER, C_AMBER_BG),
    ]
    for x0, x1, title, col, bg in cols:
        rbox(dr, [x0, 184, x1, 1460], fill=C_CARD, outline=col, width=4)
        dr.text((x0 + 28, 214), title, font=f_bold(25), fill=col)
        rbox(dr, [x0 + 28, 280, x1 - 28, 880], radius=12, fill=bg, outline=C_BORDER, width=2)

    # Panel A: Horizontal axis dressing center (W1 + W2) / 2 or (Z1 + Z2) / 2
    dr.rectangle([280, 580, 816, 700], fill=(203, 213, 225), outline=C_DARK, width=4)
    # Left & Right touch positions
    dr.polygon([(220, 360), (280, 360), (280, 560), (250, 580), (220, 560)], fill=(191, 219, 254), outline=C_BLUE, width=3)
    dr.text((195, 322), "左碰 Z1/W1", font=f_bold(20), fill=C_BLUE)
    dr.polygon([(816, 360), (876, 360), (876, 560), (846, 580), (816, 560)], fill=(191, 219, 254), outline=C_BLUE, width=3)
    dr.text((785, 322), "右碰 Z2/W2", font=f_bold(20), fill=C_BLUE)
    # Symmetric centerline broken cleanly behind pill label
    dr.line([(548, 330), (548, 760)], fill=C_RED, width=3)
    rbox(dr, [388, 616, 708, 664], radius=8, fill=(241, 245, 249), outline=C_SLATE, width=2)
    dr.text((406, 626), "砂轮 (宽度 DRESSER[22])", font=f_bold(21), fill=C_DARK)
    arrow(dr, 280, 795, 544, 795, C_BLUE, width=4)
    arrow(dr, 816, 795, 552, 795, C_BLUE, width=4)
    dr.text((346, 812), "DRESSER[21] = (W1 + W2) / 2", font=f_bold(24), fill=C_RED)

    # Panel B: Radial initial contact & internal dressing center distance DRESSER[2]
    dr.ellipse([1220, 370, 1480, 630], fill=(203, 213, 225), outline=C_DARK, width=4)
    dr.text((1288, 486), "砂轮 D1", font=f_bold(23), fill=C_DARK)
    dr.ellipse([1680, 420, 1840, 580], fill=(167, 243, 208), outline=C_TEAL, width=4)
    dr.text((1706, 486), "滚轮 D2", font=f_bold(21), fill=C_DARK)
    arrow(dr, 1350, 675, 1760, 675, C_RED, width=4)
    arrow(dr, 1760, 675, 1350, 675, C_RED, width=4)
    dr.line([(1350, 500), (1350, 700)], fill=C_MUTED, width=2)
    dr.line([(1760, 500), (1760, 700)], fill=C_MUTED, width=2)
    dr.text((1370, 700), "修整中心距 DRESSER[2]", font=f_bold(22), fill=C_RED)
    dr.text((1170, 760), "X1 = 轻碰瞬时 X 机械坐标", font=f_reg(20), fill=C_SLATE)
    dr.text((1170, 798), "外螺纹手录 WHEEL[12]/WHEEL[14]；内螺纹自动反算", font=f_bold(20), fill=C_TEAL)

    # Panel C: 3 Interpolation roller profiles + Forming roller
    # Single roller
    dr.polygon([(2240, 350), (2350, 350), (2350, 490), (2310, 535), (2280, 535), (2240, 490)], fill=(253, 230, 138), outline=C_AMBER, width=3)
    dr.text((2220, 548), "1. 单滚轮\nMask4\n圆角WHEEL[4]", font=f_bold(18), fill=C_DARK)
    # Double roller
    dr.polygon([(2500, 350), (2570, 350), (2570, 520), (2500, 460)], fill=(191, 219, 254), outline=C_BLUE, width=3)
    dr.polygon([(2640, 350), (2710, 350), (2710, 460), (2640, 520)], fill=(191, 219, 254), outline=C_BLUE, width=3)
    arrow(dr, 2570, 420, 2640, 420, C_RED, width=3)
    dr.text((2485, 548), "2. 双滚轮\nMask5\n间距WHEEL[2]\n高差WHEEL[15]", font=f_bold(18), fill=C_DARK)
    # Square roller
    dr.rectangle([2850, 370, 3010, 525], fill=(167, 243, 208), outline=C_TEAL, width=3)
    dr.text((2845, 548), "3. 方滚轮\nMask6\n刃宽WHEEL[3]", font=f_bold(18), fill=C_DARK)
    rbox(dr, [2200, 688, 3094, 845], radius=10, fill=C_CARD, outline=C_AMBER, width=2)
    dr.text((2224, 704), "4. 滚压成型轮（Mask11 / Mask16 / Mask17 / Mask19）：", font=f_bold(20), fill=C_AMBER)
    dr.text((2224, 742), "• 用于 成型V / 成型U / 成型X / 液压；不配置滚轮圆角", font=f_reg(19), fill=C_SLATE)
    dr.text((2224, 778), "• 含 初始接触 WHEEL[14]、当前接触 WHEEL[10] 与轮廓成型接触 WHEEL[12]", font=f_reg(19), fill=C_SLATE)

    texts = [
        (56, [
            "1. 水平对称中心与联动约束：",
            "• 砂轮左右侧分别轻碰滚轮读出坐标，",
            "  写入 DRESSER[21]=(W1+W2)/2 或 (Z1+Z2)/2。",
            "• 双滚轮（Mask5）右接触不可独立手输：",
            "  自动联动 = 左端接触 + 左右高度差 WHEEL[15]。",
            "• 成型V 与 Mask19(内后成型X) 不含「修整中心」；",
            "  U-W 另配 UW-修整位.X（DRESSER[140]）。",
        ]),
        (1080, [
            "2. 径向初始接触与带符号中心距：",
            "• 外螺纹(V-W/成型V/X-Z/X-W/成型X)手录：",
            "  插补写 WHEEL[12]，成型轮写 WHEEL[14]。",
            "• 内螺纹先算中心距(U-W/成型U 中 X1 为 U 坐标)：",
            "  X-Z / 内前成型X：-(X1 + D1/2 + D2/2)",
            "  内后成型X/X-W/U-W/成型U：-(X1 - D1/2 - D2/2)",
            "• 标定检验：完成后 初始接触 == 当前接触！",
        ]),
        (2150, [
            "3. 滚轮转速控制与寿命追踪：",
            "• 滚轮转速按 WHEEL[0]（滚轮直径）与",
            "  WHEEL[1]（滚轮线速度）换算 WHEEL[19]，",
            "  受上限 INI[151] 钳位（非 WHEEL_LINESPEED_DRESS）。",
            "• 单滚轮 DRESSER[3]=0 唯一支持多线齿形修整；",
            "  方滚轮左右圆角 WHEEL[8]/WHEEL[9] 独立标定。",
            "• 滚轮/金刚笔修整每走一刀计数 +1（Mask3）。",
        ]),
    ]
    for x0, lines in texts:
        rbox(dr, [x0 + 28, 912, x0 + 958, 1424], radius=12, fill=C_BG, outline=C_BORDER, width=2)
        for i, ln in enumerate(lines):
            font_use = f_bold(21) if i == 0 else (f_bold(19) if "检验" in ln or "X-Z" in ln or "内后" in ln else f_reg(19))
            col_use = C_DARK if i == 0 else (C_RED if "检验" in ln else C_SLATE)
            dr.text((x0 + 48, 938 + i * 65), ln, font=font_use, fill=col_use)

    save_downsampled(im, "diag_roller_calibration.png")


def draw_tooth_profiles():
    im, dr = new_canvas(
        "图 7-2  四大内置齿形（三角/梯形/双圆弧/行星齿）与外部 CAD 轮廓映射",
        "依据 Source_Library SHAPE_MODEL / DRESSER / D_EXTERNE_SHAPE.SPF / D_LINE_TOOL_SHAPE.SPF 绘制（图中为 NC 0-based 下标）",
    )
    cards = [
        (56, 790, "1. 三角齿形 (Mask7 / Mask10)", C_BLUE, C_BLUE_BG),
        (824, 1558, "2. 梯形齿形 (Mask8 / Mask1 / Mask3)", C_TEAL, C_TEAL_BG),
        (1592, 2326, "3. 双圆弧哥特式 (Mask9)", C_PURPLE, C_PURPLE_BG),
        (2360, 3144, "4. 行星齿形 (Mask2, 外磨)", C_AMBER, C_AMBER_BG),
    ]
    for x0, x1, title, col, bg in cards:
        rbox(dr, [x0, 184, x1, 950], fill=C_CARD, outline=col, width=4)
        dr.text((x0 + 24, 210), title, font=f_bold(25), fill=col)
        rbox(dr, [x0 + 24, 270, x1 - 24, 590], radius=10, fill=bg, outline=C_BORDER, width=2)

    # 1. 三角齿形
    dr.line([(120, 520), (270, 520), (420, 340), (570, 520), (720, 520)], fill=C_BLUE, width=6)
    dr.arc([394, 326, 446, 378], 200, 340, fill=C_RED, width=4)
    dr.text((130, 320), "左/右半角\n锥度(单边比值)", font=f_reg(19), fill=C_DARK)
    dr.text((516, 330), "齿底圆弧 R /\nMask10 凹槽", font=f_reg(19), fill=C_RED)

    # 2. 梯形齿形
    dr.line([(890, 520), (1010, 520), (1090, 348), (1290, 348), (1370, 520), (1490, 520)], fill=C_TEAL, width=6)
    dr.text((1095, 298), "牙底宽 / 齿顶模式", font=f_reg(19), fill=C_DARK)
    dr.text((1095, 420), "0普通 / 1扩展 /\n2戴帽梯形", font=f_reg(19), fill=C_TEAL)

    # 3. 双圆弧哥特式：画两条对称偏心圆弧在顶部交成尖拱，标注两个偏心圆心 O_L / O_R
    dr.text((1788, 282), "哥特式双圆弧 (交于尖顶)", font=f_bold(20), fill=C_PURPLE)
    dr.line([(1700, 535), (1810, 535)], fill=C_PURPLE, width=5)
    dr.line([(2110, 535), (2220, 535)], fill=C_PURPLE, width=5)
    # Left flank center O_L=(2000, 535), R=190 -> passes (1810, 535) up to apex (1960, 349)
    pts_arc_l = []
    for deg in range(180, 260, 2):
        rad = math.radians(deg)
        pts_arc_l.append((2000 + 190 * math.cos(rad), 535 + 190 * math.sin(rad)))
    pts_arc_r = []
    for deg in range(281, 361, 2):
        rad = math.radians(deg)
        pts_arc_r.append((1920 + 190 * math.cos(rad), 535 + 190 * math.sin(rad)))
    dr.line(pts_arc_l, fill=C_PURPLE, width=6)
    dr.line(pts_arc_r, fill=C_PURPLE, width=6)
    # Apex highlight & offset centers O_L / O_R
    dr.ellipse([1954, 342, 1966, 354], fill=C_RED)
    dr.ellipse([1994, 529, 2006, 541], fill=C_BLUE)
    dr.ellipse([1914, 529, 1926, 541], fill=C_TEAL)
    dr.line([(1920, 535), (1960, 349)], fill=C_TEAL, width=2)
    dr.line([(2000, 535), (1960, 349)], fill=C_BLUE, width=2)
    dr.text((1878, 546), "O_R", font=f_bold(17), fill=C_TEAL)
    dr.text((1994, 546), "O_L", font=f_bold(17), fill=C_BLUE)
    dr.text((2115, 365), "斜线延长\n(0~90°)", font=f_reg(18), fill=C_DARK)
    dr.text((1642, 365), "圆弧角\n(20~90°)", font=f_reg(18), fill=C_DARK)

    # 4. 行星齿形（对称行星弧齿+齿顶平滑圆弧过渡）
    dr.line([(2415, 525), (2515, 525), (2595, 385)], fill=C_AMBER, width=6)
    dr.line([(2905, 385), (2985, 525), (3085, 525)], fill=C_AMBER, width=6)
    dr.arc([2595, 338, 2905, 432], 180, 360, fill=C_AMBER, width=6)
    dr.text((2635, 300), "齿顶过渡 R", font=f_bold(19), fill=C_DARK)
    dr.text((2625, 442), "对称行星滚道\n圆弧角度 45~90°", font=f_bold(19), fill=C_AMBER)

    specs = [
        (56, [
            "• 参数：SHAPE_MODEL[100..107]、",
            "  SHAPE_MODEL[1..2]、SHAPE_MODEL[5]",
            "• 模式 DRESSER[111]: 0 普通 / 1 扩展",
            "• 改参后须修整一次砂轮才生效",
        ]),
        (824, [
            "• 参数：SHAPE_MODEL[90..99]、SHAPE_MODEL[3..4]",
            "  SHAPE_MODEL[10..21]、SHAPE_MODEL[24..26]",
            "• 模式 SHAPE_MODEL[25]:",
            "  0 普通 / 1 扩展(Mask1) / 2 戴帽(Mask3)",
        ]),
        (1592, [
            "• 参数：SHAPE_MODEL[80..89]、",
            "  SHAPE_MODEL[111..119] (含圆弧/斜线角)",
            "• 标准切换系数 DRESSER[112]:",
            "  范围 0.9~1.2 (默认 1.11)",
        ]),
        (2360, [
            "• 入口：齿形选 行星齿 (DRESSER[4]=3)",
            "  经 VS8 扩展 -> VS1 行星齿 进参数页",
            "• 参数：SHAPE_MODEL[30..49]",
            "• 另：平面修 F_COMMON_SHAPE_10 / 蜗杆",
        ]),
    ]
    for x0, lines in specs:
        for i, ln in enumerate(lines):
            dr.text((x0 + 26, 628 + i * 66), ln, font=f_reg(20), fill=C_DARK)

    rbox(dr, [56, 986, 1558, 1460], fill=C_BLUE_BG, outline=C_BLUE, width=4)
    dr.text((92, 1016), "D_EXTERNE_SHAPE.SPF —— 外部模式 1（左右分开修整）", font=f_bold(29), fill=C_BLUE)
    dr.text((92, 1084), "• 入口画面：a_dress.com Mask3「外部程序选择 = 1 外部模式1」，填 STRING_ADDON[0]", font=f_reg(22), fill=C_DARK)
    dr.text((92, 1134), "• 插补平面与分边：DRESSER[56] 选 G17(0)/G18(1)/G19(2)；DRESSER[44]=0右/1左", font=f_mono(21), fill=C_SLATE)
    dr.text((92, 1184), "• 存储位置 SHAPE_MODEL[0]：0 内部SPF / 1 后USB(//DEV_3) / 2 前USB / 3 CF卡", font=f_reg(22), fill=C_DARK)
    dr.text((92, 1234), "• 外围延长修整控制：DRESSER[106]（0 包含外围延长部分 / 1 仅修齿廓本体）", font=f_reg(22), fill=C_SLATE)
    dr.text((92, 1294), "• 提示：导入 CAD 轮廓前须在 shape/ 校验原点是否与砂轮尖端参考点重合！", font=f_bold(22), fill=C_RED)

    rbox(dr, [1592, 986, 3144, 1460], fill=C_TEAL_BG, outline=C_TEAL, width=4)
    dr.text((1628, 1016), "D_LINE_TOOL_SHAPE.SPF —— 外部模式 2（带刀补连续曲线）", font=f_bold(29), fill=C_TEAL)
    dr.text((1628, 1084), "• 入口画面：a_dress.com Mask3「外部程序选择 = 2 外部模式2」，原点位于最左端", font=f_reg(22), fill=C_DARK)
    dr.text((1628, 1134), "• 刀补绑定：TOOL_INDEX=1, TOOL_EDGE_INDEX=1, TOOL_NAME=\"1\" ($TC_DP6[1,1]=DRESSER[32])", font=f_mono(20), fill=C_SLATE)
    dr.text((1628, 1184), "• 关键设定：通道须设 SD42480=0 防 EXTCALL+刀补报警（G41/G42 放子程序内）", font=f_reg(22), fill=C_DARK)
    dr.text((1628, 1234), "• 齿廓尺寸：齿高 PROCESS[123]、左/右宽度 PROCESS[124]（与平面修 D_COMMON_SHAPE 区分）", font=f_reg(21), fill=C_SLATE)
    dr.text((1628, 1294), "• 注意：仅单滚轮 DRESSER[3]=0 支持多线修整；参数切换后首轮务必空行程验证！", font=f_bold(22), fill=C_RED)

    save_downsampled(im, "diag_tooth_profiles.png")


def draw_probe_and_slot():
    im, dr = new_canvas(
        "图 8-1 / 9-1  内螺纹 4 种测头自动对刀模式 与 外圆在线测量 3 级进给控制",
        "依据 a_auto.com（Mask21/24~27）与 J_GRIND_ONLINE.SPF 逻辑绘制（图中下标为 NC 0-based 下标，HMI 显示 +1）",
    )
    rbox(dr, [56, 184, 1660, 1460], fill=C_CARD, outline=C_BLUE, width=4)
    dr.text((92, 208), "一、内螺纹 4 种接触式测头自动对刀模式（a_auto.com）", font=f_bold(29), fill=C_BLUE)
    dr.text((92, 250), "提示：Mode 1 / Mode 2 / Mode 3 均须在机床配置开启 TECHNOLOGY[128]=1 后由 Mask21 切换", font=f_bold(19), fill=C_RED)

    sub_modes = [
        (92, 286, "Mode 0 (Mask24): 测量反向孔（圆孔 / 腰型孔）", C_BLUE,
         "测头伸入反向孔内部摆扫确定中心 C0 与 Z 偏移；「只测 C」与腰型孔均支 持孔周探测"),
        (92, 570, "Mode 1 (Mask25): 测量右端小台阶（需 TECHNOLOGY[128]=1）", C_TEAL,
         "测头右端 Z 碰面 -> 退 0.5R 绕出 -> C 轴旋转探测右端小台阶侧壁锁定基准"),
        (92, 854, "Mode 2 (Mask26): 测量右端定位孔（需 TECHNOLOGY[128]=1）", C_PURPLE,
         "探测工件右端面定位销孔确定起始角 C；借用 Mask24 的 3 项孔参数，测后 X 退回 INI[10]"),
        (92, 1138, "Mode 3 (Mask27): 测量外圆直线及右端面内壁（需 TECHNOLOGY[128]=1）", C_AMBER,
         "C 轴 ±300° 摆扫外圆直线找平 + 探测右端面内壁，支持跳过外圆仅测内端反面"),
    ]
    for bx, by, t, col, desc in sub_modes:
        rbox(dr, [bx, by, 1624, by + 250], radius=12, fill=C_BG, outline=col, width=3)
        dr.text((bx + 26, by + 16), t, font=f_bold(23), fill=col)
        dr.text((bx + 26, by + 60), desc.replace("支 持", "支持"), font=f_reg(19), fill=C_DARK)
        rbox(dr, [bx + 26, by + 104, bx + 420, by + 226], radius=8, fill=C_CARD, outline=C_BORDER)
        if "Mask24" in t:
            # Round / slot reverse hole outline + bi-directional probing arrows
            dr.rounded_rectangle([bx + 110, by + 128, bx + 330, by + 204], radius=36, fill=C_BLUE_BG, outline=C_BLUE, width=4)
            dr.ellipse([bx + 210, by + 156, bx + 230, by + 176], fill=C_RED)
            arrow(dr, bx + 206, by + 166, bx + 132, by + 166, C_RED, width=4)
            arrow(dr, bx + 234, by + 166, bx + 308, by + 166, C_RED, width=4)
            dr.text((bx + 448, by + 122), "圆形孔 / 腰型孔（角度/孔长/孔宽）\n可选「只测 C」与孔周探测步长搜索", font=f_reg(20), fill=C_SLATE)
        elif "Mask25" in t:
            # Right step: Z touch + 0.5R retract + C-rotation onto step side
            dr.polygon([(bx + 100, by + 126), (bx + 250, by + 126), (bx + 250, by + 164), (bx + 305, by + 164), (bx + 305, by + 206), (bx + 100, by + 206)], fill=C_TEAL_BG, outline=C_TEAL, width=3)
            arrow(dr, bx + 355, by + 185, bx + 310, by + 185, C_RED, width=4)
            arrow(dr, bx + 335, by + 185, bx + 335, by + 144, C_BLUE, width=3)
            arrow(dr, bx + 335, by + 144, bx + 256, by + 144, C_RED, width=4)
            dr.text((bx + 448, by + 122), "右端 Z 碰面 -> 退 0.5R -> C 旋转测台阶\n方向由 TOOL_SET[43]（1向前 / -1向后）定", font=f_reg(20), fill=C_SLATE)
        elif "Mask26" in t:
            # Pin hole on right face + safe retract X=INI[10]
            dr.ellipse([bx + 172, by + 128, bx + 248, by + 204], fill=C_PURPLE_BG, outline=C_PURPLE, width=4)
            arrow(dr, bx + 210, by + 166, bx + 178, by + 166, C_RED, width=4)
            arrow(dr, bx + 210, by + 166, bx + 242, by + 166, C_RED, width=4)
            arrow(dr, bx + 270, by + 196, bx + 270, by + 132, C_BLUE, width=3)
            dr.text((bx + 280, by + 150), "X->INI[10]", font=f_bold(16), fill=C_BLUE)
            dr.text((bx + 448, by + 122), "孔深/偏心距/孔宽借用 TOOL_SET[39]/TOOL_SET[7]/TOOL_SET[35]\n测后 X 安全退回工件中心 INI[10]", font=f_reg(18), fill=C_SLATE)
        else:
            # Flat straight on OD (C ±300° sweep) + inner endface wall Z/X
            dr.line([(bx + 90, by + 206), (bx + 130, by + 150), (285 + bx - 92, by + 150), (285 + bx - 92, by + 206)], fill=C_AMBER, width=5)
            arrow(dr, bx + 165, by + 132, bx + 245, by + 132, C_BLUE, width=4)
            arrow(dr, bx + 245, by + 132, bx + 165, by + 132, C_BLUE, width=4)
            dr.text((bx + 148, by + 162), "C±300°找平", font=f_bold(15), fill=C_BLUE)
            arrow(dr, bx + 345, by + 178, bx + 288, by + 178, C_RED, width=4)
            dr.text((bx + 448, by + 114), "外圆找平 TOOL_SET[71]/TOOL_SET[72]\n端反测量 TOOL_SET[74]/TOOL_SET[75] + 滚道端反距 TOOL_SET[73]\n可选跳过外圆测量 TECHNOLOGY[432]", font=f_reg(18), fill=C_SLATE)

    rbox(dr, [1700, 184, 3144, 1460], fill=C_CARD, outline=C_TEAL, width=4)
    dr.text((1736, 214), "二、磨削中心外圆在线量仪 3 级进给时序（J_GRIND_ONLINE.SPF）", font=f_bold(29), fill=C_TEAL)

    rbox(dr, [1736, 286, 3106, 940], radius=12, fill=C_TEAL_BG, outline=C_BORDER, width=2)
    arrow(dr, 1800, 860, 3050, 860, C_SLATE, width=4)
    dr.text((2940, 880), "余量 / 时间", font=f_bold(22), fill=C_SLATE)
    arrow(dr, 1820, 880, 1820, 320, C_SLATE, width=4)
    dr.text((1840, 310), "进给速度 F(mm/min) · 仅半精磨及以上(PROCESS[18]>=1)启用，粗磨不触发！", font=f_bold(20), fill=C_SLATE)

    steps = [
        (1820, 415), (2120, 415),
        (2120, 565), (2460, 565),
        (2460, 720), (2780, 720),
        (2780, 860), (2980, 860),
    ]
    dr.line(steps, fill=C_TEAL, width=7)
    dr.text((1845, 360), "阶段1: 初始进给 FA\n(M92 + $A_OUT[3]=1 + 稳5s)", font=f_bold(19), fill=C_BLUE)
    dr.text((2150, 495), "阶段2: 第一级减速 FMA[3]\n(量仪第 1 信号触发切换)", font=f_bold(20), fill=C_AMBER)
    dr.text((2480, 650), "阶段3: 第二级精进 FMA[2]\n(量仪第 2 信号触发微进)", font=f_bold(20), fill=C_PURPLE)
    dr.text((2790, 754), "到寸光磨 STA(INI[119]):\n延时后 M93 撤回量仪", font=f_bold(19), fill=C_RED)

    rbox(dr, [1736, 976, 3106, 1424], radius=12, fill=C_BG, outline=C_TEAL, width=2)
    dr.text((1764, 1002), "J_GRIND_ONLINE.SPF 关键 NC 指令、握手与安全退刀：", font=f_bold(25), fill=C_TEAL)
    notes = [
        "1. 触发前提：须同时满足 INI[149]=1、TECHNOLOGY[295]=1 且处于半精磨/精磨阶段",
        "   (PROCESS[18]>=1，粗磨不接通量仪)；依赖 MD21220 / MD21230 高速开关量切换 FMA。",
        "2. 握手时序：M92 伸出量仪并置 $A_OUT[3]=1 -> 等待 $A_IN[11]==1 就位信号稳定 5 秒 ->",
        "   进入 FA -> FMA[3] -> FMA[2] 三级进给 -> 到达终点尺寸后光磨 STA（INI[119] 秒）。",
        "3. 撤回与安全位：发 M93 缩回量仪并置 $A_OUT[3]=0 结束测量，随后砂轮退回安全位",
        "   （有 U 轴时 U 轴退至 INI[107]，无 U 轴时 X 轴退至 INI[10] 工件中心）。",
    ]
    for i, ln in enumerate(notes):
        col = C_DARK if i % 2 == 0 else C_SLATE
        dr.text((1764, 1064 + i * 55), ln, font=f_reg(20), fill=col)

    save_downsampled(im, "diag_probe_and_slot.png")


def main():
    draw_mcp_keys()
    draw_taper_convention()
    draw_var_dia_multipitch()
    draw_roller_calibration()
    draw_tooth_profiles()
    draw_probe_and_slot()
    print("All 6 technical diagrams generated cleanly.")


if __name__ == "__main__":
    main()
