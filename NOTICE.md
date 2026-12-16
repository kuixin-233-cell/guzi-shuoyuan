# 数据来源与使用说明

本项目是面向古汉语学习者的非商业学习工具。站内的各类内容来路不同，使用前请留意：

| 内容 | 位置 | 来源 | 说明 |
|---|---|---|---|
| 古文字形 SVG（甲骨文 / 金文 / 小篆） | `assets/glyphs/*.svg` | [Chinese Etymology 字源](https://hanziyuan.net)（Richard Sears） | 由 `tools/fetch_glyphs.py` 抓取整理，仅供学习研究之用；不在 MIT 许可范围内，请勿直接商用或大规模再分发。正式公开或商用前建议先确认源站条款或联系作者取得许可。 |
| 《说文解字》引文 | `chars.js` 的 `sw` 字段、`tools/meta.json` | 《说文解字》（许慎，东汉，公有领域），转引自字源网 | 古籍原文属公有领域；个别字暂缺（见 `tools/validate_data.py` 的提醒）。 |
| 释义、造字解说、拼音、分类、界面代码 | `chars.js`、`index.html` | 本项目编写 | 随项目以 MIT 许可发布；字理讲解为学习性整理，如用于学术引用请以《说文解字》《甲骨文字典》等原书为准。 |
| 楷书笔顺数据 | `assets/hanzi-data/hanzi-data.js` | [hanzi-writer-data](https://github.com/chanind/hanzi-writer-data)（David Chanin） | 笔画与中线数据取自 Make Me a Hanzi 项目，按 Arphic Public License 分发，原文见 `assets/licenses/ARPHICPL.TXT`；本仓库只打包了 182 个内置字。 |
| 笔顺动画库 | `assets/vendor/hanzi-writer.min.js` | [hanzi-writer](https://github.com/chanind/hanzi-writer) v3.7.3（David Chanin） | MIT 许可，原文见 `assets/licenses/hanzi-writer.LICENSE`。 |
| 动效库（卡片入场刻写 / Flip / 粒子 / 朱印 / 跳字） | `assets/vendor/gsap.min.js`、`assets/vendor/Flip.min.js` | [GSAP](https://gsap.com) 3.15.1（GreenSock / Webflow） | 按 Standard "No Charge" GSAP License（2025-04-30 生效）使用：个人与商业项目均免费，含原会员插件如 Flip；不得用于与 Webflow 可视化动画搭建器直接竞争的产品。说明与来源见 `assets/licenses/GSAP-LICENSE.txt`。 |
| 字体子集 | `assets/fonts/*.woff2` | Noto Serif SC（Google / Adobe）、Ma Shan Zheng（马善政）、Orbitron（Matt McInerney） | 均以 SIL Open Font License 1.1 发布，本仓库用 fontTools 按站内用字做了子集化；许可原文见 `assets/licenses/OFL-*.txt`。 |

如果你要二次使用本仓库：代码部分欢迎 fork；**字形数据请替换成你自己获取/获得授权的数据**，或保留署名并仅作学习用途。
