"""Config-variant label check for the help text.

One text id in almc_<lng>.txt can have several versions for different machine types, e.g.
85344 V-W ;ifIsNotUW / U-W ;ifIsUW, or 85714 安全位置.X ;ifIsNotHasU / 安全位置.U ;ifIsHasU.
check_mapping.py compares a field with only one version, so a help entry that names just one of them
(e.g. always "U-W") passes there. This script takes every HMI field with a help link, and for every
version of its label / option texts that can occur with the field's own config marks, checks that a help
entry for that anchor whose marks do not exclude the version names it (name, range or text).

Fix a finding by splitting the help entry into one entry per configuration (marks ifIsUW / ifIsNotUW etc.,
the second one with `dup: true`), or name all versions in one entry.

Usage: python tools/hlp_capture/check_variants.py [--lng chs|eng|rus]
"""
import collections
import glob
import os
import re

import yaml

import inventory

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "hlp_src", inventory.LANG)
MARK = re.compile(r"\bifIs[A-Za-z0-9]+")

# switch icons / symbols (\\P_001.png, ○ ●) are not names
ICON = re.compile(r"\.png$|^[○●]$")

# a marker implies broader ones (an entry marked ifIsUW is also internal and not XW)
IMPLIED = {"ifIsScrewTap": {"ifIsExternal"}, "ifIsCenter": {"ifIsInternal"}, "ifIsInternalOnly": {"ifIsInternal"},
           "ifIsUW": {"ifIsInternal", "ifIsNotXW"}, "ifIsXW": {"ifIsNotUW"}, "ifIsHasU": {"ifIsInternal"}}

# entries that intentionally use one combined name for several labels
ALLOW = {
    "S4D2": "初始接触.V/.U（初始左端/右端接触）combined name for the single and double roller labels",
    "S4D3": "当前接触.V/.U（当前左端/右端接触）combined name for the single and double roller labels",
    "S4D23": "初始接触 / 当前接触 shared by the V/U and X roller pages",
}


def variants():
    out = collections.defaultdict(list)
    with open(inventory.LNG, encoding="utf-8-sig", errors="ignore") as f:
        for line in f:
            m = re.match(r'\s*(\d+)\s+\d+\s+\d+\s+"(.*?)"(.*)', line)
            if m and not ICON.search(m.group(2)):
                out[m.group(1)].append((m.group(2), set(MARK.findall(m.group(3)))))
    return {k: v for k, v in out.items() if len({t for t, _ in v}) > 1}


def opposite(a):
    if a == "ifIsInternal":
        return {"ifIsExternal"}
    if a == "ifIsExternal":
        return {"ifIsInternal"}
    if a.startswith("ifIsNot"):
        return {"ifIs" + a[7:]}
    return {"ifIsNot" + a[4:]}


def closure(ms):
    ms = set(ms)
    for m in list(ms):
        ms |= IMPLIED.get(m, set())
    return ms


def compatible(a, b):
    a, b = closure(a), closure(b)
    return not any(opposite(x) & b for x in a)


def help_entries():
    """anchor -> [(marks, name + range + text)]; marks include the enclosing block marks."""
    out = collections.defaultdict(list)
    for p in glob.glob(os.path.join(SRC, "section_*.yaml")):
        with open(p, encoding="utf-8") as f:
            doc = yaml.safe_load(f)

        def walk(node, marks):
            if isinstance(node, dict):
                ms = marks | set(node.get("marks") or [])
                pid = node.get("id")
                if isinstance(pid, str) and re.match(r"S\d+D\d+$", pid):
                    out[pid].append((ms, " ".join(str(node.get(k, "")) for k in ("name", "range", "text"))))
                for v in node.values():
                    walk(v, ms)
            elif isinstance(node, list):
                for v in node:
                    walk(v, marks)
        walk(doc, set())
    return out


def com_fields():
    """(file, line, field marks, text ids, help anchor) for every DEF / softkey with a help link."""
    for p in sorted(glob.glob(os.path.join(inventory.PROJ, "*.com"))):
        stack = []
        with open(p, encoding="utf-8-sig", errors="ignore") as f:
            for n, line in enumerate(f, 1):
                if "DEF" not in line:
                    b = re.search(r";\s*(ifIs\w+?)Begin", line)
                    e = re.search(r";\s*(ifIs\w+?)End", line)
                    if b:
                        stack.append(b.group(1))
                        continue
                    if e:
                        if stack:
                            stack.pop()
                        continue
                if not re.match(r"\s*(DEF|[HV]S\d)", line):
                    continue
                a = re.search(r'"UserGuide/section_\d+\.html"\s*,\s*"(S\d+D\d+)"', line)
                if not a:
                    continue
                code, _, comment = line.partition(";")
                yield (os.path.basename(p), n, set(stack) | set(MARK.findall(comment)),
                       set(re.findall(r"\$(\d{5})", code)), a.group(1))


def norm(s):
    return re.sub(r"\s+", "", s).lower()


def main():
    vs, entries = variants(), help_entries()
    issues, seen = [], set()
    for f, n, fm, ids, anchor in com_fields():
        if anchor in ALLOW:
            continue
        for i in sorted(ids & set(vs)):
            for text, vm in vs[i]:
                if not compatible(vm, fm) or (anchor, i, text) in seen:
                    continue
                seen.add((anchor, i, text))
                ents = [t for ms, t in entries.get(anchor, []) if compatible(ms, vm | fm)]
                if not ents:
                    issues.append(f"{anchor} ${i} 「{text}」 {sorted(vm)}: no help entry for this configuration ({f}:{n})")
                elif not any(norm(text) in norm(t) for t in ents):
                    issues.append(f"{anchor} ${i} 「{text}」 {sorted(vm)}: help entry does not name it ({f}:{n})")
    print(f"== variant labels: {len(issues)}")
    for x in sorted(issues):
        print("  ", x)
    print("TOTAL", len(issues))


if __name__ == "__main__":
    main()
