# 词汇核心 · 技术设计报告

> 状态：**待验收（v2，2026-11-27 按决策修订）**。
> 本次仍只做规划与设计：没有新增或修改任何业务代码、模型、迁移，数据库未被写入。
> 新增/修改的只有文档（本文与 `docs/roadmap.md`）、README 说明和 `.gitignore`。

产品方向（2026-11-27 定稿）：词汇的学、背、复习是平台核心；AI 批改、AI 评分、AI 生成译文**已确认删除**。

---

## 〇、结论先行

1. **不改旧表就能做完。** 新增 18 张表，迁移只有 `CREATE`。现有 6 张表的一列都不动，已验收的学习中心和题库不受影响。
2. **词和词组共用一张「学习条目」主表。** 例句、主题、来源、适用级别挂在条目上，词和词组各有一张自己的表放专属属性。复习系统只认条目，一套代码同时管词和词组。
3. **单词内容是最大缺口。** 现有 409 条标注里，单个单词只有 79 个，多词表达 303 个，句型 27 个。教材能直接转出约 79 词 + 303 词组，词组够用，词远远不够。
4. **「已核实的历年真题」现在是 0。** 库里没有任何手填的「出现次数」字段，次数只能从链接到已核验真题的记录数出来。今天任何词都挂不上「真题」标签。
5. **首页现在是 100% 演示数据。** 7 个区块全部读自 `src/mocks/dashboard.ts`，4 个快捷入口都点不了。「展示真实数据」是把首页重做一遍，不是加几个数字。
6. **项目没有版本控制。** 目录不是 Git 仓库。「不得破坏已有功能」目前只靠测试兜底，改坏了无法回滚。阶段七开工前必须先解决。
7. **复习进度押在一个匿名 ID 上。** 没有账号，`X-Client-Id` 存在浏览器本地。清缓存就丢几十天的复习链。导出/导入进度必须做，账号体系列为后续里程碑。

三项决策已于 2026-11-27 由你确认：Git 初始化（同意，先排敏再首次提交）；AI 批改模块（选 C 删除）；首批词汇（同意 200 个原创教学词汇，分批审核，第一批先做 50 个）。落实与调整见文末第十三、十五节。

---

## 一、现状检查（只读）

### 1.1 工程结构

| 层 | 现状 |
| --- | --- |
| 前端 | Vue 3.5 + TS 6.0 + Vite 8.3 + Element Plus + Tailwind v4；12 个页面视图、23 个组件；路由 13 条 |
| 后端 | FastAPI 0.163 + SQLAlchemy 2.1.9（同步）+ Pydantic 2.14 + Alembic 1.20.1；Python 3.13.14 |
| 数据库 | SQLite 3.53.1（`backend/yilian_cet.db`），`PRAGMA foreign_keys=ON` 已开启 |
| 身份 | 无登录。匿名标识 `X-Client-Id` → `user_key`，**不是鉴权** |
| 内容导入 | 全部靠脚本 + 幂等键（`seed_articles` / `import_textbook` / `seed_practice` / `import_questions` / `import_private_questions`），服务启动不写数据 |

### 1.2 数据库现状

迁移 head：`d977f376095a`（4 个迁移）。

| 表 | 行数 | 归属阶段 |
| --- | --- | --- |
| `articles` | 19（教材 16 + 原创 3） | 第四阶段 |
| `article_sentences` | 189 | 第四阶段 |
| `article_annotations` | 409 | 第四阶段 |
| `translation_questions` | 45（公开模拟题 12 + 私人材料 33） | 第五阶段 |
| `translation_attempts` | 0 | 第五阶段 |
| `translation_gradings` | 0 | 第六阶段 |

公开可见的真题：**0**。

### 1.3 质量基线（本次实测，改动前）

| 检查 | 结果 |
| --- | --- |
| `pytest` | 106 passed（articles 20 / content_validation 11 / grading 25 / health 4 / practice 33 / private_materials 13） |
| `alembic check` | No new upgrade operations detected |
| `vue-tsc -b --noEmit` | 0 错误 |
| `eslint . --max-warnings 0` | 0 错误 |

后续任何阶段把这四项中的任何一项弄红，都是回归。

### 1.4 检查中发现的 12 个事实

每一条都直接影响设计，不是背景介绍。

| # | 事实 | 依据 | 对设计的影响 |
| --- | --- | --- | --- |
| 1 | 项目不是 Git 仓库 | `git status` → `fatal: not a git repository` | 没有回滚手段。阶段七开工前先建版本控制或整目录备份 |
| 2 | 首页数据全部是演示数据 | `DashboardView.vue` 的 7 个区块全部 import 自 `src/mocks/dashboard.ts`，文件头自己写着「全部为演示用途」 | 首页每个区块都要换成真实来源，没有数据源的删掉 |
| 3 | 首页 4 个快捷入口都不可点 | `QuickActionsPanel.vue`：`cursor-not-allowed` + 「即将开放」 | 「保留真题练习和学习中心入口」实际是要把它们做成真链接 |
| 4 | 快捷入口写着「AI 智能批改 — 对照官方评分标准打分」 | `mocks/dashboard.ts` 第 136–140 行 | 与新方向冲突；「对照官方评分标准」本身也是夸大，第六阶段文档写明分项不是官方细则 |
| 5 | 单个单词只有 79 个 | 409 条标注：单词 79、多词表达 303、句型 27 | 教材能转出的词很少。单词库必须靠新内容，这是最大工作量 |
| 6 | 标注的词性是自由文本 | 取值有 `n.`、`名词`、`名词短语`、`v.-ing`、`v.（过去分词）` 等 24 种写法，另有 116 条为空 | 导入要带归一化映射表；映射不了的保持空、停在草稿 |
| 7 | 没有已核验真题 | 33 条 `past_exam` 全部是 `pending` + `internal_only` + 未发布 | 现在没有任何词能标「真题出现」 |
| 8 | 没有任何鉴权 | 只有 `api/deps.py` 的匿名标识解析 | 内容管理后台必须自带登录，不能裸奔 |
| 9 | SQLite 读回的时间不带时区 | 实测：写入 `+00:00`，读回 `tzinfo=None`；与带时区时间比较抛 `TypeError` | 「今日」计算必须统一时区处理，并测试跨日边界 |
| 10 | 自动迁移检测不到「给已有表追加 CHECK」 | 实测 Alembic 1.20.1：新建表会带上 CHECK；已有表加 CHECK 比较结果为空；加 UNIQUE 能检测到 | CHECK 约束必须建表时一次写对，之后改了也没人提醒 |
| 11 | 侧栏 7 项里 4 项是占位 | `AppSidebar.vue`：专项训练 / AI 智能批改 / 复习中心 / 学习报告 没有 `to` | 12 个模块需要重组导航；没做的继续用禁用占位，不假装可用 |
| 12 | 文档与实现有漂移 | README 仍写「第五阶段完成、AI 批改尚未开发」；`api-conventions.md` 写查询参数用驼峰，实现全是下划线 | 阶段七对齐；新接口沿用实现里的下划线 |

另外两个有利条件：Windows 上 `ZoneInfo("Asia/Shanghai")` 可用（`tzdata 2026f` 已安装），不需要新增依赖；`article_annotations` 的偏移在写入时已经被校验过，转成例句时可以直接复用。

### 1.5 保护清单（本设计不触碰）

`Vue 3 + TypeScript + Vite`、`FastAPI`、`SQLAlchemy`、`Alembic`、学习中心两个页面与 7 个组件、文章逐句对照、`TranslationQuestion`、`TranslationAttempt`、`TranslationGrading`、12 道模拟题与 33 道私人材料、私人材料通道、写入期校验钩子、统一响应结构、设计令牌。

唯一会改到的现有文件及其改动量：

| 文件 | 改动 | 性质 |
| --- | --- | --- |
| `models/__init__.py` | 导出新模型 | Alembic 要求，纯新增 |
| `db/validators.py` | 在 `_on_before_flush` 末尾加一行调用 | 纯新增分支 |
| `api/v1/router.py` | 挂 2 个新路由 | 纯新增 |
| `core/taxonomy.py` | 加新枚举的中文标签 | 纯新增 |
| `core/config.py` | 加 3 个配置项 | 纯新增 |
| `router/index.ts`、`AppSidebar.vue` | 加路由、重组导航 | 旧路由全部保留 |

---

## 二、12 个模块与现有页面的对应

| # | 模块 | 现状 | 路由 | 阶段 |
| --- | --- | --- | --- | --- |
| 1 | 首页 | 有页面，全是演示数据 | `/` | 十二 |
| 2 | 学习中心 | **已完成**，不动 | `/learning`、`/learning/:slug` | 已交付 |
| 3 | 重点词汇 | 无 | `/vocabulary`、`/vocabulary/:id` | 八 |
| 4 | 单词背诵 | 无 | `/recite` | 九 |
| 5 | 单词专项练习 | 侧栏占位「专项训练」 | `/drill` | 十一 |
| 6 | 词组与固定搭配 | 无 | `/phrases`、`/phrases/:id` | 八 |
| 7 | 错词本 | 无 | `/wrongbook` | 十 |
| 8 | 复习中心 | 侧栏占位 | `/review` | 十 |
| 9 | 四六级真题练习 | 并在「题库练习」里，按来源筛选 | `/practice/exams` | 十三 |
| 10 | 原创模拟练习 | 同上 | `/practice/mock` | 十三 |
| 11 | 学习报告 | 侧栏占位 | `/reports` | 十二 |
| 12 | 内容管理后台 | 无 | `/admin/*`（独立布局） | 十四 |

两点说明：

- 「四六级真题练习」页面现在会是**真实的空状态**：公开已核验真题为 0。页面如实说明，同时把你提供的 33 道整理题放在「我的材料」区块并标注「年份未核验」，不会把它们标成已核验真题。
- 核心路径里的「翻译句子练习」不在这 12 个模块清单里。现有 189 组双语句子是现成材料，但没有作答与记录功能。本方案把它列为暂缓（见第十三节第 6 条）。

---

## 三、数据库模型设计

### 3.1 五条设计原则

1. **一对多、多对多一律拆表。** 释义、例句、搭配、同反义、派生、主题、来源都不进文本字段。
2. **词和词组共用「学习条目」做主表，但前端严格区分。** 两者都要进复习系统，复习记录不能一会儿指向词、一会儿指向词组，否则外键建不起来。共表只是为了复习与关联的统一，词和词组各有专属子表，展示字段和页面完全分开。
3. **沿用现有写法。** 枚举存 `VARCHAR(32)` + Python 枚举、每列带 `comment`、`TimestampMixin`、外键显式声明删除行为、中文标签只在 `core/taxonomy.py` 维护一份。
4. **真实性靠约束，不靠自觉。** 「真题次数不可手填」「上架必须有来源」「授权与核验分开」这类规则落在表结构和写入期校验上。
5. **约束一次建全。** 现有库是 SQLite，后续改约束要重建表，且 CHECK 的变化自动迁移发现不了。

### 3.2 总览：18 张新表

```
内容侧（13 张）
vocabulary_items                 学习条目：词 / 词组共用（难度 · 审核 · 上架 · 产生方式）
├─ 1:1   translation_vocabularies          词条（单词、音标、发音）
│         └─ 1:N  translation_vocabulary_senses     释义 + 词性
├─ 1:1   translation_phrases               词组（类型）
│         ├─ 1:N  translation_phrase_senses          释义
│         └─ M:N  translation_phrase_heads           词组 ↔ 词
├─ 1:N   vocabulary_item_examples          例句（目标词带精确偏移）
├─ M:N   vocabulary_item_relations         同义 / 反义 / 派生（词或词组之间）
├─ M:N   vocabulary_item_topics            相关主题（复用题库 QuestionTopic）
├─ M:N   vocabulary_item_exam_types        适用级别（复用题库 ExamType）
├─ N:M   vocabulary_item_sources    ──────▶ vocabulary_sources   来源登记（授权与核验分开）
│                                             └─ 可选指向 article_annotations（现有）作为证据
└─ 1:N   vocabulary_item_exam_links ──────▶ translation_questions  （现有）真题锚点

学习侧（5 张）
user_study_settings               每人一行：每日新词量、目标级别
user_vocabulary_states            一人一条目一行：掌握状态、档位、下次复习时间、答错次数
vocabulary_study_sessions         一次练习一行
└─ 1:N  vocabulary_study_session_items      题面快照、顺序、是否已答
vocabulary_review_logs            每次作答一行，只追加；状态可以由它重放
```

### 3.3 你要求的 18 个属性落在哪

| 属性 | 落在哪 | 为什么不直接放词条表 |
| --- | --- | --- |
| 英文单词 | `translation_vocabularies.headword` | 一对一。另有 `normalized`（小写、单空格）做唯一键 |
| 中文释义 | `translation_vocabulary_senses.meaning_cn` | 一词多义 |
| 词性 | `translation_vocabulary_senses.part_of_speech` | 词性跟着释义走（record：n. 记录 / v. 记录） |
| 英式音标 | `translation_vocabularies.phonetic_br` | 一对一，允许为空 |
| 美式音标 | `translation_vocabularies.phonetic_us` | 一对一，允许为空 |
| 发音资源 | `translation_vocabularies.audio_key` | 只存资源键，允许为空 |
| 例句 | `vocabulary_item_examples` | 一对多；词和词组共用 |
| 例句翻译 | `vocabulary_item_examples.chinese_text` | 跟例句走 |
| 常见搭配 | `translation_phrases` + `translation_phrase_heads` | 词组是独立实体，有自己的释义、例句、主题、来源 |
| 派生词 | `vocabulary_item_relations`（`derivative`） | 多对多 |
| 同义表达 | `vocabulary_item_relations`（`synonym`） | 多对多 |
| 反义表达 | `vocabulary_item_relations`（`antonym`） | 多对多 |
| 相关主题 | `vocabulary_item_topics` | 多对多 |
| 难度等级 | `vocabulary_items.difficulty` | 词与词组共有 |
| CET-4 / CET-6 适用级别 | `vocabulary_item_exam_types` | 多对多：同时适用就存两行 |
| 词汇来源 | `vocabulary_item_sources`、`vocabulary_item_exam_links` | 多对多；来源是可核对的实体 |
| 内容审核状态 | `vocabulary_items.review_status` + `is_published` | 词与词组共有 |
| 适用范围声明 | `vocabulary_sources` 上的核验 / 授权状态 | 来源登记一次，所有引用它的条目自动继承 |

你列的五条「需要支持」：一个单词多个词组（`phrase_heads`）、一个单词多个例句（`item_examples`）、一个词组多个主题（`item_topics`）、一个词汇多个来源（`item_sources`）、同时适用四级和六级（`item_exam_types`）——全部是多对多或一对多的独立表。

### 3.4 表结构

类型简写：`str(n)` = `VARCHAR(n)`；`enum` = 项目现有的 `VARCHAR(32)` 枚举列；`ts` = `TimestampMixin` 的 `created_at` / `updated_at`。

#### A. `vocabulary_sources` 来源登记

| 字段 | 类型 | 约束 | 说明 |
| --- | --- | --- | --- |
| `id` | INTEGER | PK | |
| `kind` | enum `VocabularySourceKind` | NOT NULL | `original` 原创教学词汇 / `textbook` 用户提供的授权教材资料 / `exam_material` 用户提供的已授权真题资料 / `other_material` 其他经过核实的教学资料 |
| `name` | str(200) | NOT NULL | 如「译练 CET 原创教学词汇」 |
| `author_publisher` | str(200) | NULL | 作者 / 出版方 |
| `edition_year` | str(50) | NULL | 版次、年份 |
| `url` | str(500) | NULL | 可核对的公开地址 |
| `description` | TEXT | NOT NULL | 这份材料是什么、怎么拿到的 |
| `verification_status` | enum，复用 `VerificationStatus` | NOT NULL，默认 `pending` | 是否经过核实 |
| `verification_note` | TEXT | NULL | 核实依据。`verified` 时必填 |
| `authorization_status` | enum，复用 `AuthorizationStatus` | NOT NULL，默认 `pending` | 授权状态 |
| `authorization_scope` | str(500) | NULL | 授权范围说明：授权方、允许用途、是否可公开、是否可分发下载 |
| `authorization_note` | TEXT | NULL | 授权依据 |
| `exam_year_verified` | BOOLEAN | NULL | 考试年份是否已核实（仅 `exam_material` 有意义） |
| `exam_month_verified` | BOOLEAN | NULL | 考试月份是否已核实 |
| `exam_session_verified` | BOOLEAN | NULL | 考试批次是否已核实 |
| `is_active` | BOOLEAN | NOT NULL，默认 true | 停用后不能被新内容引用 |
| `created_at` / `updated_at` | | | ts |

索引：`(kind)`、`(verification_status)`、`(authorization_status)`。

真题资料（`exam_material`）的授权与考试信息核验是**两件独立的事**：授权说的是「我有没有权利使用这份题」，年份/月份/批次核验说的是「考试信息是否已经对得上」。年份待核验≠没有授权，待核验题目保留为「用户提供的授权资料」，考试信息标待核验，不冒充已核实真题。

#### B. `vocabulary_items` 学习条目

| 字段 | 类型 | 约束 | 说明 |
| --- | --- | --- | --- |
| `id` | INTEGER | PK | 对外就是词 / 词组的 id |
| `item_type` | enum `VocabularyItemType` | NOT NULL | `word` / `phrase` |
| `difficulty` | enum `VocabularyDifficulty` | NOT NULL | `basic` / `intermediate` / `advanced`。判定标准是编辑判断，不来自考试统计 |
| `review_status` | enum `ContentReviewStatus` | NOT NULL，默认 `draft` | `draft` / `pending` / `approved` / `rejected` |
| `is_published` | BOOLEAN | NOT NULL，默认 false | 对学员可见 |
| `created_via` | enum `CreationMethod` | NOT NULL，默认 `manual` | `manual` 人工编写 / `imported` 脚本导入 / `ai_assisted` 模型辅助生成 |
| `reviewed_at` | DATETIME | NULL | 审核通过时间 |
| `sort_order` | INTEGER | NOT NULL，默认 0 | 词表内的稳定顺序，决定新词出现顺序 |
| `created_at` / `updated_at` | | | ts |

索引：`(item_type, is_published, difficulty, sort_order)`、`(is_published, review_status)`、`(review_status)`。

#### C. `translation_vocabularies` 词条

| 字段 | 类型 | 约束 | 说明 |
| --- | --- | --- | --- |
| `id` | INTEGER | PK，同时是 FK → `vocabulary_items.id`，`ON DELETE CASCADE` | **共享主键**：词条的 id 就是条目的 id |
| `headword` | str(100) | NOT NULL | 英文单词，展示形式 |
| `normalized` | str(100) | NOT NULL，UNIQUE | 小写、单空格，用于查重和匹配答案 |
| `phonetic_br` | str(100) | NULL | 英式音标 |
| `phonetic_us` | str(100) | NULL | 美式音标 |
| `audio_key` | str(200) | NULL | 发音资源键。空 = 暂无音频 |

#### D. `translation_vocabulary_senses` 释义

| 字段 | 类型 | 约束 | 说明 |
| --- | --- | --- | --- |
| `id` | INTEGER | PK | |
| `vocabulary_id` | INTEGER | FK → 词条，CASCADE，索引 | |
| `part_of_speech` | enum `PartOfSpeech` | NOT NULL | `n` / `v` / `adj` / `adv` / `prep` / `conj` / `pron` / `num` / `art` / `interj` / `aux` |
| `meaning_cn` | str(300) | NOT NULL | 中文释义 |
| `usage_note` | str(200) | NULL | 用法限制，如「常与 for 搭配」「常用复数」 |
| `sort_order` | INTEGER | NOT NULL，默认 0 | |

索引：`(vocabulary_id, sort_order)`。一个词条至少一条释义（写入期校验）。

#### E. `translation_phrases` 词组

| 字段 | 类型 | 约束 | 说明 |
| --- | --- | --- | --- |
| `id` | INTEGER | PK + FK → 条目，CASCADE | 共享主键 |
| `text` | str(200) | NOT NULL | 词组原文，保留大小写 |
| `normalized` | str(200) | NOT NULL，UNIQUE | |
| `phrase_type` | enum `PhraseType` | NOT NULL | `verb_phrase` / `noun_phrase` / `prep_phrase` / `adj_phrase` / `adv_phrase` / `fixed_expression` |

#### F. `translation_phrase_senses` 词组释义

`id` PK、`phrase_id` FK CASCADE、`meaning_cn` str(300) NOT NULL、`usage_note` NULL、`sort_order`。

#### G. `translation_phrase_heads` 词组与词

| 字段 | 类型 | 约束 |
| --- | --- | --- |
| `phrase_id` | INTEGER | PK 的一部分，FK → 词组，CASCADE |
| `vocabulary_id` | INTEGER | PK 的一部分，FK → 词条，CASCADE |
| `is_head` | BOOLEAN | NOT NULL，默认 false。是否为中心词 |
| `sort_order` | INTEGER | NOT NULL |

复合主键 `(phrase_id, vocabulary_id)`；另建索引 `(vocabulary_id)`。查「某个词的常见搭配」走 `vocabulary_id` 这一侧。

#### H. `vocabulary_item_examples` 例句

| 字段 | 类型 | 约束 | 说明 |
| --- | --- | --- | --- |
| `id` | INTEGER | PK | |
| `item_id` | INTEGER | FK → 条目，CASCADE，索引 | |
| `english_text` | TEXT | NOT NULL | 英文例句。现有标注的父句最长 696 字符，所以用 TEXT |
| `chinese_text` | TEXT | NOT NULL | 中文翻译 |
| `target_text` | str(200) | NOT NULL | 目标词在句中的实际形态，如 `customs` |
| `target_start` / `target_end` | INTEGER | NOT NULL | 目标词在 `english_text` 中的码点偏移，左闭右开。**沿用学习中心的偏移约定** |
| `source_id` | INTEGER | NULL，FK → 来源登记，RESTRICT | 空 = 平台原创例句 |
| `sort_order` | INTEGER | NOT NULL，默认 0 | |

有了偏移，「例句填空」挖空时不需要在运行时搜字符串，例句里是屈折形态也不会挖错。

#### I. `vocabulary_item_relations` 同义 / 反义 / 派生

| 字段 | 类型 | 约束 | 说明 |
| --- | --- | --- | --- |
| `id` | INTEGER | PK | |
| `item_id_a` / `item_id_b` | INTEGER | FK → 条目，CASCADE | 约定 `a < b` |
| `relation_type` | enum `RelationType` | NOT NULL | `synonym` / `antonym` / `derivative` |
| `note` | TEXT | NULL | 辨析说明。同义关系做辨析练习时必填 |

约束：`CHECK (item_id_a < item_id_b)`，命名 `ck_vocab_relations_order`；`UNIQUE (item_id_a, item_id_b, relation_type)`。
三种关系都按无向处理：只存一行，查询时两侧都查，所以不会出现「A 说 B 是同义词，B 的页面却不提 A」。

#### J. `vocabulary_item_topics` 主题

`item_id`（PK，FK CASCADE）+ `topic`（PK，enum 复用 `QuestionTopic`）。索引 `(topic)`。
主题字典直接复用题库的 13 个主题，词汇和题目才能按同一个主题互相找到。

#### K. `vocabulary_item_exam_types` 适用级别

`item_id`（PK，FK CASCADE）+ `exam_type`（PK，复用 `ExamType`）。索引 `(exam_type)`。

#### L. `vocabulary_item_sources` 来源关联

| 字段 | 类型 | 约束 | 说明 |
| --- | --- | --- | --- |
| `id` | INTEGER | PK | |
| `item_id` | INTEGER | FK → 条目，CASCADE，索引 | |
| `source_id` | INTEGER | FK → 来源登记，**RESTRICT** | 被引用的来源不允许删除，否则来源就断了 |
| `locator` | str(200) | NULL | 页码、章节、词条号 |
| `note` | TEXT | NULL | |
| `evidence_annotation_id` | INTEGER | NULL，UNIQUE，FK → `article_annotations.id`，SET NULL | 这条词是从哪条标注转出来的。唯一键保证同一条标注不会被转成两个词 |
| `is_primary` | BOOLEAN | NOT NULL，默认 false | |

`UNIQUE (item_id, source_id)`；索引 `(source_id)`。

#### M. `vocabulary_item_exam_links` 真题锚点

| 字段 | 类型 | 约束 | 说明 |
| --- | --- | --- | --- |
| `id` | INTEGER | PK | |
| `item_id` | INTEGER | FK → 条目，CASCADE，索引 | |
| `question_id` | INTEGER | FK → `translation_questions.id`，CASCADE，索引 | 只允许链接 `source_type = past_exam` 的题目 |
| `chinese_text` | str(100) | NOT NULL | 中文原文里对应的说法，如「农历」「起着重要作用」 |
| `chinese_start` / `chinese_end` | INTEGER | NOT NULL | 该说法在题目 `chinese_text` 中的码点偏移 |
| `note` | TEXT | NULL | 考点说明 |

`UNIQUE (item_id, question_id, chinese_start)`。

为什么证据是中文锚点：四六级翻译是中译英，试卷上客观存在的是中文段落。说「lunar calendar 是某年真题考点」，依据是那段中文里有「农历」，而不是某份参考译文里出现了这个词。参考译文不是官方的，不能当证据。

#### N. `user_study_settings` 学习设置

`user_key` str(64) PK、`target_exam_type` NOT NULL 默认 `cet4`、`daily_new_limit` INTEGER NOT NULL 默认 20（`CHECK` 1–100）、`daily_review_limit` INTEGER NOT NULL 默认 0（0 = 不限，`CHECK` 0–500）、ts。首次访问时自动建行。

#### O. `user_vocabulary_states` 掌握状态

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | INTEGER PK | |
| `user_key` | str(64) NOT NULL | |
| `item_id` | INTEGER，FK CASCADE | |
| `status` | enum `MasteryStatus` | `new` 未学习 / `learning` 学习中 / `unfamiliar` 不熟悉 / `familiar` 基本掌握 / `mastered` 已掌握 |
| `step` | INTEGER | 当前间隔档位，0–5 |
| `interval_days` | INTEGER | 当前档位对应的天数 |
| `due_at` | DATETIME NOT NULL | **下次复习时间** |
| `repetitions` | INTEGER | 累计作答次数 |
| `correct_count` | INTEGER | 累计答对 |
| `lapse_count` | INTEGER | **累计答错次数** |
| `consecutive_correct` | INTEGER | 连续答对 |
| `wrong_count` | INTEGER | 进入错词本的错误次数。掌握时清零 |
| `last_rating` | enum NULL | 最近一次评分：`forgot` / `fuzzy` / `known` |
| `last_advanced_on` | str(10) NULL | 最近一次推进档位的当地日期，用于「同一天只推进一次」 |
| `first_seen_at` | DATETIME NOT NULL | 第一次接触时间 |
| `last_reviewed_at` / `last_wrong_at` | DATETIME NULL | |
| `mastered_at` | DATETIME NULL | |
| `mastery_source` | enum NULL | `algorithm` / `manual` |
| `interval_override` | INTEGER NULL | 可选：人为固定下一次间隔天数（缺省用档位表）。用于灵活调整，不与档位耦合 |
| `relearned` | BOOLEAN NOT NULL 默认 false | 是否已重新学习。掌握后允许重新学习：清空档位和 `mastered_at`，从头开始 |
| `wrong_book_override` | enum NULL | `pinned` 手动加入 / `excluded` 手动移出 |
| `algorithm_version` | str(32) NOT NULL | |

`UNIQUE (user_key, item_id)`；索引 `(user_key, status, due_at)`。

#### P. `vocabulary_study_sessions` 学习会话

`id` PK、`user_key`、`kind`（`recite` 背诵 / `drill` 专项练习 / `review` 复习）、`exercise_type` NULL（专项练习固定一种）、`scope` JSON NULL（筛选条件快照）、`study_date` str(10) NOT NULL（当地日期，用于「恢复今天的会话」）、`status`（`in_progress` / `completed` / `abandoned`）、`algorithm_version`、`finished_at` NULL、ts。
进度（已答、答对、总数）不存计数列，从会话条目实时汇总，避免两处数字对不上。
索引：`(user_key, kind, status, study_date)`、`(user_key, created_at)`。

#### Q. `vocabulary_study_session_items` 会话条目

`id` PK、`session_id` FK CASCADE、`position` INTEGER、`item_id` FK CASCADE、`exercise_type`、`attempt_no` INTEGER 默认 1、`payload` JSON NULL（选项和题面快照）、`status`（`pending` / `answered` / `skipped`）、`answered_at` NULL。
`UNIQUE (session_id, position)`；索引 `(item_id)`。
存 `payload` 的原因：选择题的干扰项在生成会话时就定下来，刷新页面后选项不会变。

#### R. `vocabulary_review_logs` 复习日志（只追加）

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | INTEGER PK | |
| `user_key` | str(64) NOT NULL | |
| `item_id` | INTEGER，FK CASCADE | |
| `session_item_id` | INTEGER NULL，FK → 会话条目，SET NULL | |
| `event_type` | enum `StudyEventType` | `answer` / `mark_mastered` / `unmark_mastered` |
| `exercise_type` | enum NULL | **练习类型** |
| `grading_mode` | enum NULL | `auto` 自动判分 / `self` 自评 |
| `rating` | enum NULL | `forgot` / `fuzzy` / `known` |
| `is_correct` | BOOLEAN NULL | **答题结果** |
| `user_answer` | str(500) NULL | 用户输入 |
| `response_ms` | INTEGER NULL | |
| `step_before` / `step_after` | INTEGER NULL | 这次作答前后的档位 |
| `algorithm_version` | str(32) NOT NULL | |
| `client_event_id` | str(64) NOT NULL | 前端生成的幂等键 |
| `created_at` | DATETIME | **练习时间** |

`UNIQUE (user_key, client_event_id)`；索引 `(user_key, created_at)`、`(user_key, item_id, created_at)`。

你要求的六项记录对应关系：

| 要求 | 落在哪 |
| --- | --- |
| 练习时间 | `vocabulary_review_logs.created_at` |
| 练习类型 | `vocabulary_review_logs.exercise_type`，会话的 `kind` 说明是背诵、专项还是复习 |
| 答题结果 | `vocabulary_review_logs.is_correct` + `user_answer` |
| 答错次数 | 每次作答一行日志；累计值在 `user_vocabulary_states.lapse_count` |
| 当前掌握状态 | `user_vocabulary_states.status` + `step` |
| 下次复习时间 | `user_vocabulary_states.due_at` |

### 3.5 表之间的关系

| 关系 | 基数 | 外键所在 | 删除行为 |
| --- | --- | --- | --- |
| 条目 — 词条 | 1 : 0..1 | `translation_vocabularies.id` | 级联 |
| 条目 — 词组 | 1 : 0..1 | `translation_phrases.id` | 级联 |
| 词条 — 释义 | 1 : N | `translation_vocabulary_senses` | 级联 |
| 词组 — 释义 | 1 : N | `translation_phrase_senses` | 级联 |
| 词组 — 词条 | M : N | `translation_phrase_heads` | 级联 |
| 条目 — 例句 | 1 : N | `vocabulary_item_examples` | 级联 |
| 条目 — 条目 | M : N | `vocabulary_item_relations` | 级联 |
| 条目 — 主题 | M : N | `vocabulary_item_topics` | 级联 |
| 条目 — 适用级别 | M : N | `vocabulary_item_exam_types` | 级联 |
| 条目 — 来源登记 | N : M | `vocabulary_item_sources` | 条目级联；来源被引用时**禁止删除** |
| 来源关联 — 文章标注 | N : 0..1 | `vocabulary_item_sources.evidence_annotation_id` | 标注删了只清空指针 |
| 条目 — 翻译题 | M : N | `vocabulary_item_exam_links` | 级联 |
| 用户 — 条目 | M : N | `user_vocabulary_states` | 级联 |
| 会话 — 会话条目 | 1 : N | `vocabulary_study_session_items` | 级联 |
| 日志 — 条目 | N : 1 | `vocabulary_review_logs.item_id` | 级联 |
| 日志 — 会话条目 | N : 0..1 | `vocabulary_review_logs.session_item_id` | 置空 |

写入期强制：每个条目必须恰好有一个词条行**或**一个词组行，且与 `item_type` 一致。

### 3.6 为什么不这样做

| 方案 | 不采用的原因 |
| --- | --- |
| 词组存成词条的一个文本字段 | 你已经排除。词组有自己的释义、例句、主题、来源，塞不进去 |
| 词和词组做成一张表加 `item_type` | 音标只对词有意义、类型和构成词只对词组有意义，会出现一堆可空列和复杂的条件约束 |
| 复习记录用 `item_type` + `item_id` 两个列做「多态外键」 | 数据库无法建外键，删词后复习记录变孤儿。本项目的做法是外键必须真实生效 |
| 例句、释义存 JSON | 不能单独建外键，写入期也没法逐条校验。JSON 只用在会话的题面快照上，那里本来就不需要外键 |
| 词表用 URL 别名（如 `/vocabulary/carry`） | 词组含空格和大小写。统一用整数 id，词和词组一个规则 |

### 3.7 写入期校验（挂 `before_flush`，与现有机制一致）

| 对象 | 规则 |
| --- | --- |
| 词条 | `headword` 非空；`normalized` 必须等于对 `headword` 做规范化后的结果；至少一条释义 |
| 条目 | 上架（`is_published=true`）必须同时满足：审核通过、至少一条来源关联、至少一个适用级别 |
| 条目 | `item_type=word` 且有词组行，或反之 → 拒绝 |
| 来源登记 | 标记 `verified` 必须写核实依据；`original` 类型的授权状态必须是 `authorized` |
| 来源登记 | `exam_material` 类型必须写授权范围；考试信息核验与授权是独立的，未核验≠未授权 |
| 例句 | `english_text[target_start:target_end]` 必须等于 `target_text`；只允许 BMP 字符（沿用现有 `ensure_bmp`） |
| 关系 | `a < b`；`derivative` 两端必须都是词 |
| 真题锚点 | 题目必须是 `past_exam`；`chinese_text` 必须等于题目原文对应区间的切片 |
| 状态行 | `step` 在 0–5 之间；`mastered` 必须带 `mastered_at` 和 `mastery_source`；「重新学习」必须清空 `mastered_at` 并把 `status` 降回 `learning` |
| 日志 | `answer` 事件必须带评分和结果；`is_correct` 必须与评分一致（`known` 为真，其余为假） |

实现注意：新建条目时子表的行可能还没写入，校验器要同时看 `session.new` 和数据库。服务层的创建顺序固定为「先建条目并 flush，再挂子表」。

### 3.8 读取期可见性

学习端只看得到满足全部条件的条目：

```
能出现在词汇页 / 进入背诵  ⇔  is_published = true
                              AND review_status = 'approved'
                              AND 没有任何一条来源是 rejected、pending 或未授权
```

真题链接另有两条：

- 只有指向**通过 `public_conditions()` 的真题**的链接才会显示、才计入次数；
- 指向未发布私人题目的链接只在私人通道显示，不计入次数，不显示为「真题」。

授权与考试信息核验在读取期分开裁决：`authorization_status = authorized` 但年份未核验的题目，可以作为「用户提供的授权资料」保留并显示「考试信息待核验」，**不因此被当成未授权而下架，也不被当成已核实真题**。

与题库现有的四道闸门是同一套思路：写入期挡住不合格数据，读取期再裁决一次。

### 3.9 对现有表的影响

**零。** 6 张现有表不加列、不改类型、不加约束。迁移脚本只包含 18 个 `op.create_table` 和索引；`downgrade` 按依赖倒序删表。

---

## 四、词汇来源管理方案

### 4.1 来源怎么落地

来源分为「真题锚点」和「来源登记」两条路径：真题考点直接链到已核验的真题题目；其余内容走 `vocabulary_sources` 登记。登记里的 `kind` 四类取值：

| kind | 含义 | 「已核实」怎么判定 |
| --- | --- | --- |
| `original` | 原创教学词汇 / 整理词汇 | 不需要外部核实。登记为 `verified` + `authorized` |
| `textbook` | 用户提供的授权教材资料 | 书名、版次可核对（`verified`），授权状态 `authorized` 或 `internal_only` |
| `exam_material` | 用户提供的已授权真题资料 | 授权状态 `authorized`；考试年份/月份/批次是否核验独立记录，未核验标待核验 |
| `other_material` | 其他经过核实的教学资料 | `verified` 且写明核实依据 |

真题考点（某词是某年真题考点）仍走 `vocabulary_item_exam_links` → `translation_questions`，前提是题目 `source_type = past_exam`、`verification_status = verified` 且通过 `public_conditions()`。

### 4.2 「真题出现次数」为什么编不了

1. **库里没有这个字段。** 没有任何列可以让人填一个「出现 12 次」。
2. 次数是查出来的：`COUNT(DISTINCT question_id)`，且题目必须通过 `public_conditions()`。
3. 链接必须带证据：中文锚点在题目原文里的位置。写入时校验切片是否一致，编不出「指向不存在位置」的链接。
4. 今天已核验真题是 0，所以**所有词的真题次数都是 0，页面上不会出现任何真题标签**。

### 4.3 现有数据的真实来源分布

现有 409 条标注**不是**可直接导入词汇库的成品，阶段八第一步是先清洗分类（见 4.7）。下表是清洗前的原始分布，用于说明规模，不代表导入数量：

| 数据 | 数量 | 来源类别 | 处理 |
| --- | --- | --- | --- |
| 教材标注转出的单词 | 70 | 教材资料 | 清洗后草稿导入，词性归一化后审核 |
| 教材标注转出的词组 | 279 | 教材资料 | 同上 |
| 原创文章标注转出的单词 | 9 | 原创教学词汇 | 草稿导入 |
| 原创文章标注转出的词组 | 24 | 原创教学词汇 | 草稿导入 |
| 句型标注 | 27 | — | 不进词 / 词组库，保留在学习中心 |
| 33 道私人题 | 33 | 用户提供的真题资料（年份未核验） | 见下 |

33 道私人题是你提供的第三方整理题。你已确认取得授权，但考试年份尚未核实。它们登记为 `exam_material`、`authorization_status = authorized`、`exam_year_verified = false`，作为「用户提供的授权资料」保留，考试信息标「待核验」，**不冒充已核实的历年真题**。

### 4.4 模型生成的内容

`created_via = ai_assisted` 是一个必填标记，接口原样返回。

- 模型可以辅助起草词条，但标记为 `ai_assisted` 的条目**必须人工审核通过**才能上架。
- **音标不允许由模型生成后直接上架。** 模型给的音标错误率不低，而音标是会被学生直接模仿的。没有可靠来源就留空，页面显示「暂无」。
- 页面对审核通过的 `ai_assisted` 内容不加警示标签（它已经过人工审核），但接口和数据里始终可查。

### 4.5 关于外部词典数据

我查了 ECDICT（一个常被引用的开源英汉词典库）的说明页，抓到的正文里有四点：没有看到许可证声明（GitHub 侧边栏的许可证标识没抓到，所以不能断定它没有许可证）；音标是早期用爬虫「从各种资料里面」抓的；中文释义来自多份来源混合；只有一列音标，没有区分英式和美式。

结论：**不做整库导入。** 许可证和每条数据的出处都说不清，不符合这个项目「来源必须可追溯」的规矩。需要音标、派生词时，由编辑逐词核对后录入，不批量搬运。英式音标一时找不到可靠来源，该字段允许为空。

### 4.6 初始来源登记

| kind | name | 核验 | 授权 |
| --- | --- | --- | --- |
| `original` | 译练 CET 原创教学词汇 | `verified` | `authorized` |
| `textbook` | 《中国文化概况》（第二版，英汉对照版） | `verified`（书名、版次可核对） | `authorized`（你已确认获**公开授权**），`authorization_scope` 写明「公开」。正文转录虽获授权，但仍按方案 B 放在私有目录、不进版本库（分发层面的谨慎，与授权状态无关） |
| `exam_material` | 用户提供的第三方整理真题（33 道） | `exam_year_verified = false`，其余考试信息待核验 | `authorized`（你已确认取得授权），授权范围待补充说明 |

### 4.7 现有标注的清洗与分类（阶段八第一步）

不把 409 条标注直接导入词汇库，先清洗。清洗保留原始文章、句子和字符位置关联（`evidence_annotation_id` 指向 `article_annotations`），确保每个词都能追溯到教材或文章原文。清洗规则：

1. **查重**：同一 `normalized` 词条 / 词组在多篇文章重复出现，合并为一条条目，多篇文章的出处记成多条来源关联。
2. **拼写校验**：英文拼写逐词核对，明显拼写错误的不进库，标记待人工确认。
3. **释义校验**：中文释义与上下文是否相符，存疑的停在草稿，不进学习端。
4. **词性归一化**：现有 24 种自由文本词性映射到标准词性枚举，映射不上的保持空并停草稿。
5. **完整性判定**：能独立构成学习条目的（单词、完整词组/固定搭配）才导入；句子、句型、碎片式标注不进词库，保留在学习中心。
6. **适用性判定**：不适合作为独立学习条目的内容（如纯专有名词、明显非四六级翻译词汇）不进库。

清洗产出的每一批都先停在草稿（`review_status = draft`、`is_published = false`），人工审核通过才上架。

---

## 五、间隔复习算法设计

### 5.1 配置

```
算法版本     ladder-1
间隔档位     [0, 1, 3, 7, 15, 30] 天，共 6 档，编号 0–5（初始间隔，可被 interval_override 覆盖）
评分         forgot 不认识 / fuzzy 模糊 / known 认识
掌握状态     5 档：new 未学习 / learning 学习中 / unfamiliar 不熟悉 / familiar 基本掌握 / mastered 已掌握
每日新词量   默认 20（用户可调 1–100）
每日复习上限 默认 不限（可设 1–500）
时区         Asia/Shanghai（配置项 APP_TIMEZONE）
```

配置放在 `app/core/review.py`，可用环境变量覆盖。**改间隔必须同时改算法版本号**，每行状态和日志都记录版本号。后台可编辑的配置表放到内容管理后台阶段。

### 5.2 状态迁移

先定义「今天」：按 `Asia/Shanghai` 的日历日。下次复习时间 = 答题当天 + 间隔天数 的 00:00。所以「1 天」永远是「明天」，不会因为你今晚 23 点背而变成明晚才到期。

| 评分 | 档位变化 | 状态 | 下次复习 |
| --- | --- | --- | --- |
| **不认识** forgot | 降低间隔，见下 | 已掌握的降回 `learning` | 缩短后的间隔 |
| **模糊** fuzzy | 不变 | 保持不变（含 `mastered` 也保持已掌握，不降级） | 当前档位的间隔 |
| **认识** known | +1（最高 5） | 见下 | 新档位的间隔 |

**答错降低间隔的规则**（不再一刀切回第 0 档）：

- 当前在 4–5 档 → 退回 2 档（7 天档）；
- 当前在 2–3 档 → 退回 1 档（1 天档）；
- 当前在 0–1 档 → 保持 0 档，当天再来一次；
- `status = mastered` 答错 → 降回 `learning`，回到 1 档。

答错一律 `lapse_count +1`、`consecutive_correct` 清零。这样答错只把间隔缩短到一个合理档位，而不是把所有积累瞬间清零。

**五档掌握状态怎么推进**（状态由「最近表现」和「档位」共同决定，不是单靠重复点击）：

| 状态 | 判定 |
| --- | --- |
| `new` 未学习 | 从未有过 `answer` 事件 |
| `learning` 学习中 | 开始学习，但连续答对未达到阈值 |
| `unfamiliar` 不熟悉 | 最近有过答错，或连续答对很少，处于低档位 |
| `familiar` 基本掌握 | 达到第 4 档（15 天档）**且 `consecutive_correct >= 2`** |
| `mastered` 已掌握 | 见 5.3 |

三条补充规则：

1. **同一天只推进一次。** 当天第一次答对推进档位；之后当天再答对只记日志，不再推进。反复点击不能刷高掌握等级。
2. **不认识随时生效。** 无论今天推进过没有，答错立刻按上表降低间隔。
3. **第一次见就不会，不算错。** 新词在背诵卡片上自评「不认识」不计入答错次数、不进错词本；专项练习里答错则照算。

**「模糊」与「连续答对」的精确规则**（已定案，可直接落码）：

- **模糊不降级**：无论当前处于哪个档位、哪种状态（包括 `mastered` 已掌握），选择「模糊」都**不改变档位、不改变掌握状态**，只按当前档位重排下次复习时间，并重置 `last_advanced_on`（当天不再推进）。模糊的含义是「想起来了但不确定」，不作惩罚，也不计入答错。
- **`familiar` 基本掌握的硬门槛**：必须**同时**满足「达到第 4 档（15 天档）」和「`consecutive_correct >= 2`」两个条件才从 `learning` 晋升为 `familiar`。仅靠一次答对（`consecutive_correct == 1`）即使已到第 4 档，仍停留在 `learning`，避免「运气好答对一次就跳基本掌握」。
- **`mastered` 已掌握的硬门槛**：见 5.3，必须「达到第 5 档 且 在**不同日期**再次答对」，单日连答不判掌握。

自动判分的练习：答对 = `known`，答错 = `forgot`。

**完整状态转换表（可直接落码）**：

| 场景 | 档位 step | 状态 status | 下次复习 due_at | 连续答对 | 答错计数 |
| --- | --- | --- | --- | --- | --- |
| 不认识（当前 4–5 档） | → 2 | mastered 则降 learning；否则不变 | 当天 +7 天 00:00 | 清零 | +1 |
| 不认识（当前 2–3 档） | → 1 | mastered 则降 learning；否则不变 | 当天 +1 天 00:00 | 清零 | +1 |
| 不认识（当前 0–1 档） | 保持 0 | mastered 则降 learning；否则不变 | 当天（再来一次） | 清零 | +1 |
| 不认识（mastered） | → 1 | → learning | 当天 +1 天 00:00 | 清零 | +1 |
| 模糊（任意档位/状态） | 不变 | 不变（含 mastered 保持） | 当前档位间隔 | 不变 | 不变 |
| 认识（0–4 档，当天首次） | +1 | 见 familiar 门槛 | 新档位间隔 | +1 | 不变 |
| 认识（0–4 档，当天非首次） | 不变 | 不变 | 不重排 | +1 | 不变 |
| 认识（第 5 档，不同日期） | 保持 5 | → mastered | 下次复习 | +1 | 不变 |
| 认识（第 5 档，同一天） | 保持 5 | 保持 familiar | 不推进 | +1 | 不变 |
| 手动「已掌握」 | 保持 | → mastered | 30 天后 | 不变 | 不变 |
| 重新学习（mastered） | 清零 | → learning | 从 0 档重来 | 清零 | 不变（relearned=true） |

> 说明：`familiar` 门槛 = 「第 4 档 且 `consecutive_correct >= 2`」；`mastered` 门槛 = 「第 5 档 且 不同日期再答对」。两次门槛均在对应「认识」事件时判定，不存在独立于作答的状态切换动作。

### 5.3 「掌握」的定义与重新学习

掌握**不是所有词汇必须达到的固定毕业条件**。掌握是「多次独立回忆 + 足够长的间隔」都还记得的结果：

| 途径 | 条件 | 记录 |
| --- | --- | --- |
| 算法判定 | 达到第 5 档（30 天档）后，在**不同日期**再次答对 | `mastery_source = algorithm` |
| 手动标记 | 用户在卡片上点「已掌握」 | `mastery_source = manual`，下次复习 = 30 天后 |

要求「不同日期再答对一次」：第 5 档的 30 天到期那天答对，与当天推进到第 5 档是不同的事件；若当天直接连答到第 5 档，不立即判定掌握，要等下次到期再答对。

`mastered` 不是一个终点：用户可以**重新学习**已掌握的词汇。重新学习会清空档位、`mastered_at`，状态降回 `learning`，从头再走一遍（`relearned = true`）。

算法掌握最快约 **56 天**（第 0 天 → 1 → 4 → 11 → 26 → 56，再等 30 天到期答对才算掌握）。已经会的词不必等，直接点「已掌握」。

### 5.4 时间存储

- 数据库统一存 UTC。SQLite 读回来不带时区（已实测）。
- 服务层比较时间一律用不带时区的 UTC；**对外输出统一转成带 `+00:00` 的时间**，并额外返回 `today`、`due_date`（当地日期字符串）和 `timezone`，前端不用自己做日期运算。
- 复习状态页显示「明天」「3 天后」这类相对说法，不显示时间戳。

### 5.5 会话组成

**单词背诵（`recite`）**

1. 到期复习：状态不是 `new`，且 `due_at` 早于明天 00:00。最久没复习的排前面。
2. 新词：从词池取「每日新词量 − 今天已学会的新词」。词池 = 已上架、类型是词、符合用户目标级别、从未接触过的条目，按难度和 `sort_order` 排。
3. 背的时候答「不认识」的词排到队尾再来一次，同一个词一场最多出现 3 次。

**专项练习（`drill`）**：用户选一种练习方式和范围（全部 / 已学 / 错词本 / 某主题），按题量抽题。

**复习（`review`）**：只取到期词，用卡片自评。

### 5.6 刷新不丢、重复不乱

| 场景 | 处理 |
| --- | --- |
| 答到一半刷新 | 每答一题立刻写日志和状态。重新进入时，服务端找到当天进行中的会话，从第一个未答的题继续 |
| 关浏览器第二天再来 | 前一天的会话自动标记为放弃；到期的词照常出现在「待复习」 |
| 网络卡了重复点提交 | 前端每次作答带一个 `client_event_id`，`(user_key, client_event_id)` 唯一。重发返回第一次的结果，不会记两次 |
| 开两个标签页 | 同一人同一天只有一个进行中的背诵会话，第二个标签页拿到的是同一个会话。同一题谁先提交谁算，后到的得到 409 |
| 选择题刷新后选项变了 | 不会。选项在生成会话时存进了会话条目 |
| 背到一半想跳过 | 「下一个」不评分，只标记跳过，不改档位和下次复习时间 |

### 5.7 可重放

状态行是日志的计算结果。任何一条状态都可以从该用户该词的日志重放得到。改了算法之后跑一次重放脚本，历史进度按新规则重算，不用从头背。

阶段九会有一条测试：随机 200 次作答后，增量更新的状态必须等于重放出来的状态。

---

## 六、词汇学习流程

### 6.1 八种练习方式

| # | 方式 | 代码 | 给用户看 | 用户做 | 判分 | 需要的数据 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 英译中 | `en_to_zh` | 英文单词、音标、词性 | 回忆后点「显示答案」 | 自评 | 释义 |
| 2 | 中译英 | `zh_to_en` | 中文释义、词性 | 4 个英文单词选 1 | 自动 | 释义 + 同词性的其他词 |
| 3 | 单词拼写 | `spelling` | 中文释义、首字母、字母数 | 键盘输入完整拼写 | 自动 | 释义 |
| 4 | 词义选择 | `meaning_choice` | 英文单词 | 4 个中文释义选 1 | 自动 | 释义 + 同词性的其他释义 |
| 5 | 词组搭配 | `collocation` | 例句挖空 + 中文提示 | 4 个词组选 1 | 自动 | 词组 + 关联词 + 例句 |
| 6 | 例句填空 | `cloze` | 英文例句挖空，括号里给原形 | 输入句中的形态 | 自动 | 例句（带目标词偏移） |
| 7 | 同义表达辨析 | `synonym` | 单词、近义词、辨析说明 | 阅读后自评 | 自评 | 同义关系 + 辨析说明 |
| 8 | 中英文互译 | `sentence_translation` | 一句英文或中文 | 心译后对照参考译文 | 自评 | 双语句 |

几条边界是我划的，你有异议可改（见第十三节第 4 条）：1 和 4 的区别是「回忆后自评」对「选择题再认」；2 和 3 的区别是「选」对「写」。

自动判分的规则：去首尾空格、转小写、合并空格、统一弯引号，然后**精确匹配**。不做「差一个字母也算对」。拼错一个字母判错，但反馈里标出「拼写差一点」。拼写本身就是要练的能力，放宽等于没练。

三条诚实说明：

- **同义辨析第一版是自评卡片，不是选择题。** 合格的辨析题需要专门编写的语境句，从现有数据自动生成的题目质量不够。自动出题版放到有了编写题目的内容之后。
- **词库太小时选择题不开放。** 生成 4 个选项至少需要 20 个同词性的词，否则选项会反复出现、形同送分。不满足时页面说明原因。
- 干扰项从同词性、难度相近的词里选，在生成会话时固定。

### 6.2 从内容到学习的全链路

```
内容入库（脚本导入 / 人工编写）
  → 写入期校验 → 停在草稿
  → 审核通过 + 上架 → 进入词池
  → 用户打开「单词背诵」
  → 服务端生成或恢复会话：到期复习 + 新词
  → 逐题作答，每答一题立即写日志、更新状态
  → 会话结束，出结果页
  → 首页五个数字、错词本、学习报告都从同一份日志和状态读
```

每个词对每个用户的状态：

```
未接触（没有状态行）
   │ 第一次进入会话
   ▼
new ──认识──▶ learning（档位 1 → 2 → 3 → 4 → 5）
 ▲                │
 │             不认识：降低间隔（4–5 档退到 2 档，2–3 档退到 1 档，0–1 档留在 0）
 │                │
 └────────────────┘
learning 到第 5 档 ──不同日期再答对──▶ mastered
任意状态 ──手动「已掌握」──▶ mastered
mastered ──重新学习──▶ learning（清空档位，relearned = true）
mastered ──答错──▶ learning（回到 1 档）

五档状态：new 未学习 / learning 学习中 / unfamiliar 不熟悉 / familiar 基本掌握 / mastered 已掌握
（状态由最近表现 + 档位共同决定，见 5.2）
```

### 6.3 单词背诵页

```
┌──────────────────────────────────────────────────────┐
│ 本组 7 / 23      今日 新词 5/20   复习 2/6     [退出] │
│ ━━━━━━━━━━━━━━━░░░░░░░░░░░░░░░░░░░░░░░░░░░░          │
├──────────────────────────────────────────────────────┤
│                                                      │
│                    enthusiasm                        │  ← 单词本身最大
│            英 /ɪnˈθjuːziæzəm/   美 /ɪnˈθuːziæzəm/  [发音] │
│                          名词                         │
│                                                      │
│             ░░░░░░ 释义已隐藏，点击显示 ░░░░░░░          │
│                                                      │
├──────────────────────────────────────────────────────┤
│        [ 不认识 ]      [ 模糊 ]      [ 认识 ]          │  ← 显示答案后出现
│                                              [下一个]  │
└──────────────────────────────────────────────────────┘
```

| 要求 | 怎么做 |
| --- | --- |
| 突出英文单词本身 | 单词用新增的设计令牌 `--text-recite-word`（56px），是页面上最大的字。现有最大的令牌是 28px，不够 |
| 隐藏中文释义 | 默认用浅色遮罩盖住，写「点击显示答案」 |
| 点击显示答案 | 点卡片或按空格；显示后出现三个评分按钮 |
| 切换下一个 | 评分后自动进入下一张；也提供「下一个」按钮，不评分只跳过 |
| 标记掌握程度 | 不认识 / 模糊 / 认识 三个按钮；卡片右上角有「已掌握」快捷标记 |
| 不做成表格 | 整页是一张居中的卡片，最宽 720px |

键盘：空格 = 显示答案，1 / 2 / 3 = 三个评分，Esc = 退出。

显示答案后的内容：全部释义（词性 + 中文）、一条例句（目标词加粗）、常见搭配（可点击跳到词组详情）。发音按钮没有音频时禁用并提示「暂无音频」。

手机端：卡片全宽，三个评分按钮固定在底部，高度不小于 44px。

### 6.4 错词本规则

| 进入 | 满足任一条：专项练习答错；背诵时对不是新词的词自评「不认识」；手动加入 |
| --- | --- |
| 移出 | 掌握后自动移出；或手动移出 |
| 再进 | 手动移出后再次答错，重新进入 |
| 可做 | 列表（错误次数、最近错误时间、当前状态）；「练这些错词」直接生成专项练习会话 |

翻译练习提交后**不会**自动把词加入错词本：没有 AI 判分，系统不知道你哪个词没用对。只能从词汇页手动加入。

### 6.5 首页五个数字的精确定义

| 数字 | 定义 |
| --- | --- |
| 今日待背单词 | 每日新词量 − 今天已学会的新词数，不超过词池剩余量 |
| 今日已背单词 | 今天至少答对一次的词，去重，含新词和复习词 |
| 待复习单词 | 状态不是新词、下次复习时间早于明天 00:00 的词 |
| 累计掌握词汇 | 状态为 `mastered` 的词 |
| 当前词汇学习进度 | 至少答对过一次的词 ÷ 词库已上架词总数，按用户的目标级别算 |

新用户看到的是 0、0、0、0、0%。这是真实状态。

---

## 七、API 接口设计

### 7.1 约定

沿用现有约定：统一响应 `{code, message, data}`；查询参数和 JSON 字段用下划线；资源不存在或不属于当前用户返回 404；状态冲突返回 409。学习相关接口需要 `X-Client-Id`。

### 7.2 词汇内容（公开）

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/api/v1/vocabulary/taxonomy` | 筛选字典：主题、适用级别、难度、来源类别，附带各选项的数量 |
| GET | `/api/v1/vocabulary` | 词汇列表。参数：`keyword`、`topic`、`exam_type`、`difficulty`、`source_kind`、`page`、`page_size` |
| GET | `/api/v1/vocabulary/{id}` | 词汇详情：释义、例句、搭配、同反义派生、主题、适用级别、来源、真题锚点、相关题目、我的学习状态 |
| GET | `/api/v1/phrases` | 词组列表 |
| GET | `/api/v1/phrases/{id}` | 词组详情：构成词、释义、例句、主题、来源 |
| GET | `/api/v1/vocabulary/sources` | 来源登记（公开部分），供「词汇来源说明」页使用 |

词组单独用 `/phrases` 前缀，不放在 `/vocabulary/phrases`，避免和 `/vocabulary/{id}` 抢路径。

词汇列表项的主要字段：

```
id, headword, phonetic_br, phonetic_us,
senses: [{part_of_speech, part_of_speech_label, meaning_cn}],
difficulty, difficulty_label,
topics: [代码], topic_labels: [中文],
exam_types: ["cet4", "cet6"],
source_kinds: ["textbook", "original"],
exam_count: 0,
created_via: "manual" | "imported" | "ai_assisted",
phrase_count, example_count,
my_state: {status, step, due_date, lapse_count} | null
```

`exam_count` 是实时数出来的，不是存的。

### 7.3 学习与复习（需要 `X-Client-Id`）

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/api/v1/study/overview` | 首页五个数字 + 今日新词和复习的明细 + 连续学习天数 |
| PUT | `/api/v1/study/settings` | 每日新词量、每日复习上限、目标级别 |
| POST | `/api/v1/study/sessions` | 开始练习。同类的进行中会话存在时直接返回它（即恢复） |
| GET | `/api/v1/study/sessions` | 历史会话，分页 |
| GET | `/api/v1/study/sessions/{id}` | 会话详情：进度 + 第一个未答的题 |
| POST | `/api/v1/study/sessions/{id}/answers` | 提交一题的答案 |
| POST | `/api/v1/study/sessions/{id}/finish` | 结束会话，返回本组结果 |
| POST | `/api/v1/study/sessions/{id}/abandon` | 放弃会话 |
| GET | `/api/v1/study/items/{item_id}` | 某个词的学习状态和作答历史 |
| PUT | `/api/v1/study/items/{item_id}/mastery` | 手动标记或取消「已掌握」 |
| PUT | `/api/v1/study/items/{item_id}/wrong-book` | 手动加入或移出错词本 |
| GET | `/api/v1/study/wrong-book` | 错词本 |
| GET | `/api/v1/study/review/forecast` | 未来 7 天每天的到期数量 |
| GET | `/api/v1/study/logs` | 复习历史，可按词和练习方式筛选 |
| GET | `/api/v1/study/report` | 学习报告聚合数据 |
| GET | `/api/v1/study/progress/export` | 导出学习进度（JSON） |
| POST | `/api/v1/study/progress/import` | 导入学习进度（按 `client_event_id` 去重） |

### 7.4 关键示例

开始或恢复一次背诵：

```
POST /api/v1/study/sessions
{ "kind": "recite" }

200
{
  "code": 200,
  "message": "已恢复进行中的练习",
  "data": {
    "session": {"id": 12, "kind": "recite", "status": "in_progress",
                "study_date": "2026-11-27", "total": 23, "answered": 5, "correct": 4},
    "current": {"session_item_id": 301, "position": 5, "item_id": 88,
                "exercise_type": "en_to_zh",
                "prompt": {"headword": "enthusiasm", "phonetic_us": "..."}},
    "today": {"new_learned": 4, "new_target": 20, "review_done": 1, "review_total": 6},
    "remaining": 18
  }
}
```

提交一题：

```
POST /api/v1/study/sessions/12/answers
{ "session_item_id": 301, "client_event_id": "6f1c0a2e-...",
  "rating": "known", "response_ms": 3200 }

200
{
  "code": 200, "message": "success",
  "data": {
    "is_correct": true,
    "item_state": {"status": "learning", "step": 1, "interval_days": 1,
                   "due_at": "2026-11-27T16:00:00+00:00", "due_date": "2026-11-28"},
    "progress": {"answered": 6, "total": 23, "correct": 5},
    "finished": false,
    "next": {"session_item_id": 302, "position": 6, "item_id": 91,
             "exercise_type": "en_to_zh", "prompt": {}}
  }
}

409  该题已作答（另一个标签页先提交了）；用同一个 client_event_id 重发则返回 200 和第一次的结果
```

`due_at` 是「2026-11-28 00:00（上海时间）」对应的 UTC 时刻，同时给当地日期 `due_date`。

### 7.5 管理接口（阶段十四）

`/api/v1/admin/*`：词条与词组的增改、审核、上架；来源登记；批量导入；复习配置。全部需要管理员登录。管理员与登录会话需要另加 2 张表，不在上述 18 张之内，放到阶段十四单独出补充设计；鉴权做法见路线文档阶段十四。

---

## 八、前端页面结构与路由

### 8.1 新增路由

| 路径 | 名称 | 页面 | 面包屑上级 |
| --- | --- | --- | --- |
| `/vocabulary` | `vocabulary` | `vocabulary/VocabularyListView.vue` | 首页 |
| `/vocabulary/:id` | `vocabulary-detail` | `vocabulary/VocabularyDetailView.vue` | 重点词汇 |
| `/phrases` | `phrases` | `vocabulary/PhraseListView.vue` | 首页 |
| `/phrases/:id` | `phrase-detail` | `vocabulary/PhraseDetailView.vue` | 词组与固定搭配 |
| `/recite` | `recite` | `study/ReciteView.vue` | 首页 |
| `/drill` | `drill` | `study/DrillView.vue` | 首页 |
| `/wrongbook` | `wrongbook` | `study/WrongBookView.vue` | 首页 |
| `/review` | `review-center` | `study/ReviewCenterView.vue` | 首页 |
| `/reports` | `reports` | `study/ReportView.vue` | 首页 |
| `/practice/exams` | `practice-exams` | `practice/ExamPracticeView.vue` | 首页 |
| `/practice/mock` | `practice-mock` | `practice/MockPracticeView.vue` | 首页 |
| `/admin/*` | `admin-*` | `admin/*`，使用独立的 `AdminLayout.vue` | — |

现有路由全部保留，包括 `/practice`、`/practice/questions`、`/practice/mine`、`/practice/attempts`。AI 批改路由 `/practice/gradings/:gradingId` 已按决策删除。

### 8.2 组件

```
components/vocabulary/
  VocabularyCard.vue        列表卡片：单词、音标、词性、来源角标
  SenseList.vue             释义列表
  ExampleList.vue           例句（目标词加粗，按偏移切片，不用字符串替换）
  SourceBadge.vue           来源角标 + 「未核验」「仅本机」提示
  PhraseChips.vue           搭配标签
components/study/
  ReciteCard.vue            背诵卡片
  RatingBar.vue             三个评分按钮
  SessionProgress.vue       进度条 + 今日概况
  SessionResult.vue         本组结果
  DrillQuestion.vue         专项练习题面（选择 / 输入两种）
composables/
  useStudySession.ts        会话的界面状态：当前题、是否已显示答案、提交中
```

`useStudySession` 只保存界面状态。进度、档位、下次复习时间一律以服务端返回为准，前端不自己算。

新增文件：`types/vocabulary.ts`、`types/study.ts`、`api/modules/vocabulary.ts`、`api/modules/study.ts`、`api/modules/dashboard.ts`。

### 8.3 词与词组的展示区分（前端硬要求）

词和词组共表只是后台复用，**前端展示必须完全分开**，字段按条目类型分别渲染：

| 展示项 | 单词（`item_type = word`） | 词组（`item_type = phrase`） |
| --- | --- | --- |
| 英文（最大字） | 单词 `headword` | 词组 `text` |
| 音标 | `phonetic_br` / `phonetic_us` | 无（不显示空音标） |
| 发音 | `audio_key`，缺省显示「暂无」 | 无 |
| 中文释义 | `translation_vocabulary_senses`（释义 + 词性） | `translation_phrase_senses`（释义，可带语境） |
| 词性 | 每条释义的 `part_of_speech` | 无（词组类型 `phrase_type` 作为分类标签） |
| 派生词 | `vocabulary_item_relations`（`derivative`） | 无 |
| 常见搭配 / 固定搭配 | `translation_phrase_heads`（该词参与的词组） | `phrase_type = fixed_expression` 时展示；相关词见 `phrase_heads` |
| 同义表达 / 可替换表达 | `vocabulary_item_relations`（`synonym`） | `vocabulary_item_relations`（`synonym`，可替换表达） |
| 例句 | `vocabulary_item_examples` | `vocabulary_item_examples` |

**不拆词**：词组永远作为一个整体条目呈现，不拆成孤立单词，不因「构成词」关系而丢失搭配含义。`translation_phrase_heads` 只用于「某个词的常见搭配」反查，不作为词组页面的主体展示。

### 8.4 导航

从 7 项变成 12 项，分四组，否则扫不动：

| 组 | 模块 |
| --- | --- |
| 学词汇 | 重点词汇、单词背诵、词组与固定搭配 |
| 练翻译 | 学习中心、四六级真题练习、原创模拟练习 |
| 巩固 | 单词专项练习、错词本、复习中心 |
| 分析与管理 | 学习报告、内容管理后台 |

- 没做的模块沿用现在的做法：灰色 + 「即将开放」，不做假跳转。
- 「AI 智能批改」随模块删除一并移除，导航里不再出现。
- 76px 图标栏模式靠悬停提示；手机抽屉可滚动。

### 8.5 首页改造

| 区块 | 现在 | 改成 |
| --- | --- | --- |
| 学习数据概览（4 卡） | 演示数字 | 5 个真实数字：今日待背、今日已背、待复习、累计掌握、学习进度 |
| 今日计划 | 演示任务 | 今日新词 k/20、到期复习 n、翻译练习 1 段。前两项来自真实数据，第三项按当天是否有已提交的翻译练习算 |
| 继续学习 | 演示文章 | 真实：进行中的背诵会话，或未提交的翻译草稿 |
| 学习趋势（学习分钟） | 演示折线 | **近 7 天每天答对的词数**。学习时长没有数据源，无法真实统计，不显示 |
| 主题掌握 | 演示百分比 | 各主题的词汇学习进度 |
| 快捷入口 | 4 个不可点 | 5 个真链接：背单词、专项练习、真题练习、模拟练习、学习中心 |

`src/mocks/dashboard.ts` 在首页接完真实数据后删除。

### 8.6 视觉

只用现有的设计令牌：浅绿主色、白色圆角卡片、页面底 `#F5F8F5`。不新增颜色，只新增一个字号令牌。响应式断点沿用：桌面侧栏 240px、平板图标栏、手机抽屉。

---

## 九、与现有题库、学习中心的关联方式

| 关联点 | 做法 |
| --- | --- |
| 共用枚举 | `ExamType`、`QuestionTopic`、`VerificationStatus`、`AuthorizationStatus` 直接导入复用，不复制一份 |
| 真题锚点 | `vocabulary_item_exam_links` → `translation_questions.id`，带中文原文的偏移证据 |
| 可见性联动 | 链接指向的题目必须通过 `public_conditions()` 才显示、才计数。私人题的链接只在 `/practice/mine` 可见 |
| 题目详情页 | 新增「本题考点词」区块：已上架且链接到本题的词，加上同主题的词 |
| 词汇详情页 | 新增「相关题目」：链接到的真题 + 同主题的公开题 |
| 学习中心 | `article_annotations` 是第一批词汇的来源，`evidence_annotation_id` 记录每条词是从哪条标注来的 |
| 翻译句子练习 | 189 组 `article_sentences` 是现成材料，本次不开发 |
| 不做的事 | 不改 `translation_questions`、`translation_attempts`、`translation_gradings` 的结构；翻译练习提交后不自动更新词汇状态 |

---

## 十、AI 批改模块的处置（已确认：删除）

现状：第六阶段做了 `services/ai/`、`translation_gradings` 表、4 个接口、结果页、练习页上的批改按钮。本机没有配置密钥，功能实际不可用。导航里有「AI 智能批改」占位，首页快捷入口和私人材料说明文案里都在推荐它。

**决策：选 C，删除。** 你明确不需要 AI 智能批改、AI 评分、AI 生成译文。这些功能从正式产品规划中删除。

删除范围与边界（阶段七执行）：

**删除**

- `backend/app/services/ai/` 整个目录（provider、prompts、编排）；
- `backend/app/core/config.py` 里的 `AI_*` 配置项；
- `.env.example` 与 README 里的 AI 配置说明；
- AI 批改相关接口：`/practice/grading/capability`、`/practice/attempts/{id}/grade`、`/practice/attempts/{id}/gradings`、`/practice/gradings/{grading_id}`；
- 前端：批改结果页、练习页上的批改按钮与结果区块、导航「AI 智能批改」、首页快捷入口里的 AI 批改项、私人材料说明里推荐 AI 批改的文案；
- `docs/ai-grading.md`；
- 相关测试。

**保留不动**

- `TranslationAttempt` 及其全部练习、草稿、提交能力（练习功能不受影响）；
- `translation_questions` 题库、学习中心、私人材料通道；
- 已应用的 Alembic 历史迁移文件（一个都不删）；
- 数据库里的历史数据（`translation_gradings` 表结构由新增迁移 `DROP`，但**不直接删库里的数据**——迁移只做结构变更；是否清理历史批改记录由你决定，默认保留）。

**执行前必做**

- 检查依赖关系：确认 `services/ai/` 没有被练习、题库、学习中心的通用组件引用，避免误删。删除前先 `grep` 引用点。
- 走一个新的 Alembic 迁移 `drop` 掉 `translation_gradings` 表，而不是改历史迁移文件。
- 删除后跑四项基线，确认练习流程不回归。

若检查发现 `translation_gradings` 被练习记录等模块外键引用，则停下来报告，不硬删。

---

## 十一、开发阶段划分

| 阶段 | 名称 | 交付 | 验收要点 |
| --- | --- | --- | --- |
| 七 | 词汇库数据模型与迁移 | Git 初始化与排敏、18 张表、枚举、中文标签、写入期校验、AI 模块删除、文档对齐 | 旧表零改动（行数不变）；旧测试全过；`alembic check` 无差异；敏感文件不入库 |
| 八 | 词汇内容整理、导入与审核 | 标注清洗分类、来源登记、首批 50 个原创词汇、词汇/词组列表与详情页 | 真题次数全为 0 且无真题标签；未核验链接不显示；清洗不直接导入；首批 50 词经你审核 |
| 九 | 单词背诵系统 | 复习引擎、会话、日志、状态、背诵页 | 完整走完档位；答错降档规则；跨日边界；刷新恢复；重复提交不重复记；重放一致 |
| 十 | 单词专项练习系统 | 8 种练习方式、结果页 | 8 种方式各自可完成一轮；判分规则；词库不足时不开放选择题 |
| 十一 | 错词本与间隔复习中心 | 错词本、复习中心、进度导出导入 | 错词进出规则；未来 7 天到期分布；导出后导入到另一个标识得到相同状态 |
| 十二 | 首页和学习报告 | 首页真实数据、报告页、导航 12 项 | 首页没有任何演示数字；5 个数字与数据库对得上 |
| 十三 | 真题、模拟题与练习体验优化 | 两个独立页面、题目与词汇互相链接 | 公开真题 0 的真实空状态；私人材料标注「年份未核验」 |
| 十四 | 内容管理后台 | 登录、审核、编辑、导入、配置 | 未登录不能访问任何管理接口 |
| 十五 | 全站测试、性能优化和交付 | 全链路回归、性能、安全、文档收尾 | 全站测试通过；性能与安全项闭环 |

详细范围、顺序理由和每阶段的验收标准见 `docs/roadmap.md`。词汇系统（七～十一）优先级高于其他新增功能。

---

## 十二、技术风险

| # | 风险 | 依据 | 对策 | 阶段 |
| --- | --- | --- | --- | --- |
| 1 | **敏感文件入库** | `.env` 含密钥、教材正文是受版权保护的转录、私人真题未获公开授权、历史日志含明文数据库密码 | 完善 `.gitignore`，首次提交前用 `git status --ignored` 核对；`.workbuddy` 在项目外不随本项目入库 | 七 |
| 2 | **进度丢失** | 没有账号，匿名标识在浏览器本地 | 导出/导入进度；页面明确提示清缓存会丢；账号体系列入后续 | 十一 |
| 3 | **单词内容不足** | 现有只能转出 79 个词 | 首批 200 个原创教学词汇分批审核（先 50）；内容建设是持续工作 | 八起 |
| 4 | 音标没有可靠来源 | 外部词典库的许可证和逐条出处说不清 | 字段允许为空；逐词核对录入；不用模型生成 | 八起 |
| 5 | 时区和跨日 | SQLite 时间不带时区（实测） | 服务层统一处理；测试覆盖 23:59 与 00:01 | 九 |
| 6 | 自动出题质量 | 干扰项可能歧义；辨析题无法自动生成 | 选项固定并存快照；辨析第一版做自评；词库不足不开放选择题 | 十 |
| 7 | 约束改不动 | CHECK 变化自动迁移发现不了（实测）；SQLite 改约束要重建表 | 建表时一次写全；迁移脚本人工核对 | 七 |
| 8 | 新建对象校验时机 | `before_flush` 时新对象的 id 可能还没有 | 服务层固定「先建条目并 flush 再挂子表」；校验器同时看 `session.new` | 七 |
| 9 | 管理后台没有鉴权 | 现在没有任何登录 | 后台放在最后一个阶段，且自带登录；在那之前内容只走脚本导入 | 十四 |
| 10 | 导航变长 | 7 项 → 12 项 | 分四组；图标栏模式靠悬停提示；手机抽屉可滚动 | 七、十二 |
| 11 | 验证环境 | 开发服务器在当前沙箱启动不了（历史问题） | 继续用生产构建 + 预览 + 浏览器实测，不凭代码声称通过 | 全部 |

---

## 十三、决策落实与设计调整汇总

### 已确认的三项决策

1. **Git 版本控制：同意。** 执行前先排敏（`.env`、数据库文件、密钥、用户资料、授权证明、原始教材与真题文件、含敏感信息的历史日志），完善 `.gitignore`，确认敏感文件不进入版本库后再首次提交。不删除现有项目文件。
2. **AI 批改模块：选 C，删除。** 边界见第十节：不破坏练习、`TranslationAttempt`、题库、学习中心；不删历史迁移文件；不删历史数据；删前检查依赖。
3. **首批词汇：同意 200 个原创教学词汇，分批审核。** 先做 50 个提交审核，通过后再继续。四六级合理分级，覆盖中国文化与四六级翻译常见主题，重点传统文化、节日、饮食、建筑、历史、教育、科技、经济、生态、社会发展；同时建设常用词组和固定搭配；每词给准确释义、词性、音标、例句、搭配。**一律标原创教学词汇 / 整理词汇，绝不标真题高频、绝不虚构出现次数。**

### 按本次要求调整的设计

| 调整点 | 变化 |
| --- | --- |
| 掌握状态 | 从 3 档（new/learning/mastered）改为 5 档（未学习/学习中/不熟悉/基本掌握/已掌握） |
| 答错降档 | 从「答错回 0 档」改为「按档位合理降低」（4–5→2，2–3→1，0–1→0） |
| 掌握条件 | 不再是 56 天固定毕业；到第 5 档后需不同日期再答对；可重新学习 |
| 防刷 | 同一天只推进一次；状态由最近表现 + 档位共同决定，反复点击不刷高 |
| 来源分类 | 新增 `exam_material` 类；授权与考试信息核验分离；年份待核验≠无授权 |
| 词/词组展示 | 前端按 `item_type` 严格区分展示字段，词组不拆词 |
| 现有标注 | 新增 4.7 清洗分类流程，不直接导入，保留原文/句子/字符位置追溯 |
| 教材内容 | 未经授权不做公开下载；词汇按实际允许范围整理学习，不扩权 |
| 阶段划分 | 从七～十四改为七～十五，词汇系统优先 |

### 沿用我先按建议处理、你有异议可改的事项

4. 八种练习方式的边界（见 6.1）。
5. 同义表达辨析第一版做自评卡片，不做选择题。
6. 翻译句子练习暂缓。
7. 教材授权：你已确认《中国文化概况》获**公开授权**，来源登记为 `authorized`；正文转录仍按方案 B 放私有目录、不进版本库。

---

## 十四、本次检查做了什么（可复核）

全部是只读操作或在内存库 / 临时环境里的一次性实验。

| 操作 | 结果 |
| --- | --- |
| 遍历 `backend/app`、`frontend/src`、`docs/`、`alembic/versions` | 文件清单见 1.1、1.2 |
| 读 6 个模型文件、校验器、服务层、路由、侧栏、首页 | 结论见 1.4 |
| 查 `yilian_cet.db` 各表行数与标注分布 | 见 1.2、4.3 |
| `pytest` / `alembic check` / `vue-tsc` / `eslint` | 见 1.3 |
| 内存库验证约束 | 共享主键级联、`CHECK (a < b)`、复合主键、含 NULL 的 UNIQUE、`RESTRICT` 全部按预期生效 |
| 内存库验证时间往返 | 写入带时区，读回不带；与带时区时间比较抛 `TypeError` |
| 内存库验证自动迁移 | 新建表带 CHECK；已有表加 CHECK 检测不到；加 UNIQUE 能检测到 |
| 查阅 ECDICT 说明页 | 抓到的正文无许可证声明；音标来源为早期抓取；多来源混合；未区分英美音标 |
| Git 排敏排查（本次） | 见下表 |

Git 排敏排查结果（2026-11-27，只读）：

| 排查项 | 结果 |
| --- | --- |
| `.env` 文件 | `backend/.env` 存在，已被 `.gitignore` 忽略；当前 `AI_API_KEY=`、`DATABASE_URL=` 均为空，无真实密钥 |
| 数据库文件 | `backend/yilian_cet.db`，已被 `backend/*.db` 忽略 |
| 密钥/证书 | 无 `*.key`/`*.pem` 等文件 |
| 私人真题材料 | `backend/data/private/private_exam_materials.json`（33 道），已被 `backend/data/private/` 忽略 |
| 教材正文 | 已按方案 B 迁移到 `backend/data/textbook/`（私有目录，`.gitignore` 忽略），不再入库；授权状态为公开授权，正文不进版本库仅是分发层面的谨慎 |
| 含敏感信息的历史日志 | `.workbuddy/memory/2026-11-17.md` 有明文数据库密码；`.workbuddy` 在项目目录之外，不随本项目 Git 入库，但需你更换密码 |

本次新增或修改的文件：

- `docs/vocabulary-design.md`（新增，本文；v2 按决策修订）
- `docs/roadmap.md`（新增；v2 重排为十五阶段）
- `README.md`（改了开头的定位和进度说明，加了两条文档链接）
- `.gitignore`（补充敏感文件排除）
- `.workbuddy/memory/` 下的工作日志和项目备忘

---

## 十五、首批 50 个原创教学词汇的审核方案

**目标**：整理 50 个原创教学词汇，先提交你审核，通过后再做第二批（共 200 个）。

### 15.1 选题范围

四级和六级合理分级；覆盖中国文化及四六级翻译常见主题，重点：

传统文化、传统节日、饮食文化、建筑、历史、教育、科技、经济、生态环境、社会发展。

优先选择**适合翻译写作、汉译英表达**的词汇（即中文概念 → 英文表达的常用词），而非生僻词。

### 15.2 每个词汇提供的内容

| 字段 | 要求 |
| --- | --- |
| 英文 | 准确拼写，`normalized` 自动生成 |
| 中文释义 | 准确，一词多义时分条列出 |
| 词性 | 标准词性枚举 |
| 音标 | 英美音标，**无可靠来源时留空并标「暂无」，绝不模型生成** |
| 例句 | 1–2 条，中文翻译齐全，目标词带偏移 |
| 常见搭配 | 关联词组 / 固定搭配（必要时同步建词组条目） |

### 15.3 来源标记

- 每个词汇 `vocabulary_sources.kind = original`，来源名「译练 CET 原创教学词汇」。
- `created_via = manual`（人工整理）或 `ai_assisted`（模型辅助起草、必须人工审核）。
- **绝不标「历年真题高频」，绝不虚构出现次数。** 真题次数字段由链接数查询所得，初始为 0。

### 15.4 审核流程

1. 我按主题分组整理 50 个词汇，产出审核表（Markdown 或 CSV，一词一行，含全部字段）。
2. 你逐词审核：通过 / 修改 / 删除，标记问题。
3. 审核通过的词才进入词汇库（草稿 → 你确认 → 上架）；未通过的退回修改。
4. 第一批 50 个全部通过后，再启动第二批。

### 15.5 交付与验收

- 交付物：审核表 + 审核通过的词条草稿数据（不自动上架）。
- 验收标准：50 个词汇覆盖的十个主题都有分布；四六级分级合理；无任何「真题高频」或虚构次数；音标缺失处如实标「暂无」。

