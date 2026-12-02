# 统一交互乐谱数据结构规范（`SCORE_DATA` Schema）

`resources/interactive-sheet-template.html` 与 `scripts/validate_score.py` 共享同一套**绝对音高驱动的 JSON 数据模型（`SCORE_DATA`）**。
只要填入符合本规范的 `SCORE_DATA`，模板即可自动完成：
1. **五线谱大谱表（CCOM 标准）**渲染；
2. **标准简谱（首调 `1 = X`）**自动换算与渲染；
3. **Web Audio 真实钢琴音色**随点随播、移调、节拍器与底部虚拟钢琴同步亮键；
4. **`validate_score.py`** 零误差数学质检。

---

## 一、顶层结构

```json
{
  "meta": {
    "title": "曲名",
    "subtitle": "作曲 / 编配说明",
    "key": "C",
    "mode": "major",
    "jianpuDoOctave": 4,
    "timeSig": "4/4",
    "bpm": 88,
    "tempoTerm": "Moderato（中板）",
    "defaultView": "staff",
    "barsPerSystem": 4,
    "practiceTips": [
      "练习提示 1（如指法穿指点）",
      "练习提示 2（如踏板更换时机）"
    ]
  },
  "sections": [
    { "id": "intro", "name": "前奏 Intro", "start": 1, "end": 4, "desc": "轻柔引入" }
  ],
  "measures": [
    {
      "num": 1,
      "section": "intro",
      "chords": [{ "beat": 0, "symbol": "C" }, { "beat": 2, "symbol": "G" }],
      "dynamics": "mp",
      "tempoNote": "",
      "doubleBar": false,
      "finalBar": false,
      "pedal": [{ "beat": 0, "type": "down" }, { "beat": 2, "type": "change" }, { "beat": 3.75, "type": "up" }],
      "rh": [
        { "n": ["C4"], "d": 1, "f": [1], "art": "tenuto", "lyric": "一" }
      ],
      "lh": [
        { "n": ["C3", "G3"], "d": 2, "f": [5, 1] },
        { "n": ["B2", "G3"], "d": 2, "f": [5, 1] }
      ]
    }
  ]
}
```

---

## 二、字段约束明细

### 1. `meta` 字段
| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `title` | string | 是 | 乐曲主标题 |
| `subtitle` | string | 否 | 原唱 / 作曲 / 出处 |
| `key` | string | 是 | 大调主音（支持 `C, G, D, A, E, B, F#, F, Bb, Eb, Ab, Db, Gb`）。小调请填写其**关系大调**（如 B小调填 `"D"`、`mode: "minor"`；A小调填 `"C"`、`mode: "minor"`），以便调号与简谱 `1=X` 自动精准匹配 |
| `mode` | `"major" \| "minor"` | 否 | 调式说明（默认 `"major"`） |
| `jianpuDoOctave` | integer | 否 | 简谱中音 `1` 对应的八度号（默认 `4`，即 `C4`/`D4` 附近；如 `1=G` 或 `1=Ab` 旋律偏中低音区时可设为 `3`，使主旋律多落在无点中音区） |
| `timeSig` | string | 是 | 拍号：`"4/4"`, `"3/4"`, `"2/4"`, `"6/8"` |
| `bpm` | number | 是 | 基准四分音符速度（`40`–`200`） |
| `tempoTerm` | string | 否 | 中央音乐学院标准意大利语速度/表情术语 |
| `defaultView` | `"staff" \| "jianpu"` | 否 | 默认展示视图（五线谱原图建议 `"staff"`，简谱原图建议 `"jianpu"`） |
| `barsPerSystem` | integer | 否 | 每行小节数（默认 `4`，高密度十六分音符曲目可用 `2` 或 `3`） |
| `practiceTips` | string[] | 否 | 针对初学者的练琴指导建议 |

### 2. 音符事件（`rh` / `lh` 数组元素）
| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `n` | string[] | 是 | 绝对音高数组，**严格从低到高排序**；休止符写 `["R"]`。合法格式：`^[A-G][#b]?[0-8]$`（如 `"C4"`, `"F#4"`, `"Bb3"`, `"Eb2"`） |
| `d` | number | 是 | 以**四分音符 = 1.0 拍**计的时值。支持：`0.25`（十六分）, `0.5`（八分）, `0.75`（附点八分）, `1`（四分）, `1.5`（附点四分）, `2`（二分）, `3`（附点二分）, `4`（全音符） |
| `f` | integer[] | 否 | 中央音乐学院指法标注数组（取值 `1`–`5`，顺序与 `n` 一一对应，可只标关键音或首音） |
| `art` | string | 否 | 演奏法：`"staccato"`（跳音 `.`）, `"tenuto"`（保持音 `-`）, `"accent"`（重音 `>`） |
| `tieStart` | boolean | 否 | 延音线起点（连接至下一同音高事件） |
| `tieEnd` | boolean | 否 | 延音线终点（播放时不重复击键，保持前音延续） |
| `slurStart` | boolean | 否 | 连奏圆滑线（Legato Slur）乐句起点 |
| `slurEnd` | boolean | 否 | 连奏圆滑线乐句终点 |
| `lyric` | string | 否 | 歌词（仅标于 `rh` 对应音符下方） |

### 3. 踏板事件（`measure.pedal` 数组元素，可选）
- `{ "beat": <number 0..beatsPerMeasure>, "type": "down" | "change" | "up" }`
  - `"down"`：渲染 `Ped.` 并开启延音踏板；
  - `"change"`：渲染切分换踏板尖角 `∧`（释放再瞬间踩下）；
  - `"up"`：渲染 `*` 释放踏板。
  - **规则**：全曲任意 `"down"` / `"change"` 最终必须由 `"up"` 闭合（或由后续 `"change"` 承接至曲末 `"up"`）。

---

## 三、校验红线（`validate_score.py` 强制门禁）

1. **拍数守恒**：每个小节的 `rh` 与 `lh` 时值总和必须等于 `beatsPerMeasure`（`4/4→4.0`, `3/4→3.0`, `2/4→2.0`, `6/8→3.0`），误差 `< 1e-6`。
2. **音域合法**：所有非休止音符 MIDI 必须在 88 键标准钢琴范围 `[21 (A0), 108 (C8)]` 内。
3. **和弦升序**：`n.length > 1` 时，MIDI 音高必须严格递增（严禁乱序或重复音）。
4. **延音闭环**：每个 `tieStart` 必须紧邻一个相同 MIDI 集合的 `tieEnd`，全曲结尾不得有悬空未闭合延音线。
5. **指法合法**：`f` 中所有数字必须为 `1`–`5` 的整数，且长度不超过 `n.length`。
6. **初学者跨度预警**：若单手单个和弦跨度 `> 12` 半音（超过八度），校验器发出 Warning 提醒评估是否改为滚奏/简化。
