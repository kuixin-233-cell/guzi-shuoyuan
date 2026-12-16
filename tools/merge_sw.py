# -*- coding: utf-8 -*-
"""把 tools/meta.json 中的《说文解字》引文合并进 chars.js 的 sw 字段。

用法：在仓库根目录或任意位置执行 `python tools/merge_sw.py`。
已经是 sw 字段的条目会跳过，重复运行不会产生重复字段。
"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
META = os.path.join(ROOT, "tools", "meta.json")

meta = json.load(open(META, encoding="utf-8"))

# 剔除脏数据（纯拼音）
clean = {}
for k, v in meta.items():
    sw = (v.get("sw") or "").strip()
    if not sw:
        continue
    if re.fullmatch(r"[a-z0-9 ]+", sw):  # 拼音混进来了
        continue
    clean[k] = sw

def esc(s):
    return s.replace("\\", "\\\\").replace('"', '\\"')

src = open(os.path.join(ROOT, "chars.js"), encoding="utf-8").read()
lines = src.split("\n")
out, merged, skipped = [], 0, 0
pat = re.compile(r'^(\{c:"(.+?)".*)\}(,?)$')

for ln in lines:
    m = pat.match(ln)
    if m and m.group(2) in clean:
        c = m.group(2)
        if 'sw:"' in m.group(1):  # 已有说文引文，不重复追加
            out.append(ln)
            skipped += 1
            continue
        sw = esc(clean[c])
        if len(sw) > 120:  # 过长的截断，加省略号
            sw = sw[:120] + "……"
        out.append(m.group(1) + ',sw:"' + sw + '"}' + m.group(3))
        merged += 1
    else:
        out.append(ln)

open(os.path.join(ROOT, "chars.js"), "w", encoding="utf-8", newline="\n").write("\n".join(out))
print("merged:", merged, "already has sw:", skipped, "available:", len(clean))
