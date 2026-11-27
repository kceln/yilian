"""教材配套素材 · 第 7 章 Traditional Festivals（传统节日）。

转录说明
--------
正文取自 ``F:\\中国文化概况`` 下两份 PDF 的逐页对照：

* 英文：``中国文化概况批注版 英汉对照版.pdf``（扫描件，OCR 识别后人工校订）
* 中文：``《中国文化概况》双语版（精读+译文本）.pdf``（文字层，已做 NFKC 规范化）

两册页数一一对应，段落顺序一致。OCR 常见的「词间空格丢失」「行间红色注释混入正文」
「页眉窜行」等问题已逐句修正；原书个别的译文笔误（如把「元宵」写成「元宵或粽子」）
按上下文做了订正。标注取自原书页面的红色行间注释，释义与例句为平台补充。

本文件收录第 7 章前四个节日：春节（传说 / 年俗）、元宵、清明、端午。
中秋、重阳与少数民族节日因原书第 159—162 页缺页，待补图后另起一篇。
"""

from __future__ import annotations

from app.models.article import (
    AnnotationType,
    ArticleCategory,
    ArticleLevel,
    ContentSourceType,
)

TEXTBOOK_LABEL = "转录自教材《中国文化概况》（批注版·英汉对照）第 7 章，教材配套素材，非历年真题"


ARTICLE_SPRING_LEGEND = {
    "slug": "textbook-ch07-spring-legend",
    "title": "春节传说：年兽与过年",
    "subtitle": "《中国文化概况》第 7 章 · 主要传统节日（一）",
    "summary": (
        "为什么过年要贴红纸、放鞭炮、守岁到深夜？本篇用一则完整的年兽传说串起春节习俗的由来，"
        "适合练习叙事类文本的时态转换，以及 flee / devour / calamity 等描写性词汇。"
    ),
    "category": ArticleCategory.TRADITIONAL_CULTURE,
    "level": ArticleLevel.CET4_ADVANCED,
    "estimated_minutes": 14,
    "source_type": ContentSourceType.TEXTBOOK,
    "source_label": TEXTBOOK_LABEL,
    "sentences": [
        {
            "paragraph": 0,
            "zh": "中国的主要传统节日包括春节、元宵节、清明节、端午节、七夕节、中秋节和重阳节。",
            "en": (
                "China's major traditional festivals include the Spring Festival, the Lantern "
                "Festival, the Qingming Festival (or Clear and Bright Day), the Dragon Boat "
                "Festival, the Double Seventh Festival, the Mid-Autumn Festival and the Double "
                "Ninth Festival."
            ),
            "explanation": (
                "节日名称在英文里一律大写首字母，且多数带定冠词 the；"
                "「七夕」「重阳」这类按日期命名的节日，英文用序数词直译（Double Seventh / Double Ninth），"
                "这是四六级翻译里最容易被扣分的专名。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "the Double Seventh Festival",
                    "zh": "七夕节",
                    "pos": "n.",
                    "meaning": "七夕节（农历七月初七，又称中国情人节）",
                    "explanation": "按「双七」直译，与 Valentine's Day 区分；正式文本不用 Chinese Valentine's Day。",
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "the Double Ninth Festival",
                    "zh": "重阳节",
                    "pos": "n.",
                    "meaning": "重阳节（农历九月初九）",
                    "explanation": "「重九」即九月初九，英文按 Double Ninth 直译；注意不要写成 Chongyang Festival 之外的自造译名。",
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": "春节，也被称为中国新年，是中国最重要的节日，在农历正月的第一天。家庭成员聚在一起，就像西方人在圣诞节那样。",
            "en": (
                "The Spring Festival, also called the Chinese New Year, is China's most "
                "important festival that falls on the first day of the first lunar month each "
                "year. Family members gather just as westerners do on Christmas."
            ),
            "explanation": (
                "「在农历正月的第一天」如果直译成 on the first day of the first lunar month 是名词短语，"
                "不能单独作谓语，必须靠 falls on 这样的动词兜住；"
                "「就像……那样」用 just as … do 结构，避免中式英语的 like westerners do 混用。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "falls on the first day of the first lunar month",
                    "zh": "在农历正月的第一天",
                    "pos": "动词短语",
                    "meaning": "恰逢（某日），（日期）落在……",
                    "explanation": (
                        "日期作主语时，「是某天」常用 fall on；圣诞节、纪念日等固定日期都用这个词，"
                        "比 is on 更书面。"
                    ),
                    "example_en": "The Mid-Autumn Festival falls on the 15th day of the eighth lunar month.",
                    "example_zh": "中秋节在农历八月十五。",
                }
            ],
        },
        {
            "paragraph": 2,
            "zh": (
                "春节活动从农历十二月初开始，一直持续到第二年的农历正月中旬。其中，最重要的日子是除夕"
                "和接下来的三天。中国政府现在规定人们在中国新年有七天假期。"
            ),
            "en": (
                "The Spring Festival activities start in the early days of the 12th lunar month "
                "and continue till the middle of the first lunar month of the next year. Of them, "
                "the most important days are Spring Festival Eve and the next three days. The "
                "Chinese government now stipulates that people have seven days off for the "
                "Chinese New Year."
            ),
            "explanation": (
                "「规定」在法规、制度语境用 stipulate，比 rule / require 更贴合政策文本；"
                "「放假七天」是 have seven days off，不说 have seven days holiday（英式）或 rest seven days。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "stipulates",
                    "zh": "规定",
                    "pos": "v.",
                    "meaning": "（法规、条例）明文规定",
                    "explanation": "stipulate 的主语通常是法律、合同、条款，用来译「规定」最准确。",
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "seven days off",
                    "zh": "七天假期",
                    "pos": "名词短语",
                    "meaning": "七天假，休假七天",
                    "explanation": "have + 时间段 + off 表示「休某段假」，如 have three days off。",
                },
            ],
        },
        {
            "paragraph": 3,
            "zh": (
                "关于年的起源有很多传说。根据最著名的传说之一，在古代中国有一个名叫“年”的怪物，非常凶猛。"
                "年兽常年生活在海底深处，只有在新年前夜才爬上海岸，吃掉家畜和人。"
            ),
            "en": (
                "There are many legends about the origin of nian. According to one of the most "
                "famous legends, in ancient China there lived a monster named nian who was very "
                "ferocious. Nian lived deep at the bottom of the sea all the year round and "
                "climbed up to the shore only on New Year's Eve to devour domestic animals and "
                "people."
            ),
            "explanation": (
                "「有一个名叫……的怪物」用 there lived a monster named …，there be 句型的变体，"
                "叙事开头很有画面感；「只有……才」用 only on … 前置，把条件收紧。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "ferocious",
                    "zh": "凶猛",
                    "pos": "adj.",
                    "meaning": "凶猛的，残暴的",
                    "explanation": "常形容野兽、风暴、攻势，语气比 fierce 更重，适合描写怪兽。",
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "devour",
                    "zh": "吃掉",
                    "pos": "v.",
                    "meaning": "吞食，狼吞虎咽地吃",
                    "explanation": "devour 强调「吞食、吞噬」，比 eat 更有画面感，用于猛兽吃人正合适。",
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "all the year round",
                    "zh": "常年",
                    "pos": "副词短语",
                    "meaning": "一年到头，常年",
                    "explanation": "固定搭配，注意 year round 不加 s；同义表达 throughout the year。",
                },
            ],
        },
        {
            "paragraph": 4,
            "zh": "因此，在每一个除夕，所有村庄的人们都会带着老人和年轻人逃到偏远的山区，以避免年造成的灾难。",
            "en": (
                "So on the day of every New Year's Eve, people from all villages would flee, "
                "bringing along the old and the young, to the remote mountains so as to avoid the "
                "calamity caused by nian."
            ),
            "explanation": (
                "「带着老小」用 bringing along 的伴随状语，比 and bring 更能体现「一边逃一边带」的同时性；"
                "「以避免」用 so as to avoid，正式且简洁。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "flee",
                    "zh": "逃",
                    "pos": "v.",
                    "meaning": "逃离，逃走（过去式 fled）",
                    "explanation": "flee 既可及物（flee the village）也可不及物（flee to the mountains），不规则动词。",
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "calamity",
                    "zh": "灾难",
                    "pos": "n.",
                    "meaning": "灾难，灾祸",
                    "explanation": "比 disaster 更书面，多指天灾、大祸，常见于历史与文学叙述。",
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "bringing along the old and the young",
                    "zh": "带着老人和年轻人",
                    "pos": "分词短语",
                    "meaning": "扶老携幼",
                    "explanation": "「扶老携幼」可用 bring along the old and the young，也可译作 with the old and the young in tow。",
                },
            ],
        },
        {
            "paragraph": 5,
            "zh": (
                "一个除夕夜，桃花村的村民们像往常一样逃跑，这时来了一个老乞丐。他手里拿着一根棍子，"
                "胳膊上挂着一个袋子，眼睛像星星一样闪闪发光，优雅的胡须像银一样白。"
            ),
            "en": (
                "One New Year's Eve, villagers of the Peach Blossom Village took flight as usual "
                "when there came an old beggar. With a stick in his hand and a bag hanging upon his "
                "arm, he had eyes twinkling like stars and graceful beard as white as silver."
            ),
            "explanation": (
                "「像往常一样」as usual 后置；「来了一个老乞丐」用 there came 倒装，"
                "把新出现的人推到句末，符合英语「先已知后未知」的信息顺序。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "took flight",
                    "zh": "逃跑",
                    "pos": "动词短语",
                    "meaning": "逃走，逃跑（take flight）",
                    "explanation": "take flight 是「逃跑」的书面说法，也可指「起飞」，比 run away 更文学化。",
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "twinkling",
                    "zh": "闪闪发光",
                    "pos": "v.-ing",
                    "meaning": "闪烁，闪闪发亮",
                    "explanation": "twinkle 多形容星光、眼睛的光；此处作 eyes 的后置定语。",
                },
            ],
        },
        {
            "paragraph": 6,
            "zh": (
                "住在村子东头的一位奶奶给了老人一些食物，并劝他逃到山里去躲避怪物年。但是老人轻抚着他的胡子，"
                "笑着说：“如果你允许我在你家过夜，我一定会赶走怪兽年。”奶奶继续劝他逃走。但他只是笑了笑，"
                "没有回答。于是奶奶忍不住离开了家，逃到了山上。"
            ),
            "en": (
                "A grandmother living at the east end of the village gave the old man some food and "
                "advised him to flee to the mountains to avoid the monster nian. But the old man "
                "stroked his beard and said with a smile, \"If you allow me to stay at your home for "
                "the night, I'm sure to drive away the monster nian.\" The grandmother went on to "
                "persuade him to take flight. But he only smiled without reply. Thereupon the "
                "grandmother could not help but leave her home and flee to the mountains."
            ),
            "explanation": (
                "直接引语里的条件句用一般现在时表将来（If you allow me … I'm sure to …），"
                "这是英语条件句的基本规则；叙述部分则统一用过去时，两者界限要清楚。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "stroked",
                    "zh": "轻抚",
                    "pos": "v.",
                    "meaning": "轻抚，抚摸",
                    "explanation": "stroke 作动词读 /strəʊk/，指用手轻轻抚摸；与名词「中风」同形不同义。",
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "could not help but",
                    "zh": "忍不住",
                    "pos": "固定结构",
                    "meaning": "忍不住，不禁",
                    "explanation": "could not help but + 动词原形；也可用 could not help doing，但两者不能混搭。",
                },
            ],
        },
        {
            "paragraph": 7,
            "zh": (
                "午夜时分，怪兽“年”冲到村庄里，发现气氛与前几年大不相同。村东尽头的奶奶家灯火通明，"
                "门上贴着鲜红的纸。怪物大为震惊，发出一声奇怪的大声叫喊，愤怒地盯着房子看了一会儿。"
                "然后狂怒地嚎叫着，他正要扑向房子。当他走到门口时，突然传来砰砰的爆炸声。"
                "怪物浑身发抖，不敢再往前迈一步。"
            ),
            "en": (
                "Around midnight the monster nian rushed into the village. He found the atmosphere "
                "was quite different from that of the previous years. The house of the grandmother "
                "at the east end of the village was brilliantly illuminated, with bright red paper "
                "stuck on the doors. Greatly shocked, the monster gave a strange loud cry and stared "
                "angrily at the house for a moment. And then howling furiously, he was about to make "
                "a pounce on it. As he approached the door, there came all of a sudden the exploding "
                "sounds of bang-bong. Trembling all over, the monster dared not make a step forwards."
            ),
            "explanation": (
                "这一段的难点是「动作连缀」：汉语用逗号一路铺下去，英语靠分词短语（Greatly shocked / "
                "howling furiously / Trembling all over）把次要动作挂在主句上，句子才不会散。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "brilliantly illuminated",
                    "zh": "灯火通明",
                    "pos": "形容词短语",
                    "meaning": "灯火通明，被照得通亮",
                    "explanation": "「灯火通明」用 be brilliantly illuminated 或 be ablaze with lights，比 bright 更书面。",
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "was about to make a pounce",
                    "zh": "正要扑向",
                    "pos": "动词短语",
                    "meaning": "正要猛扑上去",
                    "explanation": "be about to do 表示「正要」，与 make a pounce on 搭配，动作感强。",
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "Trembling all over",
                    "zh": "浑身发抖",
                    "pos": "分词短语",
                    "meaning": "全身发抖",
                    "explanation": "现在分词作状语表伴随状态；all over 意为「全身」，也可用 shaking from head to foot。",
                },
            ],
        },
        {
            "paragraph": 8,
            "zh": (
                "原来，红色、火焰和爆炸声是年最害怕的。当奶奶家的门被推开，一个穿红袍子的老人忽然在院子里"
                "大笑起来，怪兽年吓得魂飞魄散，仓皇而逃。"
            ),
            "en": (
                "It turned out that the red colour, flame and exploding were what nian feared the "
                "most. And when the door of the grandmother's house was thrown open and an old man "
                "in a red robe burst out laughing in the courtyard, the monster nian was scared out "
                "of his wits and fled away."
            ),
            "explanation": (
                "「原来……」是叙述中的恍然大悟，英语用 It turned out that … 承接，"
                "不能用 I see that；「吓得魂飞魄散」意译为 be scared out of one's wits，保留口语感。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "It turned out that",
                    "zh": "原来",
                    "pos": "句型",
                    "meaning": "原来是，结果表明",
                    "explanation": "turn out 表「结果发现」，用于揭开前文的悬念，是叙事文常用的过渡。",
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "scared out of his wits",
                    "zh": "魂飞魄散",
                    "pos": "固定搭配",
                    "meaning": "吓得魂飞魄散，惊恐万分",
                    "explanation": "be scared/frightened out of one's wits 是固定习语，wits 恒用复数。",
                },
            ],
        },
        {
            "paragraph": 9,
            "zh": (
                "第二天是农历正月初一。当人们从藏身处回来，发现一切都安然无恙，他们很惊讶。"
                "奶奶突然意识到发生了什么，她把老乞丐的诺言告诉了村民们。"
            ),
            "en": (
                "The next day was the first day of the first lunar month. When people came back from "
                "their hideouts and found everything safe and sound, they were quite surprised. The "
                "grandmother suddenly realised what had happened and told the villagers about the old "
                "beggar's promise."
            ),
            "explanation": (
                "「安然无恙」的固定说法是 safe and sound；「意识到发生了什么」用 realised what had "
                "happened，宾语从句用过去完成时，因为「发生」在「意识到」之前。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "safe and sound",
                    "zh": "安然无恙",
                    "pos": "固定搭配",
                    "meaning": "安然无恙，平安无事",
                    "explanation": "英文押头韵的固定短语，只能整体记忆，不能改成 safe and well。",
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "hideouts",
                    "zh": "藏身处",
                    "pos": "n.",
                    "meaning": "藏身处，躲藏的地方",
                    "explanation": "hideout 多指躲避追捕的藏身点，此处指村民避难的山里。",
                },
            ],
        },
        {
            "paragraph": 10,
            "zh": (
                "为了庆祝吉兆的到来，村民们穿上新衣、戴上新帽，陆续到亲朋好友那里，向他们致以问候和祝贺。"
                "这件事很快传到周围的村庄，人们都学会了赶走怪兽年的方法。"
            ),
            "en": (
                "To celebrate the arrival of the auspiciousness, the villagers put on their new "
                "clothes and hats and went one after another to their relatives and friends to send "
                "their regards and congratulations. This was soon spread to the surrounding "
                "villages, and people all got to know the way to drive away the monster nian."
            ),
            "explanation": (
                "「陆续」用 one after another 作方式状语，放在动词后；"
                "「致以问候」是 send one's regards，比 say hello 正式，书信结尾的 give my regards to 同源。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "auspiciousness",
                    "zh": "吉兆",
                    "pos": "n.",
                    "meaning": "吉祥，吉兆",
                    "explanation": "auspicious 是「吉利的」，其名词 auspiciousness 较生僻；口语常说 a good omen。",
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "one after another",
                    "zh": "陆续",
                    "pos": "副词短语",
                    "meaning": "一个接一个地，陆续",
                    "explanation": "强调「先后相继」，与 one by one（逐个）略有差别：前者重时间，后者重次序。",
                },
            ],
        },
    ],
}


ARTICLE_SPRING_CUSTOMS = {
    "slug": "textbook-ch07-spring-customs",
    "title": "春节年俗：从腊八到压岁钱",
    "subtitle": "《中国文化概况》第 7 章 · 主要传统节日（二）",
    "summary": (
        "腊八粥、小年祭灶、扫尘、剪纸春联、年夜饭、守岁、压岁钱——春节的每一道程序都有说法。"
        "本篇是「民俗流程」类翻译的典型样本，重点练动词搭配与文化负载词的固定译法。"
    ),
    "category": ArticleCategory.TRADITIONAL_CULTURE,
    "level": ArticleLevel.CET4_ADVANCED,
    "estimated_minutes": 13,
    "source_type": ContentSourceType.TEXTBOOK,
    "source_label": TEXTBOOK_LABEL,
    "sentences": [
        {
            "paragraph": 0,
            "zh": (
                "从那时起，每年除夕，家家户户都在门上贴写有红纸的春联，放鞭炮，把房子照得通亮，"
                "熬到深夜。在农历正月初一的清晨，他们走亲访友，送上问候与祝福。这些习俗广泛流传，代代相传。"
            ),
            "en": (
                "From then on, on each New Year's Eve, each family sticks on their doors Spring "
                "Festival couplets written on red paper, sets off firecrackers, keeps their houses "
                "brilliantly illuminated and stays up late into the night. Early in the morning of "
                "the first day of the first lunar month they go to their relatives and friends to "
                "send their regards and congratulations. These customs are spreading far and wide "
                "and kept for generations."
            ),
            "explanation": (
                "一句话连缀四个动作，英语用并列谓语（sticks / sets off / keeps / stays up）平铺，"
                "每个动词都是第三人称单数；「代代相传」用 kept for generations，与前面的 are spreading 并列。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "sets off firecrackers",
                    "zh": "放鞭炮",
                    "pos": "动词短语",
                    "meaning": "放鞭炮，燃放爆竹",
                    "explanation": "「放鞭炮」固定用 set off / let off firecrackers，不用 play 或 fire。",
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "stays up late into the night",
                    "zh": "熬到深夜",
                    "pos": "动词短语",
                    "meaning": "熬夜到深夜",
                    "explanation": "stay up late 是「熬夜」的通用说法；守岁可用 stay up to see the new year in。",
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "for generations",
                    "zh": "代代相传",
                    "pos": "介词短语",
                    "meaning": "世代相传",
                    "explanation": "「代代相传」可译 be passed down from generation to generation，简作 for generations。",
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": "腊月初八，许多家庭会做腊八粥，一种用糯米、小米、薏米、枣、莲子、葡萄干、豆类、花生仁等做成的美味的粥。",
            "en": (
                "On the 8th day of the 12th lunar month, many families make laba porridge, a "
                "delicious kind of porridge made with glutinous rice, millet, seeds of Job's tears, "
                "dates, lotus seeds, raisins, beans, peanut kernels, etc."
            ),
            "explanation": (
                "汉语「A，一种用……做成的粥」是同位语结构，英语用 a delicious kind of porridge made "
                "with … 承接；「薏米」的规范译法是 seeds of Job's tears，不是 barley。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "laba porridge",
                    "zh": "腊八粥",
                    "pos": "n.",
                    "meaning": "腊八粥（腊月初八食用的杂粮粥）",
                    "explanation": "「腊八」音译为 laba，与 laba rice porridge 通用；不要意译成 December Eighth porridge。",
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "glutinous rice",
                    "zh": "糯米",
                    "pos": "n.",
                    "meaning": "糯米",
                    "explanation": "glutinous 意为「黏的」，专用于糯米；sticky rice 是口语说法。",
                },
            ],
        },
        {
            "paragraph": 2,
            "zh": "农历腊月二十三叫“小年”。祭品要献给灶神。但现在，大多数家庭做美味的食物为了自我享受。",
            "en": (
                "The 23rd day of the 12th lunar month is called Preliminary Eve. Sacrifices are "
                "offered to the Kitchen God. But nowadays, most families make delicious food to "
                "enjoy themselves."
            ),
            "explanation": (
                "「小年」的教材译法是 Preliminary Eve（小年夜），也有译作 Minor New Year；"
                "「祭品献给灶神」用被动 Sacrifices are offered to the Kitchen God，主语是祭品而不是人。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "Preliminary Eve",
                    "zh": "小年",
                    "pos": "n.",
                    "meaning": "小年（腊月二十三／二十四）",
                    "explanation": "preliminary 意为「预备的」，与除夕 Spring Festival Eve 形成对应；也可译 Minor New Year。",
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "the Kitchen God",
                    "zh": "灶神",
                    "pos": "n.",
                    "meaning": "灶神，灶王爷",
                    "explanation": "「灶王爷」的通行译法是 the Kitchen God，首字母大写视作专名。",
                },
            ],
        },
        {
            "paragraph": 3,
            "zh": "在新年到来之前，人们把家里屋外彻底打扫干净，还包括衣服、床品和所有器具。",
            "en": (
                "Before the New Year comes, people completely clean the indoors and outdoors of "
                "their homes as well as their clothes, bedclothes and all their utensils."
            ),
            "explanation": (
                "「家里屋外」用 the indoors and outdoors of their homes，英语习惯用 indoors / outdoors 的名词化形式；"
                "「以及」用 as well as，注意它后面的成分不影响谓语数。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "utensils",
                    "zh": "器具",
                    "pos": "n.",
                    "meaning": "器具，用具（尤指厨房用具）",
                    "explanation": "utensil 多指厨房、家务用的小工具，如 cooking utensils；比 tool 更具体。",
                }
            ],
        },
        {
            "paragraph": 4,
            "zh": "装饰是庆祝中国新年的一个重要特征。传统的中国剪纸被贴在窗户上作为装饰。剪纸用的纸通常是红色的。",
            "en": (
                "Decorations are an important feature of the celebration for the Chinese New Year. "
                "The traditional Chinese paper-cuts are pasted on windows for decoration. The paper "
                "used for paper-cuts is usually of red colour."
            ),
            "explanation": (
                "「是红色的」用 be of red colour，of + 名词表属性，比 is red 更书面；"
                "paper-cuts 是「剪纸」的固定译法，连字符不可省。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "Chinese paper-cuts",
                    "zh": "中国剪纸",
                    "pos": "n.",
                    "meaning": "剪纸（工艺品）",
                    "explanation": "「剪纸」固定译 paper-cuts／paper cutting，前者指成品，后者指技艺。",
                }
            ],
        },
        {
            "paragraph": 5,
            "zh": (
                "中国家庭也用墨香书写的诗意对联装饰大门，表达生活焕新与春回大地的感受。除了在大门两侧和上方"
                "贴对联，人们还常挂“春”“财”“福”等汉字的书法。有些人甚至把字倒着贴，因为在汉语中“倒”与“到”"
                "同音，寓意春天、财富或福气已经到来。"
            ),
            "en": (
                "Chinese families also decorate their front doors with poetic couplets of calligraphy "
                "written with fragrant ink, expressing the feeling of life's renewal and the return "
                "of spring. In addition to pasting couplets on both sides and above the main door, it "
                "is also common to hang calligraphic writing of the Chinese characters for "
                "\"spring\", \"wealth\" and \"blessing\". Some people even invert the drawings of the "
                "characters since the Chinese for \"inverted\" is a homonym in Chinese for "
                "\"arrive\", thus signifying that spring, wealth or blessing has arrived."
            ),
            "explanation": (
                "「倒着贴」的「倒」是双关，英语只能解释不能直译：invert the drawings … since the "
                "Chinese for \"inverted\" is a homonym for \"arrive\"。这类文化双关是翻译题的高频失分点，"
                "处理原则是先译动作、再补一句解释。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "poetic couplets of calligraphy",
                    "zh": "诗意对联",
                    "pos": "名词短语",
                    "meaning": "书法对联，春联",
                    "explanation": "「对联」译 couplets，春联是 Spring Festival couplets，强调书写形式时加 of calligraphy。",
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "homonym",
                    "zh": "同音",
                    "pos": "n.",
                    "meaning": "同音异义词",
                    "explanation": "homonym 指发音或拼写相同而意义不同的词，「谐音」类文化现象常用它解释。",
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "even invert the drawings",
                    "zh": "甚至把字倒着贴",
                    "pos": "v.",
                    "meaning": "倒置，颠倒",
                    "explanation": "invert 是「上下颠倒」，与 reverse（顺序颠倒）不同；此处指把「福」字倒贴。",
                },
            ],
        },
        {
            "paragraph": 6,
            "zh": (
                "在除夕夜，家家户户灯火通明，家宴丰盛。鸡肉、鱼和豆腐等菜肴必须包括在内，因为在汉语中，"
                "它们的发音分别是“ji”“yu”和“doufu”，与表示“吉祥、富足、多福”的汉字发音相同。在中国南方，"
                "人们吃年糕（由糯米粉制成）。年糕的意思是“越升越高，一年更比一年高”。在中国北方，人们吃饺子，"
                "因为他们认为饺子意味着“辞旧迎新”。饺子的形状让人联想到古代的金元宝。人们吃饺子，祈愿财富与珍宝。"
            ),
            "en": (
                "Houses are brightly lit and a sumptuous family dinner is served on the Spring "
                "Festival Eve. Dishes such as chicken, fish and tofu must be included, for in Chinese, "
                "their pronunciations, respectively ji, yu and doufu, are the same as those of the "
                "Chinese characters which mean \"auspicious, abundant and blessed\". In southern "
                "China, people eat niangao (New Year cake made of glutinous rice flour). Niangao "
                "means \"higher and higher, one year after another\". In northern China, people eat "
                "jiaozi, because they think jiaozi means \"farewell to the old and ushering in the "
                "new\". The shape of the dumpling is reminiscent of gold nuggets from ancient times. "
                "People eating them wish for money and treasure."
            ),
            "explanation": (
                "这一段是「谐音文化」最密集的地方：鸡（ji）—吉、鱼（yu）—余、豆腐（doufu）—多福、"
                "年糕—年高、饺子—交子。英语无法保留谐音，只能先用 respectively 列出读音，再补出对应的吉祥义。"
                "「让人联想到」用 be reminiscent of，是这类文化解释句的常用动词。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "sumptuous",
                    "zh": "丰盛",
                    "pos": "adj.",
                    "meaning": "丰盛的，奢华的",
                    "explanation": "sumptuous 专形容宴席、装潢的丰盛华美，比 rich 更高级。",
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "is reminiscent of",
                    "zh": "让人联想到",
                    "pos": "形容词短语",
                    "meaning": "使人联想到，令人想起",
                    "explanation": "be reminiscent of 比 remind people of 更书面，适合文化说明文。",
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "gold nuggets",
                    "zh": "金元宝",
                    "pos": "名词短语",
                    "meaning": "金块，金元宝",
                    "explanation": "nugget 指天然金块；「元宝」无对应物，教材用 gold nuggets 意译。",
                },
            ],
        },
        {
            "paragraph": 7,
            "zh": (
                "除夕晚餐后，全家人通常聚在一起聊天、看电视。近年来，春节联欢晚会是国内外中国人必不可少的娱乐。"
                "按照习俗，每家每户都会在午夜燃放烟花，驱除邪灵，迎接新年。"
            ),
            "en": (
                "After dinner on the New Year's Eve, the whole family usually get together, chatting "
                "and watching TV. In recent years, the Spring Festival Gala is an essential "
                "entertainment for the Chinese both at home and abroad. According to customs, each "
                "family lights fireworks at midnight to drive away evil spirits and to see the New "
                "Year in."
            ),
            "explanation": (
                "「迎接新年」不要译成 welcome the new year 之外的生造说法，英语有现成短语 see the New Year in；"
                "「国内外」用 both at home and abroad，位置放在名词后。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "the Spring Festival Gala",
                    "zh": "春节联欢晚会",
                    "pos": "n.",
                    "meaning": "春节联欢晚会（央视春晚）",
                    "explanation": "gala 指盛大的庆典演出；「春晚」的通用译名是 the Spring Festival Gala。",
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "see the New Year in",
                    "zh": "迎接新年",
                    "pos": "动词短语",
                    "meaning": "辞旧迎新，迎接新年到来",
                    "explanation": "see sth in 意为「迎接……的到来」，与 see in the New Year 同义，是英语母语表达。",
                },
            ],
        },
        {
            "paragraph": 8,
            "zh": (
                "大年初一醒来后，每个人都盛装打扮。他们首先向父母拜年。然后每个孩子都会得到用红纸包着的钱"
                "作为新年礼物。这些钱被称为“压岁钱”，被认为可以保佑孩子们在新的一年里健康成长。"
            ),
            "en": (
                "After waking up on New Year's Day, everybody dresses up. They first extend greetings "
                "to their parents. Then each child will get money as a New Year gift, wrapped up in "
                "red paper. The money is called \"lucky money for the Spring Festival\", which is "
                "believed to guarantee children's healthy growth in the new year."
            ),
            "explanation": (
                "「拜年」用 extend greetings to，比 say happy new year 更正式；"
                "「压岁钱」教材直译为 lucky money for the Spring Festival，日常也可说 red envelope money（红包）。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "dresses up",
                    "zh": "盛装打扮",
                    "pos": "动词短语",
                    "meaning": "盛装打扮，精心穿着",
                    "explanation": "dress up 指穿上正式或节日的服装，与 wear 的中性描述不同。",
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "lucky money for the Spring Festival",
                    "zh": "压岁钱",
                    "pos": "名词短语",
                    "meaning": "压岁钱",
                    "explanation": "「压岁钱」的常见译法还有 red envelope / red packet，指装在红包里的钱。",
                },
            ],
        },
        {
            "paragraph": 9,
            "zh": (
                "放鞭炮曾经是春节最典型的习俗，因为人们相信这种声音可以驱邪。然而现在，由于政府考虑到安全和"
                "污染因素，这种活动在大城市被完全或部分禁止。作为替代，一些人买有鞭炮声的磁带听，"
                "一些人弄破小气球来获得声音，另一些人买鞭炮工艺品挂在客厅里。"
            ),
            "en": (
                "Burning firecrackers was once the most typical custom on the Spring Festival "
                "because people believed that the sound could help drive away evil spirits. However, "
                "nowadays, this activity is completely or partially forbidden in big cities once the "
                "government took security and pollution factors into consideration. As a "
                "replacement, some buy tapes with firecracker sounds to listen to, some break little "
                "balloons to get the sound, others buy firecracker handicrafts to hang in the living "
                "room."
            ),
            "explanation": (
                "「一些人……一些人……另一些人……」用 some … some … others …，英语不重复 some 三次会显得单调，"
                "但正式说明文里这种排比是可接受的；「考虑到」用 take … into consideration。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "drive away evil spirits",
                    "zh": "驱邪",
                    "pos": "动词短语",
                    "meaning": "驱邪，赶走邪灵",
                    "explanation": "「驱邪」固定译 drive away evil spirits，evil spirits 恒用复数。",
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "forbidden",
                    "zh": "禁止",
                    "pos": "v.（过去分词）",
                    "meaning": "被禁止的",
                    "explanation": "forbid 的过去分词 forbidden 常作形容词；be forbidden 表「被禁止」，比 not allowed 正式。",
                },
            ],
        },
    ],
}


ARTICLE_LANTERN_QINGMING = {
    "slug": "textbook-ch07-lantern-qingming",
    "title": "元宵与清明：灯火与追思",
    "subtitle": "《中国文化概况》第 7 章 · 主要传统节日（三）",
    "summary": (
        "正月十五的灯与汤圆，四月清明的墓与柳。两个节日一个热闹、一个肃穆，正好对照练习"
        "「庆祝类」与「纪念类」两套完全不同的动词与语气。"
    ),
    "category": ArticleCategory.TRADITIONAL_CULTURE,
    "level": ArticleLevel.CET4_ADVANCED,
    "estimated_minutes": 13,
    "source_type": ContentSourceType.TEXTBOOK,
    "source_label": TEXTBOOK_LABEL,
    "sentences": [
        {
            "paragraph": 0,
            "zh": (
                "元宵节在农历正月十五，与春节密切相关。它标志着新年庆祝活动的结束，之后人们回归正常的生活。"
                "元宵节最引人注目的活动是盛大的花灯展览。在寒冷地区，特别是中国东北，人们总喜欢制作冰灯。"
            ),
            "en": (
                "The Lantern Festival, celebrated on the 15th day of the first lunar month, is "
                "closely related to the Spring Festival. It marks the end of the New Year "
                "celebrations, following which people return to their normal routines. The most "
                "prominent activity of the Lantern Festival is the grand display of beautiful "
                "lanterns. In cold areas, especially the northeastern part of China, people always "
                "enjoy making ice lanterns."
            ),
            "explanation": (
                "「之后人们回归正常生活」用 following which 引导的非限制性定语从句，which 指代前面整件事，"
                "这是书面语把两句合成一句的常用手段。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "The Lantern Festival, celebrated on the 15th day",
                    "zh": "元宵节在农历正月十五",
                    "pos": "n.",
                    "meaning": "元宵节（农历正月十五）",
                    "explanation": "「元宵节」固定译 the Lantern Festival，不译 Yuanxiao Festival（除非特指汤圆）。",
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "ice lanterns",
                    "zh": "冰灯",
                    "pos": "n.",
                    "meaning": "冰灯",
                    "explanation": "冰灯是东北特有的民俗景观，译 ice lanterns，哈尔滨冰雪节即 Harbin Ice and Snow Festival。",
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": (
                "各种形状和大小的灯笼挂在街上，吸引了无数游客。兴奋的孩子们举着灯笼沿街漫步。"
                "猜贴在灯笼上的灯谜是唐宋时期流传下来的元宵节传统。猜出谜语的游客可以获得奖品。"
            ),
            "en": (
                "Lanterns of various shapes and sizes are hung in the streets, attracting countless "
                "visitors. Excited children hold lanterns as they stroll along the streets. Guessing "
                "riddles pasted onto lanterns is a Lantern Festival tradition from the Tang and Song "
                "dynasties. Visitors who solve a riddle may get prizes."
            ),
            "explanation": (
                "「吸引了无数游客」用现在分词 attracting 作结果状语，比 and attract 更紧凑；"
                "「猜灯谜」的动名词短语直接作主语，谓语用单数 is。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "stroll",
                    "zh": "漫步",
                    "pos": "v.",
                    "meaning": "漫步，闲逛",
                    "explanation": "stroll 指悠闲地散步，比 walk 更有闲适意味，适合描写节庆场景。",
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "riddles",
                    "zh": "灯谜",
                    "pos": "n.",
                    "meaning": "谜语；灯谜（lantern riddles）",
                    "explanation": "「灯谜」完整说法是 lantern riddles，riddle 本身即「谜语」。",
                },
            ],
        },
        {
            "paragraph": 2,
            "zh": (
                "习俗要求在这一天吃元宵（也叫汤圆）。这就是为什么元宵节也可以被称为“元宵节”。汤圆是用糯米粉"
                "做成的小圆球，馅料有芝麻、豆沙、枣泥、核桃肉、干果或糖和食用油。汤圆可以煮、炸或蒸。"
                "它们尝起来又甜又好吃。此外，汤圆在汉语中的发音与“团圆”相似，意思是团聚。"
                "所以人们吃汤圆来表示家庭的团结、和睦与幸福。"
            ),
            "en": (
                "Custom demands the eating of yuanxiao (also called tangyuan) on this day. Tangyuan "
                "are small dumpling balls made of glutinous rice flour with sesame, bean paste, date "
                "paste, walnut meat, dried fruit, or sugar and edible oil as filling. Tangyuan can be "
                "boiled, fried or steamed. They taste sweet and delicious. What's more, tangyuan in "
                "Chinese has a similar pronunciation to \"tuanyuan\", meaning reunion. So people eat "
                "them to denote the family union, harmony and happiness."
            ),
            "explanation": (
                "「汤圆」与「团圆」的谐音同样无法直译，英语只能说明 has a similar pronunciation to，"
                "再补出 reunion 的含义；「煮、炸、蒸」对应 boiled, fried, steamed，三个过去分词并列。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "glutinous rice flour",
                    "zh": "糯米粉",
                    "pos": "名词短语",
                    "meaning": "糯米粉",
                    "explanation": "flour 是「面粉」的统称，糯米粉即 glutinous rice flour。",
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "reunion",
                    "zh": "团聚",
                    "pos": "n.",
                    "meaning": "团聚，重聚",
                    "explanation": "「团圆」译 reunion，与 family reunion（家庭团聚）搭配最常见。",
                },
            ],
        },
        {
            "paragraph": 3,
            "zh": (
                "清明节（又叫“清明”）是哀悼死者的日子。它是农历二十四节气之一，在每年4月4日至6日。"
                "节日过后，气温上升，降雨增多，该为春耕和播种做准备了。"
            ),
            "en": (
                "The Qingming Festival (or Clear and Bright Day) is a day for mourning the dead. It "
                "is one of the 24 seasonal division points in the lunar calendar, falling on 4-6 "
                "April each year. After the festival, the temperature rises and rainfall increases, "
                "and it is time to prepare for spring ploughing and sowing."
            ),
            "explanation": (
                "「节气」的规范译法是 seasonal division points；「该做某事了」用 it is time to do，"
                "不带 for（it is time for sth 后接名词）。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "mourning",
                    "zh": "哀悼",
                    "pos": "n.",
                    "meaning": "哀悼，悼念",
                    "explanation": "mourn 作动词表「哀悼」，mourning 是名词；in mourning 意为「服丧」。",
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "the 24 seasonal division points",
                    "zh": "二十四节气",
                    "pos": "名词短语",
                    "meaning": "二十四节气",
                    "explanation": "「节气」的规范译法是 seasonal division points，也常见 24 solar terms 的说法。",
                },
            ],
        },
        {
            "paragraph": 4,
            "zh": (
                "这一天也是为了纪念生活在春秋时期的介子推。介是晋国的一位忠臣，为太子重耳效力。在动乱时期，"
                "重耳被迫带着臣子离开晋国，包括介子推。在流亡期间，他们遭受了许多艰难困苦。为了救饥饿的重耳，"
                "介子推把自己腿上的肉割下来煮给重耳吃。重耳称王后，介子推离开朝廷，和母亲住在山里。"
            ),
            "en": (
                "The day is also in memory of Jie Zitui who lived in the Spring and Autumn period. "
                "Jie was a loyal official in the State of Jin, working for Crown Prince Chong Er. "
                "During a period of turmoil, Chong Er was forced to leave Jin with his court, "
                "including Jie. In exile, they suffered a lot of hardships and difficulties. To save "
                "the starving Chong Er, Jie cut the flesh off his own leg and boiled it for Chong Er. "
                "After Chong Er became a king, Jie left the court and went to live in mountains with "
                "his mother."
            ),
            "explanation": (
                "历史叙述的难点在称谓与时态：「晋国」是 the State of Jin（state 首字母大写表诸侯国），"
                "「太子」是 Crown Prince；整段用一般过去时，与介绍节日的现在时形成层次。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "in memory of",
                    "zh": "纪念",
                    "pos": "介词短语",
                    "meaning": "为纪念……",
                    "explanation": "「为纪念某人」用 in memory of，比 to remember 更庄重，墓碑、纪念日均用此表达。",
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "loyal official",
                    "zh": "忠臣",
                    "pos": "名词短语",
                    "meaning": "忠臣",
                    "explanation": "「忠臣」译 loyal official / loyal minister，official 偏官职，minister 偏朝廷大臣。",
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "In exile",
                    "zh": "在流亡期间",
                    "pos": "介词短语",
                    "meaning": "在流亡中",
                    "explanation": "exile 意为「流放、流亡」，in exile 是固定搭配，动词用 be forced into exile。",
                },
            ],
        },
        {
            "paragraph": 5,
            "zh": (
                "重耳亲自到山里去找介子推。在一望无际的树林和群山中，根本找不到他。重耳下令放火烧山，"
                "想以此逼介子推出来。介子推没有出来；他和母亲被发现相拥而死，身上有一张用血写的字条："
                "“我割下自己的肉献给你，只希望我的君王永远清明。”为了纪念介子推，重耳下令，这天家家户户"
                "都要熄火，只吃冷食。"
            ),
            "en": (
                "Chong Er went in person to the mountains to look for Jie. It was impossible to find "
                "him in the endless trees and hills. Chong Er ordered to set the mountains on fire, "
                "so as to force Jie out. Jie did not emerge; he and his mother were found dead in each "
                "other's arms with a note written in Jie's blood: \"I cut off my own flesh and "
                "dedicated it to you, only to hope my king will always be clear and bright.\" In "
                "memory of Jie Zitui, Chong Er issued an order that every family put out their "
                "kitchen fire and eat cold food that day."
            ),
            "explanation": (
                "「亲自」用 in person；「下令」有两种表达：ordered to do（动词）与 issued an order that …（名词），"
                "后者后接虚拟语气（put / eat 用原形），这是正式文书的典型句式。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "in person",
                    "zh": "亲自",
                    "pos": "副词短语",
                    "meaning": "亲自，本人",
                    "explanation": "in person 表「亲身到场」，与 personally（就个人而言）不同。",
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "set the mountains on fire",
                    "zh": "放火烧山",
                    "pos": "动词短语",
                    "meaning": "放火烧山",
                    "explanation": "set sth on fire 是「放火烧某物」的固定搭配，比 burn sth 更强调「纵火」。",
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "issued an order that every family put out their kitchen fire",
                    "zh": "下令，这天家家户户都要熄火",
                    "pos": "动词短语",
                    "meaning": "发布命令",
                    "explanation": "issue an order 是公文式表达；后面的 that 从句用动词原形，属虚拟语气。",
                },
            ],
        },
        {
            "paragraph": 6,
            "zh": (
                "清明节的主要习俗是扫墓。根据民间传说，死去的祖先的灵魂仍然住在地下，照看着家人，"
                "据说坟墓就是他们的房子，所以保持坟墓清洁很重要。这一天，人们会去家族墓地，清除长出的灌木。"
                "他们会铲除墓地附近的杂草，擦拭墓碑，用鲜花装饰墓碑。然后摆出食物和纸礼品，包括纸钱、房子、"
                "家具、家用电器等。"
            ),
            "en": (
                "The major custom of the Qingming Festival is tomb sweeping. According to the "
                "folklore, the spirits of dead ancestors still live under the ground and look after "
                "the family, and the tombs are said to be their houses, so it is important to keep "
                "the tombs clean. On this day, people visit their family graves to remove any "
                "underbrush that has grown. They would uproot weeds near the gravesites, wipe the "
                "tombstones and decorate the tombstones with fresh flowers. And then they will set "
                "out offerings of food and paper gifts, which include paper money, houses, furniture, "
                "household electric appliances, etc."
            ),
            "explanation": (
                "「扫墓」的动名词形式 tomb sweeping 作表语；「据说」用 are said to be，"
                "这是 it is said that 的被动式转换，更简洁；「摆出供品」用 set out offerings。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "tomb sweeping",
                    "zh": "扫墓",
                    "pos": "n.",
                    "meaning": "扫墓，祭扫",
                    "explanation": "「扫墓」译 tomb sweeping（动名词）或 sweep the tombs，作主语时用前者。",
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "uproot weeds",
                    "zh": "铲除墓地附近的杂草",
                    "pos": "动词短语",
                    "meaning": "连根拔除杂草",
                    "explanation": "uproot 是「连根拔起」，比 pull out 更彻底，常用于杂草、树木。",
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "set out offerings",
                    "zh": "摆出食物和纸礼品",
                    "pos": "动词短语",
                    "meaning": "摆出供品",
                    "explanation": "「供品」是 offerings，set out 表「摆放陈列」，与 set off（出发／引爆）区分。",
                },
            ],
        },
        {
            "paragraph": 7,
            "zh": (
                "因为介子推是被火烧死的，清明这天禁火便成了传统，人们只能吃前一天准备好的冷食。今天，"
                "吃冷食的场合变成了家庭野餐。在中国，清明节也被称为放风筝和荡秋千的日子。"
            ),
            "en": (
                "Because Jie Zitui had been killed by a fire, it became a tradition to abstain from "
                "lighting fires on the Qingming Festival, when people could eat only cold food that "
                "had been prepared the day before. Today, the occasion for eating cold food "
                "translates into a picnic for the family. The Qingming Festival is also known as an "
                "occasion for kite flying and playing on the swing in China."
            ),
            "explanation": (
                "「变成了」用 translate into，本义「转化」，此处指「演变为」，比 become 更有分量；"
                "「放风筝、荡秋千」用名词短语 kite flying / playing on the swing，与 occasion for 搭配。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "abstain from",
                    "zh": "禁",
                    "pos": "动词短语",
                    "meaning": "戒除，避免（做某事）",
                    "explanation": "abstain from + 动名词，正式用语，如 abstain from alcohol（戒酒）。",
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "kite flying",
                    "zh": "放风筝",
                    "pos": "名词短语",
                    "meaning": "放风筝",
                    "explanation": "「放风筝」的动作是 fly a kite，作名词时用 kite flying。",
                },
            ],
        },
    ],
}


ARTICLE_DRAGON_BOAT = {
    "slug": "textbook-ch07-dragon-boat",
    "title": "端午：屈原与龙舟",
    "subtitle": "《中国文化概况》第 7 章 · 主要传统节日（四）",
    "summary": (
        "端午是四六级翻译里出场率最高的节日之一，因为它同时包含人物、事件、习俗三层信息。"
        "本篇以屈原故事为线索，练「被贬—流放—投江」这条叙事链，以及 zongzi、realgar wine 等专名。"
    ),
    "category": ArticleCategory.TRADITIONAL_CULTURE,
    "level": ArticleLevel.CET6_ADVANCED,
    "estimated_minutes": 10,
    "source_type": ContentSourceType.TEXTBOOK,
    "source_label": TEXTBOOK_LABEL,
    "sentences": [
        {
            "paragraph": 0,
            "zh": "端午节在农历五月初五，中国各地都会庆祝。有许多传说讲述了这一节日的演变，其中最流行的一个是为了纪念屈原。",
            "en": (
                "The Dragon Boat Festival, also called the Duanwu Festival, falls on the fifth day "
                "of the fifth lunar month and is celebrated everywhere in China. There are many "
                "legends describing the evolution of the festival, the most popular one being in "
                "memory of Qu Yuan."
            ),
            "explanation": (
                "「其中最流行的一个是……」用独立主格 the most popular one being …，"
                "这是把两个分句压进一句的高级写法，主干仍是 There are many legends。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "The Dragon Boat Festival",
                    "zh": "端午节",
                    "pos": "n.",
                    "meaning": "端午节（农历五月初五）",
                    "explanation": "「端午节」固定译 the Dragon Boat Festival，音译 Duanwu Festival 可并列使用。",
                }
            ],
        },
        {
            "paragraph": 1,
            "zh": (
                "屈原是战国时期楚国的大臣，也是中国最早的诗人之一。面对强大的秦国的巨大压力，他主张富国并加强"
                "军事力量，以对抗秦国。然而，他遭到贵族的反对，后来被楚怀王废黜并流放。在流亡期间，"
                "他仍然非常关心自己的国家和人民，这体现在他所写的诗中。"
            ),
            "en": (
                "Qu Yuan was a minister of the State of Chu during the Warring States period and one "
                "of China's earliest poets. In the face of great pressure from the powerful State of "
                "Qin, he advocated enriching the country and strengthening its military forces so as "
                "to fight against the State of Qin. However, he was opposed by aristocrats and later "
                "deposed and exiled by King Huai. In exile, he still cared much for his country and "
                "people, which was expressed in the poems he composed."
            ),
            "explanation": (
                "「主张做某事」用 advocate doing，advocate 后接动名词不接不定式；"
                "「遭到……反对」是被动 was opposed by，与后文 deposed and exiled 三个过去分词并列。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "advocated",
                    "zh": "主张",
                    "pos": "v.",
                    "meaning": "主张，提倡",
                    "explanation": "advocate 后接名词或动名词（advocate doing），不能接 to do，是常考易错点。",
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "was opposed by",
                    "zh": "遭到贵族的反对",
                    "pos": "动词短语",
                    "meaning": "遭到……的反对",
                    "explanation": "be opposed by sb 表「被某人反对」，be opposed to sth 表「反对某事」，介词不同意义不同。",
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "deposed",
                    "zh": "废黜",
                    "pos": "v.",
                    "meaning": "废黜，罢免",
                    "explanation": "depose 专指废黜君主或高位者，比 remove from office 更具历史感。",
                },
            ],
        },
        {
            "paragraph": 2,
            "zh": (
                "当屈原听说秦军终于攻下楚国都城时，他写完最后一首诗，跳进了汨罗江。这一天是中国农历五月初五。"
                "他死后，楚国人民聚集在江边向他致敬。渔民们划着船在江上往返寻找他的遗体。为了转移鱼虾的注意力，"
                "使它们不去啃咬他的遗体，人们把粽子和鸡蛋投进江里。一位老医生把一壶雄黄酒倒入水中，"
                "希望把水中所有的野兽都灌醉。"
            ),
            "en": (
                "When Qu Yuan heard that the Qin troops had finally conquered the Chu capital, he "
                "finished his last poem and jumped into the Miluo River. It was the fifth day of the "
                "fifth month in the Chinese lunar calendar. After his death, the people of Chu "
                "gathered along the river to pay their respects. Fishermen rowed boats up and down "
                "the river searching for his body. To divert the attention of fish and shrimps so "
                "that they would not attack his body, people threw zongzi and eggs into the river. An "
                "old physician poured a pot of realgar wine into the water, hoping to make all the "
                "water beasts drunk."
            ),
            "explanation": (
                "「听说秦军已攻下都城」用 heard that … had conquered，宾语从句用过去完成时表「先于听说」；"
                "「向……致敬」是 pay one's respects to，注意 respects 用复数。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "pay their respects",
                    "zh": "致敬",
                    "pos": "动词短语",
                    "meaning": "表示敬意，凭吊",
                    "explanation": "pay one's respects to sb 是固定搭配，respects 必须用复数。",
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "divert the attention of",
                    "zh": "转移鱼虾的注意力",
                    "pos": "动词短语",
                    "meaning": "转移……的注意力",
                    "explanation": "divert 表「使转向」，divert attention from / to 是常见搭配，比 change 精确。",
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "realgar wine",
                    "zh": "雄黄酒",
                    "pos": "名词短语",
                    "meaning": "雄黄酒",
                    "explanation": "雄黄是 realgar（一种含砷矿物），雄黄酒固定译 realgar wine。",
                },
            ],
        },
        {
            "paragraph": 3,
            "zh": (
                "在农历五月初五吃粽子、喝雄黄酒已成为流行的传统。挂艾草（蒿）和佩戴用彩色丝线制成的“香袋”"
                "也是一种习俗。所有这些都有一个共同的目的——驱走邪灵。"
            ),
            "en": (
                "Eating zongzi and drinking realgar wine on the fifth day of the fifth lunar month has "
                "become a popular tradition. Hanging mugwort and carrying \"fragrant sachets\" made of "
                "coloured silk thread is also a custom. All of these share a common purpose — to drive "
                "away evil spirits."
            ),
            "explanation": (
                "两个动名词并列作主语时，谓语仍用单数 has become；破折号后的不定式 to drive away 说明 purpose 的内容。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "mugwort",
                    "zh": "艾草",
                    "pos": "n.",
                    "meaning": "艾草，蒿",
                    "explanation": "艾草是 mugwort，端午节挂艾草的习俗译 hanging mugwort on the door。",
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "sachets",
                    "zh": "香袋",
                    "pos": "n.",
                    "meaning": "香囊，小袋",
                    "explanation": "sachet 指装香料的小袋；「香囊」也可译 spice bag / fragrant pouch。",
                },
            ],
        },
        {
            "paragraph": 4,
            "zh": (
                "赛龙舟是端午节不可缺少的一部分，在全国各地举行。队伍乘着龙形的小船，随着急促的鼓声划行。"
                "它已发展成为一项兼具中国传统与现代体育精神的运动。"
            ),
            "en": (
                "Dragon boat racing is an indispensable part of the festival, held all over the "
                "country. Teams in dragon-shaped boats row in time to the beat of rapid drums. It has "
                "developed into a sport featuring both the Chinese tradition and modern sporting "
                "spirit."
            ),
            "explanation": (
                "「随着鼓声划行」用 row in time to the beat，in time to 是「合着……的节拍」，音乐、划船通用；"
                "「兼具……」用 featuring，分词作后置定语，比 which has 更简洁。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "indispensable",
                    "zh": "不可缺少",
                    "pos": "adj.",
                    "meaning": "不可缺少的，必不可少的",
                    "explanation": "indispensable 语气强于 necessary，常与 part、role 搭配。",
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "row in time to the beat",
                    "zh": "随着急促的鼓声划行",
                    "pos": "动词短语",
                    "meaning": "合着节拍划行",
                    "explanation": "in time to 意为「合着（音乐、节拍）」，与 in time（及时）意思完全不同。",
                },
            ],
        },
    ],
}


CHAPTER7_ARTICLES = [
    ARTICLE_SPRING_LEGEND,
    ARTICLE_SPRING_CUSTOMS,
    ARTICLE_LANTERN_QINGMING,
    ARTICLE_DRAGON_BOAT,
]
