# -*- coding: utf-8 -*-
# 古字溯源 · 字形批量下载器
# 从 hanziyuan.net (Chinese Etymology 字源) 抓取每个字的甲骨文/金文/小篆 SVG 矢量字形
# 用法: python fetch_glyphs.py
import urllib.request, urllib.parse, http.cookiejar, re, base64, json, time, os, sys, html as htmllib

BASE = "https://hanziyuan.net"
# 脚本位于 <仓库>/tools/ 下，站点文件（chars.js、assets/glyphs）在仓库根目录
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = ROOT
META_PATH = os.path.join(ROOT, "tools", "meta.json")
GLYPHS = os.path.join(ROOT, "assets", "glyphs")
os.makedirs(GLYPHS, exist_ok=True)

def load_entries():
    src = open(os.path.join(OUT, "chars.js"), encoding="utf-8").read()
    pairs = re.findall(r'\{c:"(.+?)",q:"(.+?)"', src)
    seen, entries = set(), []
    for c, q in pairs:
        if c in seen:
            continue
        seen.add(c)
        queries = [q] + ([c] if c != q else [])
        entries.append((c, queries))
    return entries

cj = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
opener.addheaders = [
    ("User-Agent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"),
    ("Accept-Language", "zh-CN,zh;q=0.9,en;q=0.8"),
]

def refresh_cookies():
    cj.clear()
    try:
        opener.open(BASE + "/", timeout=30).read()
    except Exception as e:
        print("cookie refresh failed:", e)
        time.sleep(3)

def bronze_token():
    for ck in cj:
        if ck.name == "Bronze":
            return ck.value
    return ""

def fetch_etymology(char, retry=1):
    b = bronze_token()
    data = urllib.parse.urlencode({"chinese": char, "Bronze": b}).encode("utf-8")
    cp = ord(char[0])
    req = urllib.request.Request(BASE + "/etymology", data=data, method="POST")
    req.add_header("Origin", BASE)
    req.add_header("Referer", BASE + "/")
    req.add_header("X-Requested-With", "XMLHttpRequest")
    req.add_header("Chinese", str(cp))
    req.add_header("Seal", b)
    req.add_header("Accept-Encoding", "identity")
    try:
        resp = opener.open(req, timeout=45)
        return resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        if e.code in (404, 403, 400) and retry > 0:
            refresh_cookies()
            time.sleep(1.5)
            return fetch_etymology(char, retry - 1)
        raise

def parse_response(text):
    m = re.search(r"<style[^>]*>(.*?)</style>", text, re.S)
    result = {"glyphs": {}, "sw": "", "pinyin": "", "count": 0}
    if m:
        s = m.group(1)
        rules = re.findall(r"#(etymology[A-Z]\d+)\s*\{\s*background-image:\s*url\('data:image/svg\+xml;base64,([^']+)'\)", s)
        for k, v in rules:
            pref = k[9]  # J / B / S / L
            result["glyphs"].setdefault(pref, v)
            result["count"] += 1
    mm = re.search(r"Shuowen 说文解字:</b>\s*(.*?)</p>", text, re.S)
    if mm:
        result["sw"] = htmllib.unescape(re.sub(r"<[^>]+>", "", mm.group(1))).strip()
    mp = re.search(r"Main pronunciation 主要发音:</b>\s*([^<]*)", text)
    if mp:
        result["pinyin"] = htmllib.unescape(mp.group(1)).strip()
    return result

def save_svg(char_code, slot, b64):
    try:
        svg = base64.b64decode(b64).decode("utf-8", "replace")
    except Exception:
        return None
    if "<svg" not in svg:
        return None
    fname = f"{char_code}_{slot}.svg"
    with open(os.path.join(GLYPHS, fname), "w", encoding="utf-8") as f:
        f.write(svg)
    return fname

def main():
    entries = load_entries()
    print(f"total chars: {len(entries)}", flush=True)
    refresh_cookies()
    manifest, meta, missing = {}, {}, []
    for idx, (c, queries) in enumerate(entries):
        got = {}
        sw = ""
        for qi, query in enumerate(queries):
            need = [k for k in ("J", "B", "S", "L") if k not in got]
            if not need:
                break
            try:
                text = fetch_etymology(query)
            except Exception as e:
                print(f"[{idx+1}] {c} query={query} ERROR {e}", flush=True)
                refresh_cookies()
                continue
            r = parse_response(text)
            for pref, b64 in r["glyphs"].items():
                got.setdefault(pref, b64)
            if r["sw"] and not sw:
                sw = r["sw"]
            time.sleep(0.4)
        entry = {}
        if "J" in got:
            f = save_svg(c, "o", got["J"]);  entry["o"] = f if f else None
        if "B" in got:
            f = save_svg(c, "j", got["B"]);  entry["j"] = f if f else None
        seal = got.get("S") or got.get("L")
        if seal:
            f = save_svg(c, "s", seal);      entry["s"] = f if f else None
        entry = {k: v for k, v in entry.items() if v}
        if entry:
            manifest[c] = entry
        else:
            missing.append(c)
        if sw:
            meta[c] = {"sw": sw}
        have = "/".join(k for k in ("o", "j", "s") if k in entry) or "无"
        print(f"[{idx+1}/{len(entries)}] {c} -> {have}", flush=True)
    with open(os.path.join(GLYPHS, "manifest.js"), "w", encoding="utf-8") as f:
        f.write("// 字形清单：由 fetch_glyphs.py 自动生成（数据源：hanziyuan.net 字源）\n")
        f.write("window.GLYPHS = ")
        f.write(json.dumps(manifest, ensure_ascii=False, indent=0))
        f.write(";\n")
    with open(META_PATH, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)
    print(f"DONE. glyphs for {len(manifest)} chars, missing {len(missing)}: {''.join(missing)}", flush=True)

if __name__ == "__main__":
    main()
