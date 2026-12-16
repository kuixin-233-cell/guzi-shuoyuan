#!/usr/bin/env python3
"""重新生成楷书笔顺数据包 assets/hanzi-data/hanzi-data.js

数据来源：https://github.com/chanind/hanzi-writer-data （npm 包 hanzi-writer-data）
许可：Arphic Public License（见 assets/licenses/ARPHICPL.TXT）

用法：python tools/fetch_hanzi_data.py
需要联网（下载 npm 包）与本机的 node（用来读取 chars.js 的字表）。
"""
import io
import json
import os
import subprocess
import sys
import tarfile
import tempfile
import urllib.request

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARBALL = "https://registry.npmjs.org/hanzi-writer-data/-/hanzi-writer-data-2.0.1.tgz"
OUT_DIR = os.path.join(ROOT, "assets", "hanzi-data")
OUT_FILE = os.path.join(OUT_DIR, "hanzi-data.js")


def load_chars():
    code = r"""
const fs=require('fs'),vm=require('vm');
const ctx={window:{}}; vm.createContext(ctx);
vm.runInContext(fs.readFileSync(process.argv[1],'utf8'),ctx);
const C=ctx.window.CHARS; const arr=Array.isArray(C)?C:Object.keys(C).map(k=>C[k]);
console.log(JSON.stringify(arr.map(x=>x.c)));
"""
    out = subprocess.run(["node", "-e", code, os.path.join(ROOT, "chars.js")],
                         capture_output=True, text=True, encoding="utf-8", check=True).stdout
    return json.loads(out)


def main():
    chars = load_chars()
    print("字表：%d 字" % len(chars))
    print("下载：" + TARBALL)
    req = urllib.request.Request(TARBALL, headers={"User-Agent": "guzi-shuoyuan-fetch/1.0"})
    data = urllib.request.urlopen(req, timeout=300).read()
    print("已下载 %.1f MB" % (len(data) / 1048576))
    os.makedirs(OUT_DIR, exist_ok=True)
    bundle, missing = {}, []
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tf:
        names = set(tf.getnames())
        for ch in chars:
            name = "package/%s.json" % ch
            if name not in names:
                missing.append(ch)
                continue
            bundle[ch] = json.loads(tf.extractfile(name).read().decode("utf-8"))
        for extra in ("ARPHICPL.TXT",):
            nm = "package/" + extra
            if nm in names:
                lic_dir = os.path.join(ROOT, "assets", "licenses")
                os.makedirs(lic_dir, exist_ok=True)
                open(os.path.join(lic_dir, extra), "wb").write(tf.extractfile(nm).read())
    with open(OUT_FILE, "w", encoding="utf-8", newline="\n") as f:
        f.write("/* 楷书笔顺数据（笔画 + 中线）来源：https://github.com/chanind/hanzi-writer-data ，Arphic Public License，见 assets/licenses/ARPHICPL.TXT */\n")
        f.write("window.HZ_DATA=" + json.dumps(bundle, ensure_ascii=False, separators=(",", ":")) + ";\n")
    strokes = sum(len(v.get("strokes", [])) for v in bundle.values())
    print("写入 %s：%d 字 / 共 %d 画 / %.0f KB%s" % (
        os.path.relpath(OUT_FILE, ROOT), len(bundle), strokes, os.path.getsize(OUT_FILE) / 1024,
        ("；缺：" + "".join(missing)) if missing else ""))


if __name__ == "__main__":
    main()
