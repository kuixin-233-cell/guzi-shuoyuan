# 古字溯源 · 文字星海

> 给古汉语学习者的古文字溯源工作台：甲骨文、金文、小篆与楷书四体对照，配《说文解字》引文、造字解说、楷书笔顺描红、连连看、识别测验与学习笔记。

纯静态单页网页，零后端、零第三方 CDN，打开即用。

![首页](docs/screenshots/00-entry.png)
![文字资料库](docs/screenshots/01-library.png)
![楷书笔顺](docs/screenshots/05-stroke.png)
![古字连连看](docs/screenshots/02-game.png)
![识别测验](docs/screenshots/03-quiz.png)

## 功能

- **文字资料库**：收录 182 个常用字（天象 / 地理 / 植物 / 动物 / 人体 / 器物 / 动作 七大类）。每个字有拼音、释义、造字解说、《说文解字》引文和甲骨文·金文·小篆·楷书四体对照；支持按汉字 / 拼音 / 释义检索、按类别筛选，也可以自己新增汉字、补图或手绘字形。
- **楷书笔顺**：字卡「楷书」格右上角的播放按钮 → 弹出笔顺演示，可「播放笔顺」或「我来描红」跟着一笔一笔写（基于开源 [hanzi-writer](https://github.com/chanind/hanzi-writer) 与 [hanzi-writer-data](https://github.com/chanind/hanzi-writer-data)，182 字数据已打包在仓库里，离线可用）。
- **古字连连看**：左看古文字形、右识现代汉字，两两配对；三档难度，记分、连击、计时和最高分。
- **识别测验**：看古字、写今字，可选题数、范围与字形（甲骨文 / 金文 / 小篆），交卷判分并自动收进错题本。
- **学习笔记**：收藏生字、写普诵笔记、错题重练、今日复习（间隔回顾），支持导出 / 导入备份。
- **纯鼠标 / 触控操作**：所有功能用鼠标点击、键盘即可完成，不请求摄像头、不加载识别模型。
- **本地优先**：收藏、笔记、错题、自定义字都存在浏览器 localStorage 里，换设备前用「导出备份」搬走。字体（思源宋体 / 马善政毛笔楷书 / Orbitron 的子集 woff2）也已随仓库自托管，不依赖 Google Fonts，国内网络和断网都能正常显示。
- **动效（GSAP 3.15.1，本地打包）**：进文字库时卡片错落入场、甲骨/金文/小篆字形被一道“刀口”从左到右擦出；点「造字」展开解说时其余卡片用 Flip 平滑让位；笔顺弹窗从点的那个小按钮“长”出来、收起时缩回按钮；连连看连对时两枚棋子炸开光屑、配错一起抖；测验交卷后「正 / 误」朱印逐格盖下；学习笔记顶部统计数字从 0 跳到位。只动内页，首页星盘入口保持原样；浏览器开了“减少动态效果”或动效脚本没加载时自动退回原来的静态样式，功能不受影响。

## 本地运行

需要 Node.js（仅用于起一个本地静态服务器）：

```bash
node tools/preview-server.cjs
# 打开 http://127.0.0.1:4173/
```

不装 Node 也可以直接双击 `index.html` 使用全部功能（笔顺数据、字体都从本地 `assets/` 读取，`file://` 下同样可用）。

## 发布到 GitHub Pages

本仓库本身就是一个可发布的站点根目录，没有构建步骤：

1. 在 GitHub 新建一个公开仓库，例如 `guzi-shuoyuan`（不勾选 Initialize with README）。
2. 把本地仓库推上去（见下方「推送到 GitHub」）。
3. 仓库页 → **Settings → Pages** → Build and deployment → Source 选 **Deploy from a branch** → Branch 选 `main`、目录选 `/ (root)` → **Save**。
4. 等 1–2 分钟，访问 `https://<你的 GitHub 用户名>.github.io/guzi-shuoyuan/`。

仓库根目录已经放好 `.nojekyll`，避免 GitHub Pages 的 Jekyll 处理干扰静态资源。站点本身约 3.4 MB：单页（约 116 KB）+ 动效库 gsap.min.js + Flip.min.js（约 97 KB）+ 字库 + 456 个 SVG 字形（1.9 MB）+ 自托管字体子集（约 760 KB）+ 笔顺数据（约 360 KB），没有后台预取。

## 推送到 GitHub

```bash
git remote add origin https://github.com/<你的用户名>/guzi-shuoyuan.git
git push -u origin main
```

首次 push 时 Git Credential Manager 会弹出浏览器让你登录 GitHub 授权；授权只在本机保存，不要把密码、token 或验证码发到任何聊天窗口。

## 目录结构

```
index.html                 单页应用（界面 + 逻辑 + 内置样式）
chars.js                   字库数据（182 字：释义、解说、说文引文…）
manifest.webmanifest       PWA 清单（可“添加到主屏幕”）
assets/favicon.svg         站点图标
assets/glyphs/             古文字形 SVG（甲骨文 o / 金文 j / 小篆 s）+ 清单 manifest.js
assets/hanzi-data/         楷书笔顺数据包 hanzi-data.js（hanzi-writer-data，Arphic 许可）
assets/vendor/             hanzi-writer.min.js（笔顺动画库，MIT）、gsap.min.js + Flip.min.js（GSAP 3.15.1 动效库，标准免费许可）
assets/fonts/              自托管字体子集 woff2（Noto Serif SC / Ma Shan Zheng / Orbitron，OFL）
assets/licenses/           第三方许可原文
tools/
  preview-server.cjs       本地预览服务器
  validate_data.py         数据体检（字头字段、字形清单、引用完整性）
  fetch_glyphs.py          从字源网重新抓取字形 SVG + 生成 manifest / meta
  merge_sw.py              把 tools/meta.json 里的《说文》引文合并进 chars.js
  fetch_hanzi_data.py      重新生成笔顺数据包（需联网 + node）
  meta.json                《说文》引文中间数据
docs/screenshots/          README 截图
.github/workflows/         每次 push 自动跑数据体检
```

## 数据体检与维护

```bash
python tools/validate_data.py
```

当前结果：182 字，甲骨文 134 / 金文 140 / 小篆 182，共 456 个字形文件；171 字有《说文》引文，缺 11 个：星 雷 雪 川 花 龙 户 册 琴 宫 关（欢迎补全）。

- 想加字：在 `index.html` 的「新增汉字」里加，或直接按现有格式往 `chars.js` 写一条，再跑一遍体检。
- 想重抓字形：`python tools/fetch_glyphs.py`（它会访问 hanziyuan.net，请低频使用、别给源站添麻烦）。
- 每次 push 到 GitHub，Actions 会自动跑 `tools/validate_data.py`，数据结构坏了会及时报警。

## 数据来源与许可

- 代码与自写文本：MIT（见 [LICENSE](LICENSE)）。
- 古文字形 SVG：抓取整理自 [Chinese Etymology 字源](https://hanziyuan.net)，仅供学习研究，**不在 MIT 许可内**；《说文解字》引文为公有领域古籍原文。
- 楷书笔顺：笔画数据来自 [hanzi-writer-data](https://github.com/chanind/hanzi-writer-data)（Arphic Public License），动画库 [hanzi-writer](https://github.com/chanind/hanzi-writer)（MIT）。
- 字体子集：[Noto Serif SC](https://github.com/notofonts/noto-cjk)、[Ma Shan Zheng](https://fonts.google.com/specimen/Ma+Shan+Zheng)、[Orbitron](https://fonts.google.com/specimen/Orbitron)，均为 SIL Open Font License 1.1，许可原文在 `assets/licenses/`。
- 动效库：[GSAP](https://gsap.com) 3.15.1（核心 + Flip 插件），按 Webflow 的 [Standard "No Charge" GSAP License](https://gsap.com/standard-license/) 使用（个人与商用均免费），说明与来源见 `assets/licenses/GSAP-LICENSE.txt`。

详见 [NOTICE.md](NOTICE.md)。

## 可以继续完善的方向

- 补齐上面 11 个字的《说文》引文。
- 给自定义新增字也补上笔顺数据（目前笔顺数据包只含内置的 182 字）。
- 加字形拆解 / 六书标注（可参考 [cjkvi-ids](https://github.com/cjkvi/cjkvi-ids)）。
- 加 Service Worker 做离线缓存与「添加到主屏幕」后的秒开。
- 补更多字（按年级课标字表 / 常用 500 字扩展）。
