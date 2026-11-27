# 题库与练习系统（第五阶段）

本阶段在已验收的首页、学习中心之上，新增「四六级翻译题库 + 整段翻译练习闭环」。
**不含 AI 批改**：提交只记录答案，不评分、不给分项反馈，界面上也不出现任何分数。

---

## 一、范围

| 已实现 | 未实现（留给后续阶段） |
| --- | --- |
| 题目浏览（四级 / 六级 / 原创模拟 / 教材练习） | AI 智能批改、评分与分项反馈 |
| 按考试类型、来源、年份、主题、难度、关键词筛选 | 专项训练、复习中心、学习报告 |
| 整段翻译作答、草稿自动保存、提交 | 账号体系与跨设备同步 |
| 练习记录列表与详情、多次练习并存 | 真题批量采集与自动 OCR 录入 |

---

## 二、数据模型

两张表，迁移 `20261118_2201-dc957e9f0eb7`。

### 1. `translation_questions`（题目）

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` / `slug` / `title` | int / varchar(120) / varchar(200) | `slug` 唯一，作为接口主键对外 |
| `exam_type` | 枚举 `cet4` / `cet6` | |
| `source_type` | 枚举 `past_exam` / `mock` / `textbook_exercise` | **题目来源**，与授权无关 |
| `exam_year` | int，可空 | 仅真题可填，非真题必须为空 |
| `exam_session` | varchar(32)，可空 | 如「2021年6月」，仅真题可填 |
| `topic` | 枚举，12 个主题 | 与教材章节体系对齐 |
| `difficulty` | 枚举 `cet4_basic` / `cet4_advanced` / `cet6_advanced` | |
| `chinese_text` | text | 中文原文，至少 10 个字符 |
| `reference_translation` | text，可空 | 参考译文 |
| `reference_translation_authorized` | bool，默认 false | **译文是否获授权展示**，与原文授权分开 |
| `source_name` / `source_url` / `source_description` | varchar / varchar / text | 来源名称、网址、说明 |
| `verification_status` | 枚举 `pending` / `verified` / `rejected` | 出处核验状态 |
| `verification_note` | text，可空 | 核验依据（依据哪份材料、比对了什么） |
| `authorization_status` | 枚举 `pending` / `authorized` / `unauthorized` / `internal_only` | 原文授权状态 |
| `authorization_note` | text，可空 | 授权方与范围，或仅内部使用的原因 |
| `is_published` | bool，默认 false | 是否对外展示 |

索引：`(is_published, source_type, exam_type)`、`(is_published, exam_year)`、
`(is_published, topic)`、`(is_published, created_at)`，覆盖列表页的四种高频组合。

### 2. `translation_attempts`（练习记录）

| 字段 | 说明 |
| --- | --- |
| `user_key` | 匿名练习标识，由浏览器生成并持久化，**不是账号** |
| `question_id` | 外键，`ON DELETE CASCADE` |
| `answer_text` | 用户译文 |
| `status` | `draft` / `submitted` |
| `started_at` / `submitted_at` | 开始作答 / 提交时间 |

**只追加不覆盖**：每次练习都是新的一行，草稿可反复更新，提交后即冻结；
再次练习会新建记录，历史提交永远保留。同一题允许多条记录，
因此没有加「一人一题唯一」约束。

### 3. 为什么不加「导入批次」表

来源可追溯性由 `source_name` / `source_url` / `source_description` / `verification_note`
四个字段承担，单条题目即可完整说明「从哪来、谁核验、依据什么」。
当真题规模达到几十条、需要整批回滚或对比不同批次时，再加 `import_batch` 表更划算；
现在加只会增加一张空表。

---

## 三、四道闸门：什么内容能出现在页面上

来源、核验、原文授权、译文授权是**四个独立维度**，任一维度不满足都不展示对应内容。

```
能出现在列表/详情  ⇔  is_published
                     AND  verification_status ≠ rejected
                     AND  authorization_status ∈ {authorized, internal_only}
                     AND  (source_type ≠ past_exam OR verification_status = verified)

能显示参考译文    ⇔  上面全部成立
                     AND  reference_translation 非空
                     AND  reference_translation_authorized = true
```

实现位置：

- **写入期**：`app/db/validators.py` 的 `validate_question()` 挂在 `before_flush` 上。
  无论数据来自 seed 脚本、批量导入还是将来的后台，只要想写进库就必须满足：
  真题必须有合理年份 + 批次 + 来源；标记已核验必须写核验依据；
  非真题不得携带年份；未核验的真题不能 `is_published=true`；未授权（`pending` / `unauthorized`）不能发布。
- **读取期**：`app/services/practice_service.py` 的 `public_conditions()` 与
  `resolve_reference()` 是唯一出口，接口层不做第二套判断。

因此「待核验真题混进正式列表」这件事在数据库层面就不可能发生，
即使有人绕过接口直接改库，读取期条件也会把它挡掉。

---

## 四、内容现状（真实数据）

| 来源 | 数量 | 说明 |
| --- | --- | --- |
| `past_exam` 历年真题 | **0** | 没有可靠且已获授权的真题原文，**不编造** |
| `mock` 平台原创模拟题 | 12 | 12 个主题各一道，四级 6 道 / 六级 6 道 |
| `textbook_exercise` 教材配套练习 | 0 | 复习题 docx 是选择题与简答题，不是段落翻译，未硬凑 |

因此题库首页的「四级真题 / 六级真题」入口显示 0，点进去是明确的空状态说明。
这是真实状态，不是加载失败。

> 另有 33 道用户提供的第三方整理真题，存放在独立通道
> `/practice/mine`，不参与上表的任何统计。为什么不并入题库见第十一节。

### 原创模拟题清单

| slug | 主题 | 考试 | 难度 |
| --- | --- | --- | --- |
| `mock-festival-lantern-riddles` | 传统节日 | 四级 | 四级基础 |
| `mock-food-tofu` | 饮食文化 | 四级 | 四级进阶 |
| `mock-clothing-hanfu` | 服饰 | 四级 | 四级基础 |
| `mock-tourism-west-lake` | 旅游城市 | 四级 | 四级进阶 |
| `mock-education-village-teacher` | 教育 | 四级 | 四级进阶 |
| `mock-sports-tai-chi` | 体育 | 四级 | 四级基础 |
| `mock-philosophy-doctrine-of-mean` | 哲学与宗教 | 六级 | 六级进阶 |
| `mock-literature-tang-poetry` | 文学 | 六级 | 六级进阶 |
| `mock-art-calligraphy` | 艺术 | 六级 | 六级进阶 |
| `mock-technology-high-speed-rail` | 科技 | 六级 | 六级进阶 |
| `mock-architecture-huizhou-houses` | 建筑 | 六级 | 六级进阶 |
| `mock-heritage-conservation` | 世界遗产 | 六级 | 六级进阶 |

全部为自撰中文原文 + 自撰参考译文，未使用教材正文、课后练习或参考答案，
来源统一标注「译练 CET 平台原创」，授权状态 `authorized`，`exam_year` 为空。

---

## 五、匿名练习的边界

**现状**：没有账号体系。前端 `utils/clientId.ts` 在 localStorage 里生成一个
`web-<uuid>` 字符串，随请求头 `X-Client-Id` 发送，后端以 `user_key` 存储。

| 能做 | 不能做 |
| --- | --- |
| 同一浏览器内保存、查看自己的练习记录 | 跨设备 / 跨浏览器同步 |
| 换账号看不同记录（清缓存即可） | 防止他人伪造标识读取记录 |
| — | 找回丢失的记录 |

**安全说明**：`user_key` 不是凭据，只用于「区分不同浏览器」，接口按它过滤数据，
但任何人都能构造一个标识读取对应记录。本阶段的数据是练习草稿，不含隐私信息，
因此接受这个权衡；设计文档在此明确记录，避免被误认为已实现鉴权。

**未来迁移方案**（接入账号时）：

1. 新增 `users` 表与登录态，`translation_attempts.user_id` 允许为空；
2. 登录后前端把当前 `X-Client-Id` 一并提交，后端把该标识下的历史记录
   `UPDATE ... SET user_id = ?` 迁移到账号名下（一次性、幂等）；
3. 迁移完成后 `user_key` 保留为「来源标识」，不再作为查询依据。

---

## 六、API

统一前缀 `/api/v1`，统一响应 `{code, message, data}`，分页结构 `PageData`。

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/practice/overview` | 首页统计 + 最近练习 + 推荐练习 |
| GET | `/practice/questions/taxonomy` | 考试类型 / 来源 / 主题 / 难度 / 年份（含各来源可见数量） |
| GET | `/practice/questions` | 列表，支持 `keyword, exam_type, source_type, exam_year, topic, difficulty, page, page_size` |
| GET | `/practice/questions/{slug}` | 详情：原文、来源、核验与授权说明、我的草稿 |
| POST | `/practice/attempts` | 开始练习（有草稿则复用），body `{question_slug, answer_text?}` |
| PUT | `/practice/attempts/{id}` | 保存草稿，body `{answer_text}` |
| POST | `/practice/attempts/{id}/submit` | 提交，body `{answer_text?}` |
| GET | `/practice/attempts` | 我的练习记录，`status=draft|submitted` |
| GET | `/practice/attempts/{id}` | 单条记录详情（含参考译文，受授权控制） |
| GET | `/practice/private/questions` | 私人材料列表（仅 `internal_only`） |
| GET | `/practice/private/questions/{slug}` | 私人材料详情 |

练习相关接口都要求请求头 `X-Client-Id`（8—64 位 `[A-Za-z0-9_-]`），缺失返回 400。

错误码约定：

| 状态码 | 场景 |
| --- | --- |
| 400 | 缺少或非法的 `X-Client-Id` |
| 404 | 题目不存在 / 未发布 / 未核验；练习记录不存在或不属于当前标识 |
| 409 | 修改已提交的记录、重复提交、提交空内容 |
| 422 | 请求体字段不合法 |

参考译文不会因为「库里存了」就下发给前端：`reference_translation` 只在
`reference_translation_authorized=true` 时返回，否则返回 `null` 并在
`reference_notice` 里说明原因。

---

## 七、前端

| 路由 | 页面 | 说明 |
| --- | --- | --- |
| `/practice` | `PracticeHomeView` | 三个入口（四级真题 / 六级真题 / 原创模拟）、真实统计、最近练习、核验状态、推荐练习 |
| `/practice/questions` | `PracticeListView` | 筛选 + 分页，筛选条件全部写进 URL query |
| `/practice/questions/:slug` | `PracticeQuestionView` | 题目原文、作答区、草稿状态、提交、参考译文 |
| `/practice/attempts` | `AttemptListView` | 全部 / 已提交 / 草稿 + 分页 |
| `/practice/attempts/:id` | `AttemptDetailView` | 我的译文、参考译文、来源说明、继续练习 |

侧栏把原来的「真题练习（即将开放）」替换为可点击的「题库练习 / `/practice`」，
其余未开发菜单仍保持禁用态，不做假跳转。

### 草稿自动保存

1. 输入停止 1.2 秒后自动 `PUT`（首次输入时先 `POST` 建记录）；
2. 没有内容时不创建空草稿，避免刷一次页面多一条垃圾记录；
3. 切换路由前 `onBeforeRouteLeave` 等待保存完成；
4. 关闭 / 刷新页面前用 `fetch(..., {keepalive: true})` 补发一次；
5. 重新进入题目时 `active_attempt` 会把内容和开始时间恢复出来。

参考译文在提交前不渲染（DOM 里也没有），提交后才显示，并注明「译文不唯一」。

---

## 八、数据导入

```bash
cd backend

# 平台原创模拟题（幂等，slug 唯一）
.venv/Scripts/python.exe -m scripts.seed_practice
.venv/Scripts/python.exe -m scripts.seed_practice --force   # 重建（会级联删除其练习记录）

# 真题 / 教材练习：JSON 批量导入
.venv/Scripts/python.exe -m scripts.import_questions --file data/past_exam_import_template.json --dry-run
.venv/Scripts/python.exe -m scripts.import_questions --file my_questions.json
```

`import_questions.py` 的行为：

- 逐条写入 savepoint，某条不合规只回滚这一条，其余继续；
- `--dry-run` 也会走完整校验，避免「试运行通过、正式导入失败」；
- 以 `slug` 与「去空白后的中文原文」双重查重，重复条目跳过；
- **没有任何「自动补年份」的开关**：真题缺年份、缺批次、缺核验依据一律判失败。

模板见 `backend/data/past_exam_import_template.json`，`questions` 数组当前为空，
只保留字段说明与规则清单。

---

## 九、测试

`backend/tests/test_practice.py` 33 个用例，覆盖：

- 待核验真题不进列表、详情 404；已核验真题正常展示年份与批次；
- 模拟题不得携带年份；
- 未授权译文不下发（题目详情与练习记录两条路径）；
- 仅内部使用的题目可见但带声明；
- 写入期拒绝：未核验发布、真题缺年份、已核验无依据、模拟题填年份、未授权发布、核验未通过发布、原文过短；
- 练习记录：创建 / 复用草稿、保存、提交、空内容拒绝、提交后拒改、多次练习不覆盖、跨标识隔离、状态筛选；
- 列表筛选、关键词、分页不重叠、越界页；
- 首页统计来自真实查询、推荐题目均可见。

`pytest` 全量 **79 passed**（文章 20 + 内容校验 11 + 健康检查 4 + 题库练习 31 + 私人材料 13）。
AI 批改相关 27 条测试已随模块删除一并移除。

真题调查的完整过程（访问了哪些站点、为什么一条都没入库）见
`docs/past-exam-research.md`。

---

## 十、关于 SQLite 外键

`app/db/session.py` 在建立连接时执行 `PRAGMA foreign_keys=ON`。

这不是可有可无的优化：SQLite 默认**不执行**外键约束，`ondelete="CASCADE"`
在开发环境形同虚设。第六阶段清理测试数据时实测发现——删掉练习记录后，
它的批改记录仍然留在库里。加上这个 PRAGMA 之后，SQLite 行为与 PostgreSQL 对齐。

---

## 十一、私人材料：`internal_only` 通道

用户提供了一批第三方整理的真题（24 张图文，11 个批次，33 道四级翻译）。
这批材料**既未核验、也不该公开**，但用户本人需要拿它练手，于是新增了一条
独立通道。这一节说明它为什么是独立的、边界在哪里。

### 1. 为什么不能走公开题库

四道闸门（见第三节）里，这批材料只满足「原文有来源说明」一条：

| 维度 | 状态 | 原因 |
| --- | --- | --- |
| 年份批次可核验 | 否 | 只有整理者自标，没有第二份材料可对照。已有反证：新东方在线的「2024年6月真题」发布于 2024-01-24，早于考试 5 个月 |
| 原文可展示授权 | 否 | 整理者对版式与词汇表有权利，对命题方的题目原文没有转授权 |
| 参考译文授权 | 否 | 译文来源不清，按最保守处理 |
| 进公开列表 | 否 | 前三条任一不满足就不能发布 |

所以它不能是「公开题库的一个筛选条件」，只能是另一条路径。

### 2. 隔离是结构性的，不是开关式的

| 层面 | 公开题库 | 私人材料 |
| --- | --- | --- |
| 查询条件 | `public_conditions()`：已发布 + 授权 + 真题已核验 | `private_conditions()`：`authorization_status = internal_only` |
| 列表接口 | `GET /practice/questions` | `GET /practice/private/questions` |
| 详情接口 | `GET /practice/questions/{slug}` | `GET /practice/private/questions/{slug}` |
| 前端路由 | `/practice/questions/:slug` | `/practice/mine/:slug` |
| 首页统计 | 计入 | **不计入**（含「待核验」「仅内部使用」两个健康度指标） |
| 年份筛选 | 作为选项 | 不出现 |

刻意不做成「一个接口 + `scope=private` 参数」：参数化接口只要有一处传错，
未核验未授权的内容就会安静地漏进公开路径——这种错误不会报错。

反过来，`public_conditions()` 一个字没改。已验收的题库行为保持原样。

### 3. 参考译文：不展示，但不影响批改

私人题的 `reference_translation` 在下发前被置为 `null`，`reference_notice`
写明原因。

### 4. 数据落地位置

原文与译文存放在 `backend/data/private/private_exam_materials.json`，
该目录已在 `.gitignore` 里排除。题目原文的著作权属于命题方，不应随代码库传播。

导入脚本 `scripts/import_private_questions.py` 把约束硬编码进去：
任何一条不是 `internal_only`、或试图标成 `verified` / 已发布，脚本直接拒绝。

```bash
cd backend
.venv/Scripts/python.exe -m scripts.import_private_questions \
    --file data/private/private_exam_materials.json --dry-run
```

### 5. 页面上的说明

说明文案由后端下发（`PrivateMaterialNotice`），不是前端硬编码。这段说明
同时承担告知与免责两个作用，必须和数据库里的 `authorization_status` /
`verification_status` 说同一件事；分散到各页面各写一份，迟早有页面写得比
实际授权更宽松。四个要点：来源是谁、为什么不能公开、年份未核验、译文不展示。

### 6. 对应测试

`backend/tests/test_private_materials.py` 13 个用例：
私人题只在私人接口可见、公开列表/详情/统计/年份筛选均不受污染、
未授权译文不下发、私人题可提交、跨标识不可读。

前端由 CDP 实测 52 项，含真实译文全文比对（不是搜「参考译文」四个字，
说明段落里本来就有这四个字，那样测的是文案而不是泄露）。

