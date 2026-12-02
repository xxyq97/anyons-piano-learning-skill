# Anyons' Piano Learning Skill 🎹

一个专为**刚学钢琴不久、想直接上手弹奏自己喜欢曲子的新手**打造的 AI Agent Skill。

上传任意**简谱**或**五线谱**钢琴谱图片，即可自动解析读谱、补全符合**中央音乐学院（CCOM）规范**的指法/踏板/演奏记号、执行严格的音高与节拍自动化校验，并输出一份**高清 SVG 矢量排版、支持随点随播、五线谱/简谱一键切换、分手慢练与虚拟键盘同步亮键**的交互式钢琴练习谱。

---

## ✨ 核心亮点

1. **双谱图片智能解析（简谱 & 五线谱）**
   - 严格区分五线谱固定调与简谱首调（`1 = X`）换算逻辑，逐小节核对调号、临时升降号（小节内有效）、高低音点、减时线、附点与跨小节延音线，杜绝“声调跑偏”与“丢拍多拍”。
2. **中央音乐学院（CCOM）规范记谱标准**
   - **大谱表与规范排版**：高/低音谱表花括号连结、规范符干朝向（三线分界）、按拍编组连杠、清晰小节号与复纵线/终止线；
   - **初学者友好指法（`1–5`）**：遵循自然手型、顺指/穿指/跨指与同音换指逻辑，自动为原谱缺失处补全科学指法；
   - **规范踏板与演奏记号**：支持 `Ped. ... *` 切分踏板标记、力度层级（`ppp`–`ff`、`cresc.`、`dim.`）、连线（Legato）、跳音（Staccato）、保持音（Tenuto）、重音（Accent）与速度表情术语。
3. **高清矢量排版 + 随点随播交互体验**
   - **随点随播**：点击任意小节立即从该小节精准起播，播放头实时高亮并平滑滚动跟随；
   - **五线谱 ↔ 简谱一键双视图切换**：同一份精准乐谱数据同时渲染标准五线谱大谱表与标准简谱，帮新手无痛过渡到五线谱视奏；
   - **专为练琴设计的控制栏**：
     - 左右手分手练（`双手合奏` / `仅右手` / `仅左手`）；
     - 自由调速（`50%–125%` 慢速跟练）+ 内置节拍器（强弱拍提示）；
     - A–B 小节区间循环练习（攻克难点乐句）；
     - 实时移调（原调 / C 调全白键友好模式）；
     - 底部**实时钢琴键盘同步亮键**（左右手分色高亮 + 实时显示音名与指法）；
     - 一键打印 / 导出白底高清 A4 PDF。
4. **强制自动化音高 & 节拍质检门禁（`validate_score.py`）**
   - 每次生成琴谱前自动校验：全曲每小节左右手拍数误差 `< 1e-6`、所有音符均在 88 键合法音域、和弦音低到高排序、延音线首尾音高 100% 匹配、指法 `1–5` 合法、和弦跨度对新手友好度检查，确保**声调标准、节拍正确、不出现明显错误**。

---

## 📁 目录结构

```text
anyons-piano-learning-skill/
├── README.md                                        # 项目文档（本文件）
├── LICENSE                                          # MIT 协议
├── .gitignore                                       # Git 忽略配置
├── plugin.json                                      # Antigravity 插件清单
├── assets/
│   └── logo.svg                                     # 矢量图标
└── skills/
    └── anyons-piano-learning-skill/
        ├── SKILL.md                                 # Skill 主指令（核心工作流）
        ├── references/
        │   ├── ccom-notation-standard.md            # 中央音乐学院钢琴记谱/指法/踏板/演奏记号规范
        │   ├── sheet-image-ocr-workflow.md          # 简谱 & 五线谱图片高精度读谱防错 SOP
        │   └── score-schema-spec.md                 # 统一 JSON 乐谱数据结构规范
        ├── resources/
        │   └── interactive-sheet-template.html      # 高清 SVG 双视图交互钢琴谱模板
        ├── scripts/
        │   └── validate_score.py                    # 零依赖 Python 音高/节拍/规范校验器
        └── examples/
            └── twinkle_star_demo.html               # 可直接打开试听的完整交互琴谱示例
```

---

## 🚀 快速开始

### 1. 立即体验内置示例
无需安装任何依赖，直接用浏览器双击打开：
```text
skills/anyons-piano-learning-skill/examples/twinkle_star_demo.html
```
即可体验**五线谱/简谱一键切换、点击任意小节随点随播、左右手分手练、A–B 区间循环、节拍器、虚拟钢琴同步亮键**等全部功能。

### 2. 上传到 GitHub
在本文件夹内执行：
```bash
git init
git add .
git commit -m "feat: initialize Anyons' Piano Learning Skill"
git branch -M main
git remote add origin https://github.com/<你的用户名>/anyons-piano-learning-skill.git
git push -u origin main
```

### 3. 在 AI Agent 中安装使用

- **Antigravity（推荐作为插件整包安装）**：
  将整个仓库克隆到全局插件目录：
  ```bash
  git clone https://github.com/<你的用户名>/anyons-piano-learning-skill.git ~/.gemini/config/plugins/anyons-piano-learning-skill
  ```
  或将 `skills/anyons-piano-learning-skill/` 复制到当前工作区的 `.agents/skills/` 目录。

- **Claude Code / Cursor / Codex / 通用 Agent Skills**：
  将 `skills/anyons-piano-learning-skill/` 复制到对应工具的 `skills/` 目录，或使用通用安装器：
  ```bash
  npx skills add <你的用户名>/anyons-piano-learning-skill
  ```

### 4. 使用示例提示词
安装后，直接把你喜欢的钢琴谱图片（简谱或五线谱均可，支持多页）发给 AI，并说：
> “用 Anyons' Piano Learning Skill 分析我上传的这几张钢琴谱，按中央音乐学院标准给我生成一份可以随点随播的高清交互钢琴谱，帮我加上适合初学者的指法和踏板标记。”

---

## 🛠️ 运行内置乐谱校验器

任何由本 Skill 生成的交互琴谱 HTML 文件，都可以用零依赖 Python 3 脚本进行音高、节拍与规范自动化体检：

```bash
python skills/anyons-piano-learning-skill/scripts/validate_score.py skills/anyons-piano-learning-skill/examples/twinkle_star_demo.html
```

---

## 📄 开源协议

本项目基于 [MIT License](./LICENSE) 开源，欢迎钢琴学习者与开发者共同完善！
