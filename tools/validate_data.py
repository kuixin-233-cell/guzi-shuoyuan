# -*- coding: utf-8 -*-
"""古字溯源 · 数据体检脚本（只用 Python 标准库，CI 里也会跑）。

检查：
  1. chars.js 每条字头：必需字段齐全、无重复字头、分类合法
  2. assets/glyphs/manifest.js：每个字头都有形源、清单里的文件都存在、没有孤儿 svg
  3. index.html 引用的资源存在
  4. 提示项（不判失败）：缺《说文》引文的字

用法：python tools/validate_data.py
退出码：0 = 通过（可以有提醒）；1 = 有错误
"""
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATS = {"天象", "地理", "植物", "动物", "人体", "器物", "动作"}
REQUIRED = ["c", "q", "p", "cat", "def", "org"]


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def parse_chars(src):
    entries = []
    field_re = re.compile(r'(\w+):"((?:[^"\\]|\\.)*)"')
    for lineno, line in enumerate(src.split("\n"), 1):
        s = line.strip()
        if not s.startswith('{c:"'):
            continue
        d = {k: v for k, v in field_re.findall(s)}
        d["_line"] = lineno
        entries.append(d)
    return entries


def main():
    errors, warns = [], []

    src = read("chars.js")
    entries = parse_chars(src)
    if len(entries) < 100:
        errors.append(f"chars.js 只解析出 {len(entries)} 条字头，疑似格式被改坏")

    seen = {}
    for e in entries:
        c = e.get("c", "?")
        for k in REQUIRED:
            if not e.get(k):
                errors.append(f"{c}（第 {e['_line']} 行）缺字段 {k}")
        if e.get("cat") not in CATS:
            errors.append(f"{c} 分类不在已知范围：{e.get('cat')!r}")
        if c in seen:
            errors.append(f"字头重复：{c}（第 {seen[c]} 行与第 {e['_line']} 行）")
        seen[c] = e["_line"]
        if e.get("sw") and re.fullmatch(r"[a-z0-9 ]+", e["sw"]):
            errors.append(f"{c} 的说文引文像是拼音脏数据：{e['sw']!r}")

    # 字形清单
    msrc = read("assets/glyphs/manifest.js")
    m = re.search(r"window\.GLYPHS\s*=\s*(\{.*\})\s*;", msrc, re.S)
    if not m:
        errors.append("assets/glyphs/manifest.js 解析失败")
        glyphs = {}
    else:
        try:
            glyphs = json.loads(m.group(1))
        except json.JSONDecodeError as ex:
            errors.append(f"assets/glyphs/manifest.js 不是合法 JSON：{ex}")
            glyphs = {}

    glyph_dir = os.path.join(ROOT, "assets", "glyphs")
    files = {f for f in os.listdir(glyph_dir) if f.endswith(".svg")}
    listed = set()
    slot_count = {"o": 0, "j": 0, "s": 0}
    for c, slots in glyphs.items():
        if not slots:
            errors.append(f"{c} 在字形清单里没有任何字形")
            continue
        for slot, fname in slots.items():
            listed.add(fname)
            if slot in slot_count:
                slot_count[slot] += 1
            if not os.path.isfile(os.path.join(glyph_dir, fname)):
                errors.append(f"清单列了 {fname}，但 assets/glyphs/ 里没有这个文件")
    for c in seen:
        if c not in glyphs:
            warns.append(f"{c} 没有收录任何古文字形")
    for f in sorted(files - listed):
        warns.append(f"孤儿字形文件（清单里没引用）：{f}")

    # index.html 引用
    html = read("index.html")
    for ref in ("chars.js", "assets/glyphs/manifest.js"):
        if ref not in html:
            errors.append(f"index.html 里找不到引用：{ref}")
    for ref in ("assets/glyphs/manifest.js", "chars.js"):
        if not os.path.isfile(os.path.join(ROOT, ref)):
            errors.append(f"缺少文件：{ref}")

    no_sw = [c for c in seen if not any(e.get("c") == c and e.get("sw") for e in entries)]

    print(f"字头：{len(entries)} 个")
    print(f"字形：甲骨文(o) {slot_count['o']} / 金文(j) {slot_count['j']} / 小篆(s) {slot_count['s']}，文件 {len(files)} 个")
    print(f"有《说文》引文：{len(entries) - len(no_sw)} 个")
    if no_sw:
        print(f"提醒 · 缺《说文》引文（{len(no_sw)}）：{' '.join(no_sw)}")
    for w in warns:
        print("提醒 ·", w)
    for er in errors:
        print("错误 ·", er)
    print("结论：" + ("通过" if not errors else f"未通过（{len(errors)} 个错误）"))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
