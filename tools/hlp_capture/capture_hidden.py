"""Capture opened/expanded hidden-parameter HMI screenshots for one language (chs / eng / rus).

Follows the exact capture_lang.py / capture_set.py workflow:
  - Uses existing Creator packages (demo, ext_vw, ext_min, int_min, int_xz, ctr_u)
  - Resets configuration to factory defaults via unlock_setting + 重置数据
  - Applies temporary GUD helper presets (a_info.com override only)
  - Triggers EasyScreen dropdown CHANGE handlers via com_sel where needed
  - Captures 26 merged opened-parameter screenshots into raw/<lng>/ (raw/ for chs)

Usage (from Horizon-Juicer-manual root):
    python tools/hlp_capture/capture_hidden.py --lng eng --no-restore
    python tools/hlp_capture/capture_hidden.py --lng rus --no-restore
    python tools/hlp_capture/capture_hidden.py --lng chs
    python tools/hlp_capture/capture_hidden.py --lng eng --no-restore demo ext_min
"""
import argparse
import sys
import time

import inventory  # noqa: E402  parses --lng / HLP_LNG before hmi imports raw path
import capture_set as cs
import gud_helper
import hmi

S, com_sel, preset, prepare_default, finish = cs.S, cs.com_sel, cs.preset, cs.prepare_default, cs.finish
STD_PRESETS = dict(gud_helper.PRESETS)


def _presets(extra=None):
    p = {"VS1": STD_PRESETS["VS1"]}
    p.update(extra or {})
    gud_helper.PRESETS = p


def g_demo():
    """Backup/Restore active modes (backup custom vars + restore)."""
    _presets({"VS2": ("备份恢复开", gud_helper.only(("TECHNOLOGY[57]", 1)))})
    prepare_default("demo")
    preset("VS2")
    cs.to_welcome()
    hmi.welcome_main_menu()
    hmi.vs(2, 2000)                  # open a_backup_restore Mask0
    com_sel(470, 18, 1)              # 模式选择 -> 备份
    com_sel(495, 118, 1)             # 备份模式 -> 自定义变量
    S("backup_restore_backup")
    com_sel(470, 18, 2)              # 模式选择 -> 恢复
    S("backup_restore_restore")
    hmi.hs(8, 1200)                  # 返回 (auto resets CHOICE=0)
    preset("VS1")


def g_ext_vw():
    """External grinding main expanded options + worm mode + worm dressing."""
    _presets({
        "VS2": ("外磨扩展", gud_helper.only(("INI[87]", 0), ("RING[50]", 1), ("INI[39]", 1),
                                        ("TOOL_SET[20]", 2), ("TOOL_SET[17]", 1))),
        "VS3": ("蜗杆模式", gud_helper.only(("INI[87]", 1), ("INI[39]", 1))),
    })
    prepare_default("ext_vw")
    preset("VS2")
    com_sel(305, 38, 2)              # 对刀位置 -> 任意点 (reveals 位置)
    S("grind_main_ext_opts")
    preset("VS3")
    S("grind_main_worm")
    hmi.hs(3, 1800)
    S("dress_main_worm")
    preset("VS1")


def g_ext_min():
    """Process expanded/pressure/Y-manual, diachange only, planet flat, external form side-grind."""
    _presets({
        "VS2": ("工艺扩展", gud_helper.only(("WORK[5]", 1), ("SHAPE_MODEL[64]", 1), ("INI[149]", 1),
                                        ("TECHNOLOGY[368]", 0), ("TECHNOLOGY[127]", 1),
                                        ("TECHNOLOGY[360]", 1), ("PROCESS[16]", 0))),
        "VS3": ("工艺压力", gud_helper.only(("TECHNOLOGY[368]", 1), ("INI[149]", 0),
                                        ("WORK[5]", 0), ("SHAPE_MODEL[64]", 0), ("PROCESS[16]", 0))),
        "VS4": ("Y轴手动", gud_helper.only(("TECHNOLOGY[360]", 1), ("TECHNOLOGY[353]", 1),
                                       ("TECHNOLOGY[357]", 0))),
        "VS5": ("单独变径", gud_helper.only(("TECHNOLOGY[109]", 1), ("TECHNOLOGY[379]", 1))),
        "VS6": ("行星平顶", gud_helper.only(("DRESSER[115]", 1), ("SHAPE_MODEL[50]", 1))),
        "VS7": ("成型靠磨", gud_helper.only(("TECHNOLOGY[309]", 1))),
    })
    prepare_default("ext_min")
    preset("VS2")
    hmi.hs(2, 1800); hmi.vs(1, 1500)
    S("process_batch_opts")
    preset("VS3")
    hmi.hs(2, 1800); hmi.vs(1, 1500)
    S("process_batch_pressure")
    preset("VS4")
    hmi.hs(2, 1800); hmi.vs(5, 1500)
    com_sel(265, 58, 0)              # 自动计算 -> 关 (reveals 磨削实际.Y / 修整实际.Y)
    S("process_yaxis_manual")
    preset("VS5")
    hmi.vs(8, 1500)
    com_sel(480, 248, 1)             # 磨削模式 -> 单独变径
    S("grind_diachange_only")
    preset("VS6")
    hmi.hs(3, 1800); hmi.vs(8, 1200); hmi.vs(1, 1500)
    com_sel(330, 18, 1)              # 齿顶过渡 -> 平顶
    S("shape_planet_flat")
    preset("VS7")
    hmi.hs(3, 1800); com_sel(365, 10, 1); hmi.vs(7, 1500)
    S("roller_form_side_ext")
    hmi.hs(3, 1500); com_sel(365, 10, 0)
    preset("VS1")


def g_int_min():
    """Internal main opts, dressing opts/external/flat, form side-grind, extended/multi-line shapes."""
    _presets({
        "VS2": ("内磨扩展", gud_helper.only(("RING[50]", 1), ("INI[39]", 1))),
        "VS3": ("修整扩展", gud_helper.only(("DRESSER[59]", 1), ("TECHNOLOGY[303]", 1),
                                        ("TECHNOLOGY[59]", 1), ("DRESSER[6]", 0),
                                        ("INI[155]", 1), ("DRESSER[111]", 1), ("DRESSER[140]", 0))),
        "VS4": ("外部齿形", gud_helper.only(("DRESSER[111]", 1), ("DRESSER[140]", 2))),
        "VS5": ("平面修整", gud_helper.only(("TECHNOLOGY[432]", 1), ("DRESSER[5]", 4),
                                        ("DRESSER[115]", 0))),
        "VS6": ("成型靠磨", gud_helper.only(("TECHNOLOGY[309]", 1))),
        "VS7": ("三角扩展", gud_helper.only(("SHAPE_MODEL[7]", 1), ("DRESSER[112]", 1),
                                        ("SHAPE_MODEL[9]", 1), ("DRESSER[1]", 0), ("DRESSER[4]", 0))),
        "VS8": ("梯形扩展", gud_helper.only(("SHAPE_MODEL[27]", 1), ("SHAPE_MODEL[26]", 1),
                                        ("SHAPE_MODEL[75]", 1), ("DRESSER[1]", 0), ("DRESSER[4]", 0))),
        "HS1": ("梯形戴帽", gud_helper.only(("SHAPE_MODEL[27]", 1), ("SHAPE_MODEL[26]", 2),
                                        ("SHAPE_MODEL[75]", 1), ("DRESSER[1]", 0), ("DRESSER[4]", 0))),
        "HS2": ("双圆弧扩", gud_helper.only(("SHAPE_MODEL[111]", 1), ("SHAPE_MODEL[28]", 1),
                                        ("SHAPE_MODEL[78]", 1), ("DRESSER[40]", 1),
                                        ("DRESSER[1]", 0), ("DRESSER[4]", 0))),
    })
    prepare_default("int_min")
    preset("VS2")
    S("grind_main_int_opts")
    preset("VS3")
    hmi.hs(3, 1800)
    com_sel(365, 38, 0)              # 齿形 -> 三角 (ensure clean default)
    S("dress_main_opts")
    preset("VS4")
    hmi.hs(3, 1800)
    com_sel(170, 278, 1)             # 齿型调用选择 -> 外部模式1
    com_sel(170, 358, 1)             # 齿型模式 -> 多线
    hmi.click(75, 440, 300)          # move focus tooltip off dropdown value
    S("dress_main_ext_shape_mode1")
    com_sel(170, 278, 2)             # 齿型调用选择 -> 外部模式2
    hmi.click(75, 440, 300)          # move focus tooltip off dropdown value
    S("dress_main_ext_shape")
    preset("VS5")
    hmi.hs(3, 1800)
    com_sel(365, 38, 3)              # 齿形 -> 平面 (ADDON_SHAPE=0, PINGSHOW=1 -> item index 3)
    S("dress_main_flat")
    com_sel(365, 38, 0)              # restore 齿形 -> 三角
    preset("VS6")
    hmi.hs(3, 1800); com_sel(365, 10, 1); hmi.vs(7, 1500)
    S("roller_form_side_int")
    hmi.hs(3, 1500); com_sel(365, 10, 0)
    preset("VS7")
    hmi.hs(3, 1800); hmi.vs(1, 1500)
    S("shape_tri_ext")
    preset("VS8")
    hmi.hs(3, 1800); hmi.vs(2, 1500)
    S("shape_trap_ext")
    preset("HS1")
    hmi.hs(3, 1800); hmi.vs(2, 1500)
    S("shape_trap_cap")
    preset("HS2")
    hmi.hs(3, 1800); hmi.vs(3, 1500)
    com_sel(510, 18, 1)              # 倒角模式 -> 圆角
    S("shape_arc_ext")
    preset("VS1")


def g_int_xz():
    """Reverse-hole chamfer: single-track + X comp; auto-probe mode (requires ifIsAuto)."""
    _presets({
        "VS2": ("倒角单滚道", gud_helper.only(("INI[22]", 1), ("TECHNOLOGY[292]", 1),
                                          ("INI[23]", 1), ("TECHNOLOGY[387]", 1))),
        "VS3": ("倒角自动探", gud_helper.only(("INI[22]", 1), ("TECHNOLOGY[292]", 1),
                                          ("INI[23]", 2), ("TECHNOLOGY[387]", 0))),
    })
    prepare_default("int_xz")
    preset("VS2")
    hmi.vs(7, 1500)
    com_sel(465, 148, 1)             # 模式设置 -> 自动计算
    com_sel(530, 148, 1)             # 反向孔类型 -> 单滚道
    S("grind_chamfer_single")
    preset("VS3")
    hmi.vs(7, 1500)
    com_sel(465, 148, 2)             # 模式设置 -> 自动探测
    S("grind_chamfer_probe")
    preset("VS1")


def g_ctr_u():
    """Grinding center: select opts, OD online measure, OD dress opts, face dress opts."""
    _presets({
        "VS2": ("中心主扩展", gud_helper.only(("INI[149]", 1), ("INI[150]", 1),
                                          ("TOOL_SET[62]", 1), ("TOOL_SET[17]", 1),
                                          ("TECHNOLOGY[296]", 1))),
        "VS3": ("中心修扩展", gud_helper.only(("DRESSER[59]", 1), ("DRESSER[55]", 1))),
    })
    prepare_default("ctr_u")
    preset("VS2")
    com_sel(515, 18, 1)              # 变螺距使能 -> 变螺距/conversion
    S("center_select_opts")
    hmi.hs(5, 1800)
    S("center_od_grind_online")
    preset("VS3")
    hmi.hs(5, 1800); hmi.vs(3, 1500)
    S("center_od_dress_opts")
    preset("VS3")
    hmi.hs(6, 1800); hmi.vs(3, 1500)
    S("center_face_dress_opts")
    preset("VS1")


GROUPS = ["demo", "ext_vw", "ext_min", "int_min", "int_xz", "ctr_u"]

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-restore", action="store_true",
                    help="skip restoring SKR7620B baseline and chs language at exit")
    ap.add_argument("groups", nargs="*", help=f"subset of {GROUPS}")
    a = ap.parse_args()
    groups = a.groups or GROUPS
    print("capture_hidden language:", inventory.LANG, "groups:", groups)
    for g in groups:
        t0 = time.time()
        globals()["g_" + g]()
        print(g, "done in", round(time.time() - t0), "s", flush=True)
    if not a.no_restore:
        hmi.import_package("SKR7620B(#02-Latest20261119)")
        hmi.set_language("chs")
        cs.to_welcome()
