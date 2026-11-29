# 409 条文章标注 · 清洗结果报告

> 阶段八交付物。本报告**只读分析** `article_annotations`，未修改、未删除任何原始标注，未将任何标注直接导入词汇库。

## 一、清洗统计

| 指标 | 数值 |
| --- | --- |
| 原始标注总数 | 409 |
| 归一化后重复表达 | 0 组（每条英文表达都唯一，无跨文章重复） |
| 空释义 / 空英文 | 0 条 |

分类结果：

| 分类 | 数量 | 处理建议 |
| --- | --- | --- |
| 单词（word） | 79 | 清洗后可草稿导入词库 |
| 词组（phrase） | 298 | 清洗后可草稿导入词组库 |
| 固定搭配（fixed_expression） | 4 | 归入词组库（phrase_type=fixed_expression） |
| 句型（sentence_pattern） | 28 | **不进词/词组库**，保留在学习中心 |
| 残缺/错误（fragment） | 0 | — |
| 待人工审核（uncertain） | 0 | — |

- 拟导入（word + phrase + fixed_expression）：381 条（去重后 381 个唯一表达）。
- 句型 28 条：27 条 `annotation_type = sentence_pattern` + 1 条词性标注为「关联结构」的条目，属句式/语法结构，不适合作为独立学习条目，保留在学习中心。

## 二、词性归一化映射

现有自由文本词性共 24 种写法，116 条为空。映射表（清洗时用于归一化，**不修改原数据**）：

| 原始写法 | 归一化 | 说明 |
| --- | --- | --- |
| `n.` / `名词` | `n` | 名词 |
| `名词短语` / `名词性短语` | `noun_phrase` | 名词短语 |
| `v.` / `动词` | `v` | 动词 |
| `动词短语` | `verb_phrase` | 动词短语 |
| `adj.` | `adj` | 形容词 |
| `形容词短语` | `adj_phrase` | 形容词短语 |
| `adv.` | `adv` | 副词 |
| `副词短语` | `adv_phrase` | 副词短语 |
| `prep.` | `prep` | 介词 |
| `介词短语` | `prep_phrase` | 介词短语 |
| `固定搭配` / `固定结构` | `fixed_expression` | 固定搭配 |
| `句型` / `连接短语` / `关联结构` | `sentence_pattern` | 句型（不进词库） |
| `分词短语` / `过去分词短语` | `participle_phrase` | 分词短语 |
| `动名词短语` | `gerund_phrase` | 动名词短语 |
| `v.-ing` | `v-ing` | 现在分词 |
| `v.（过去分词）` | `v-ed` | 过去分词 |

映射不上的保持空，停在草稿，不猜测。

## 三、待人工审核清单

### 3.1 句型标注（28 条，不进词汇库，保留学习中心）

以下句型属语法结构而非词汇条目，按设计文档 4.7「完整性判定」不进词/词组库。列在此处供你确认是否有需要单独处理的：

| 标注 id | 词性 | 英文 | 释义 |
| --- | --- | --- | --- |
| 5 | 句型 | not merely days of rest, but | 不仅是……更是……（递进） |
| 8 | 句型 | as the pace of social life has accelerated | 随着……加快（as 引导的时间状语从句） |
| 15 | 句型 | The key to cultural inheritance lies in | ……的关键在于…… |
| 17 | 句型 | Only when ... do they | 只有当……才……（部分倒装） |
| 19 | 句型 | should not stop at ..., but should focus on | 不应……而应…… |
| 21 | 句型 | is both language training and | 既是……也是…… |
| 28 | 句型 | has not only shortened ... but also changed | 不仅……而且…… |
| 31 | 句型 | would be impossible without | 没有……就不可能…… |
| 39 | 句型 | are limited, and ... often faces | 用 and 连接并列分句 |
| 41 | 句型 | is a problem shared by many cities | 过去分词作后置定语 |
| 43 | 句型 | Although ..., it can effectively ease | 虽然……但是…… |
| 121 | 关联结构 | not only ..., but also | 不仅是……而且是…… |
| 216 | — | with taste being the most important | 独立主格 |
| 236 | — | Boiling makes food yin | make + 宾语 + 补语 |
| 255 | — | Whether a family is rich or not | whether...or not 让步 |
| 276 | — | is so well-cooked that | so + adj + that |
| 312 | — | High up on the menu | 表语前置倒装 |
| 324 | — | It is universally acknowledged that | 众所周知 |
| 340 | — | The main difference ... is that | A 与 B 的主要区别 |
| 342 | — | is so named because | 因……而得名 |
| 367 | — | or it will scald the guest | 祈使句 + or + 结果 |
| 372 | — | which is considered polite | 非限制性定语从句 |
| 373 | — | make sure that | 确保 |
| 407 | — | The more ..., the more cheerful | 越……越…… |
| 428 | — | no matter how tense | 无论多么…… |
| 429 | — | occasions where | ……的场合 |
| 447 | — | The appropriate thing to do is to | 合适的做法是…… |

### 3.2 空词性标注（116 条）

116 条标注的 `part_of_speech` 为空。其中 27 条是句型（已在上表），其余多为词组/短语（`english_text` 含空格、有完整释义）。这些不影响作为学习条目的完整性，导入时词性留空即可，但词性需在后续审核时补全。

### 3.3 无「残缺/错误」条目

409 条标注全部有非空英文与释义，未发现明显拼写错误或碎片式标注。设计文档 4.7 的「拼写校验」在本批数据上未触发（需人工抽检英文拼写，脚本只做了完整性判定，未做词典级拼写比对）。

## 四、与词汇导入的关系

- 本报告**不产生任何数据库写入**。409 条标注保持原样。
- 第一批 50 个原创教学词汇（见 `vocabulary-review-50.md`）与这 409 条标注**相互独立**，前者是原创内容，后者是待清洗的历史标注。
- 409 条标注 → 词汇库的正式转换留待后续（需你确认清洗结果后另行导入，届时用 `evidence_annotation_id` 保留原文/句子/字符位置追溯）。
