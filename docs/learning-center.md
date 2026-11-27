# 学习中心数据模型与接口

本文档说明学习中心（双语文章阅读）的数据结构、字符偏移约定和接口行为。
后续内容管理后台、真题练习都会复用这里的三张表。

---

## 一、三张核心表

### 1. `articles` — 文章

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | int | 主键 |
| `slug` | string(120) | 唯一标识，用于 URL（**不可重复，唯一索引**） |
| `title` | string(200) | 标题 |
| `subtitle` | string(200) | 副标题，可为空 |
| `summary` | string(500) | 简介，参与关键词搜索 |
| `category` | enum | 分类代码，见下 |
| `level` | enum | 难度代码，见下 |
| `estimated_minutes` | int | 预计学习时间（分钟） |
| `source_type` | enum | `original` / `past_exam` |
| `source_label` | string(200) | 来源说明文案 |
| `exam_type` | string(32) | 适用考试类型，原创素材为空 |
| `exam_year` | int | 真题年份，原创素材为空 |
| `status` | enum | `draft` / `published` |
| `created_at` / `updated_at` | datetime | 由 `TimestampMixin` 统一维护 |

分类（`category`）：`traditional_culture`、`chinese_history`、`social_development`、
`technology_innovation`、`education_culture`、`ecology_environment`。

难度（`level`）：`cet4_basic`、`cet4_advanced`、`cet6_advanced`。

> **来源红线**：只有具备可靠出处的真实历年真题才允许 `source_type = past_exam`。
> 平台自己编写或 AI 生成的内容一律为 `original`，且 `exam_type` / `exam_year` 必须为空。
> 中文展示名统一由 `app/core/taxonomy.py` 提供，前端不重复维护映射。

### 2. `article_sentences` — 中英对应句子

一行 = 一组**相互对应**的中英文句子，而不是整篇双语两大字段。

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | int | 主键 |
| `article_id` | int | 外键 → `articles.id`，`ON DELETE CASCADE` |
| `paragraph_index` | int | 段落序号，从 0 开始 |
| `sentence_index` | int | 段落内句子序号，从 0 开始 |
| `chinese_text` | text | 中文原文 |
| `english_text` | text | 对应英文译文 |
| `explanation` | text | 本句翻译思路，可为空 |
| `sort_order` | int | 全局排序序号 |

### 3. `article_annotations` — 重点标注

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | int | 主键 |
| `sentence_id` | int | 外键 → `article_sentences.id`，`ON DELETE CASCADE` |
| `annotation_type` | enum | `vocabulary` / `phrase` / `sentence_pattern` |
| `english_start` / `english_end` | int | 英文区间 |
| `chinese_start` / `chinese_end` | int | 中文区间 |
| `english_text` / `chinese_text` | string(300) | 标注内容，须与区间切片完全一致 |
| `part_of_speech` | string(32) | 词性，可为空 |
| `meaning` | string(300) | 释义 |
| `explanation` | text | 用法说明 / 翻译技巧 |
| `example_en` / `example_zh` | string(500) | 例句 |
| `sort_order` | int | 句内排序序号 |

### 索引

| 表 | 索引 | 用途 |
| --- | --- | --- |
| articles | `slug` (unique) | 详情查询 |
| articles | `(status, category)` | 分类筛选 |
| articles | `(status, level)` | 难度筛选 |
| articles | `(status, created_at)` | 列表默认排序 |
| article_sentences | `(article_id, sort_order)` | 按顺序取句子 |
| article_sentences | `(article_id, paragraph_index)` | 段落分组 |
| article_annotations | `(sentence_id, sort_order)` | 句内标注顺序 |
| article_annotations | `(sentence_id, annotation_type)` | 按类型统计 |

---

## 二、字符偏移约定（前后端必须一致）

1. **所有 start / end 都是 Unicode 码点偏移**，等价于 Python `str` 下标，
   区间 **左闭右开** `[start, end)`，即 `text[start:end]` 就是标注内容。
2. JavaScript 的 `String` 下标是 UTF-16 码元，两者在 BMP（U+0000–U+FFFF）范围内
   完全一致；只有增补平面字符（emoji、CJK 扩展 B 区生僻字）才会错位。
   因此写入时**额外要求文本不得包含 BMP 以外字符**，从源头保证两端偏移等价，
   前端可以直接 `text.slice(start, end)` 而不会切错。
   实现见 `app/services/content_validation.py` 的 `ensure_bmp()`。
3. **禁止用字符串替换渲染标注**。必须按区间切片，否则重复词会被误标，
   且标注长度变化后位置会整体漂移。

### 写入期强制校验

校验挂在 SQLAlchemy 会话的 `before_flush` 钩子（`app/db/validators.py`），
因此无论数据来自 seed 脚本还是将来的管理后台，只要经过 ORM 写入就会被检查：

| 规则 | 错误示例 |
| --- | --- |
| 起始位置 < 结束位置 | `起始位置必须小于结束位置` |
| 结束位置 ≤ 文本长度 | `结束位置 132 超出文本长度 128` |
| 偏移不能为负 | `起止位置不能为负数` |
| 区间切片必须等于保存的标注文本 | `保存的内容「Traditional」与区间 [0, 5) 实际切片「Tradi」不一致` |
| 同句同语言标注不允许重叠 | `存在重叠标注：「carry」[12,17) 与 「carry deep」[12,22) 重叠` |
| 文本不得含 BMP 以外字符 | `第 3 个字符 U+20BB7 位于 BMP 之外…` |

校验失败会抛出 `ContentValidationError`（`ValueError` 子类），不会静默写入脏数据。

---

## 三、接口

### `GET /api/v1/articles`

| 参数 | 类型 | 默认 | 约束 |
| --- | --- | --- | --- |
| `keyword` | string | - | ≤ 50 字，匹配标题或简介 |
| `category` | enum | - | 非法值返回 422 |
| `level` | enum | - | 非法值返回 422 |
| `page` | int | 1 | 1 ≤ page ≤ 1000 |
| `page_size` | int | 6 | 1 ≤ page_size ≤ 50 |

- 默认只返回 `status = published` 的文章。
- 关键词使用 `contains(autoescape=True)`，用户输入的 `%` / `_` 不会被当作通配符。
- 页码越界时 `items` 为空数组，`total` 仍是真实总数，便于前端纠正页码。

### `GET /api/v1/articles/{slug}`

- 返回文章信息 + 按 `sort_order` 排好序的句子 + 每句的标注 + `stats` 统计。
- 不存在或**未发布**统一返回 404，不区分两种情况，避免泄露草稿是否存在。

### `GET /api/v1/articles/taxonomy`

返回分类与难度的 `{code, label}` 列表，中文名只在后端维护一份。

---

## 四、初始内容

`app/content/articles.py` 提供三篇**平台原创练习素材**（非历年真题），
`scripts/seed_articles.py` 按 `slug` 幂等导入。
标注位置不手写数字，而是用 `_locate()` 在原文中反查子串得到，
子串必须唯一出现，否则脚本直接报错——从根本上避免人工数错偏移。

### 教材配套素材（第四阶段补充）

`app/content/textbook.py` 存放转录自教材《中国文化概况》（批注版·英汉对照）的内容，
`scripts/import_textbook.py` 复用同一套 `build_article()` / `_locate()` 导入。

- 来源类型新增 `textbook`（`ContentSourceType.TEXTBOOK`），中断了「只有原创和真题两种」
  的二值假设；接口 `source_type_label` 返回「教材配套素材」，详情页另有版权声明。
- **教材素材一律不得标为 `past_exam`**，这是与「原创素材不得冒充真题」同一条红线。
- 该教材为扫描件、无文字层，正文按页转录整理，因此导入以「章」为单位分批进行，
  每批导入后跑一次 `verify` 核对句子数与标注数。

#### 转录管线

两份 PDF 的页码一一对应（批注版第 N 页英文 ↔ 译文本第 N 页中文），段落顺序一致，
因此可以逐页配对：英文走 OCR（`rapidocr-onnxruntime`），中文读文字层。工具：

```bash
.venv/Scripts/python.exe -m scripts.extract_textbook 171-178 -o ../_extract/ch8a.json
```

OCR 的三个已知缺陷必须人工校订：**词间空格丢失**（`the12th`）、**页眉混入正文**
（`Culinary Culture CHAPTER 8`）、**行间红字注释被当成正文**。写入内容模块前先用脚本
自检「标注子串是否存在且唯一、同句内是否重叠」，可把导入报错次数降到最低。
全书另有 5 页真缺页（31、159—162）与 9 页「有图但渲染全白」（28、30、90、97、121、
132、158、175、283），后者需回退到内嵌图片渲染。

#### 已导入章节

| 章 | 篇目 | slug 前缀 | 组数 / 标注数 |
|---|---|---|---|
| Overview | 2 篇 | `textbook-overview-` | 15 / 48 |
| Ch7 传统节日 | 4 篇 | `textbook-ch07-` | 34 / 75 |
| Ch8 饮食文化 | 10 篇 | `textbook-ch08-` | 117 / 242 |

Ch7 的中秋、重阳与少数民族节日因原书第 159—162 页缺页，暂缺，待补图后另起一篇。

