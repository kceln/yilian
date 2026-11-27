"""学习中心初始内容。

四六级翻译常考「中国文化 / 社会发展 / 科技创新 / 生态」等主题，这里先准备三篇
**平台原创练习素材**，覆盖三个分类与三个难度，用于打通列表、筛选、分页与阅读链路。

重要声明
--------
本文件所有内容均为平台原创编写，**不是历年真题**，不含任何虚构的真题出处、
年份或考试信息。source_type 一律为 ORIGINAL，source_label 明确标注
「平台原创练习素材，非历年真题」。

偏移量约定
----------
标注位置不手工计算，而是用 `_locate()` 在原文中反查子串得到。
子串必须**唯一出现**，否则直接报错，避免手写数字出错导致高亮错位。
"""

from __future__ import annotations

from app.models.article import AnnotationType, ArticleCategory, ArticleLevel

ORIGINAL_LABEL = "平台原创练习素材，非历年真题"


ARTICLE_TRADITIONAL_FESTIVALS = {
    "slug": "chinese-traditional-festivals",
    "title": "中国传统节日与文化传承",
    "subtitle": "从春节到中秋：节日如何承载文化记忆",
    "summary": (
        "传统节日是中华文化最日常的载体。本文从节日的文化内涵出发，讨论现代化进程中"
        "传统习俗的变迁与新生，并给出四六级翻译中处理文化负载词的常见思路。"
    ),
    "category": ArticleCategory.TRADITIONAL_CULTURE,
    "level": ArticleLevel.CET4_BASIC,
    "estimated_minutes": 12,
    "sentences": [
        {
            "paragraph": 0,
            "zh": "中国传统节日是中华文化的重要组成部分。",
            "en": "Traditional Chinese festivals form an important part of Chinese culture.",
            "explanation": (
                "本句是典型的「A 是 B 的重要组成部分」判断句。英语不习惯用 "
                "is an important component part of 这样逐字对应的表达，"
                "form an important part of 更符合英语搭配习惯。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "form an important part of",
                    "zh": "重要组成部分",
                    "pos": "动词短语",
                    "meaning": "构成……的重要组成部分",
                    "explanation": (
                        "「是……的重要组成部分」建议用 form an important part of，"
                        "form 在此为「构成」义；避免直译为 is an important "
                        "component part of，后者冗余且不符合英语表达习惯。"
                    ),
                    "example_en": "Tea drinking forms an important part of daily life in many regions.",
                    "example_zh": "饮茶在许多地区构成了日常生活的重要组成部分。",
                }
            ],
        },
        {
            "paragraph": 0,
            "zh": "春节、端午节和中秋节等节日，承载着家庭团聚与敬祖怀远的深厚情感。",
            "en": (
                "Festivals such as the Spring Festival, the Dragon Boat Festival "
                "and the Mid-Autumn Festival carry deep feelings of family reunion "
                "and remembrance of ancestors."
            ),
            "explanation": (
                "原文是「……等节日」的列举结构，英语习惯先说中心词 festivals，"
                "再用 such as 引出列举项。后半句的「深厚情感」是抽象名词，"
                "用 carry deep feelings 比 hold strong emotions 更自然。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "carry",
                    "zh": "承载",
                    "pos": "动词",
                    "meaning": "承载、带有（情感、意义等抽象内容）",
                    "explanation": (
                        "carry 可表示「承载（情感、意义）」，比 bear 更常用；"
                        "bear 多与 pressure、responsibility 等搭配。"
                    ),
                    "example_en": "These old buildings carry the memory of the whole city.",
                    "example_zh": "这些老建筑承载着整座城市的记忆。",
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "family reunion",
                    "zh": "家庭团聚",
                    "pos": "名词短语",
                    "meaning": "家人团聚",
                    "explanation": (
                        "「家庭团聚」是固定搭配 family reunion；"
                        "注意不要写成 family gathering together，语义重复。"
                    ),
                    "example_en": "The Spring Festival is a time for family reunion.",
                    "example_zh": "春节是家人团聚的时刻。",
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "remembrance of ancestors",
                    "zh": "敬祖怀远",
                    "pos": "名词短语",
                    "meaning": "对祖先的追思与怀念",
                    "explanation": (
                        "「敬祖怀远」是文化负载词，无法字面对应。翻译时应提取其核心含义"
                        "「缅怀祖先」，意译为 remembrance of ancestors，"
                        "而不是逐字拼成 respect ancestors and cherish the distant。"
                    ),
                    "example_en": "The ceremony is held in remembrance of ancestors.",
                    "example_zh": "这一仪式用于缅怀祖先。",
                },
            ],
        },
        {
            "paragraph": 0,
            "zh": "这些节日不仅是休息的日子，更是文化价值代代相传的重要载体。",
            "en": (
                "These festivals are not merely days of rest, but important vehicles "
                "through which cultural values are passed down from generation to generation."
            ),
            "explanation": (
                "本句是「递进」关系，用 not merely ... but ... 承接。"
                "「代代相传的重要载体」如果直译成 important carriers that pass down "
                "generation by generation 会很生硬，改用 through which 引导的定语从句，"
                "把「通过节日传承」这层逻辑显性化。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.SENTENCE_PATTERN,
                    "en": "not merely days of rest, but",
                    "zh": "不仅是休息的日子，更是",
                    "pos": "句型",
                    "meaning": "不仅是……更是……（递进）",
                    "explanation": (
                        "「不仅……更是……」用 not merely ... but ... 或 not only ... "
                        "but also ...。merely 比 only 更书面，适合说明文语体。"
                    ),
                    "example_en": "Reading is not merely a way to gain knowledge, but a habit of thinking.",
                    "example_zh": "阅读不仅是获取知识的途径，更是一种思考习惯。",
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "vehicles",
                    "zh": "载体",
                    "pos": "名词",
                    "meaning": "载体、媒介（抽象意义的承载工具）",
                    "explanation": (
                        "vehicle 除「车辆」外，还可表示抽象意义的「载体、媒介」，"
                        "是翻译「载体」的高频词，常用搭配 a vehicle for / through which。"
                    ),
                    "example_en": "Language is the main vehicle for cultural transmission.",
                    "example_zh": "语言是文化传承的主要载体。",
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "passed down from generation to generation",
                    "zh": "代代相传",
                    "pos": "动词短语",
                    "meaning": "一代一代传下去",
                    "explanation": (
                        "「代代相传」用 pass down from generation to generation；"
                        "此处用被动语态 are passed down，因为主语是 cultural values，"
                        "施动者不重要。"
                    ),
                    "example_en": "The craft has been passed down from generation to generation.",
                    "example_zh": "这门手艺代代相传。",
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": "近年来，随着社会生活节奏的加快，一些传统习俗在城市中逐渐淡化。",
            "en": (
                "In recent years, as the pace of social life has accelerated, "
                "some traditional customs have gradually faded in cities."
            ),
            "explanation": (
                "「随着……的加快」有两种处理方式：用 as 引导时间状语从句，"
                "或用 with the acceleration of 接名词短语。本句取前者，"
                "因为后面还要接一个完整的主句，用从句读起来更顺畅。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.SENTENCE_PATTERN,
                    "en": "as the pace of social life has accelerated",
                    "zh": "随着社会生活节奏的加快",
                    "pos": "句型",
                    "meaning": "随着……加快（as 引导的时间状语从句）",
                    "explanation": (
                        "「随着……」可用 as 引导从句，也可用 with + 名词短语。"
                        "前者后面接完整句子，后者后面只接名词，不能混用："
                        "with the acceleration of social life 后面不能再加谓语。"
                    ),
                    "example_en": "As the pace of life has accelerated, people eat out more often.",
                    "example_zh": "随着生活节奏加快，人们外出就餐更频繁了。",
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "customs",
                    "zh": "习俗",
                    "pos": "名词",
                    "meaning": "风俗、习俗",
                    "explanation": (
                        "custom 指社会群体长期形成的习俗；habit 指个人习惯，"
                        "两者不可互换。此处是群体层面的传统，必须用 customs。"
                    ),
                    "example_en": "Many local customs are closely related to farming seasons.",
                    "example_zh": "许多地方习俗与农时密切相关。",
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "faded",
                    "zh": "淡化",
                    "pos": "动词",
                    "meaning": "逐渐减弱、变淡",
                    "explanation": (
                        "fade 强调「逐渐变淡」，正好对应汉语「淡化」的过程性；"
                        "disappear 语气过强，指彻底消失，与原文程度不符。"
                    ),
                    "example_en": "Some traditions have faded in large cities.",
                    "example_zh": "一些传统在大城市中已经淡化。",
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": "然而，人们对传统节日的热情并未减退，反而以新的形式延续下来。",
            "en": (
                "However, people's enthusiasm for traditional festivals has not declined; "
                "instead, it has been carried on in new forms."
            ),
            "explanation": (
                "「并未……反而……」是转折加递进的双重关系。英语用分号连接两个分句，"
                "再用 instead 点明「反而」，比 but 更能体现语义的逆转。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "enthusiasm",
                    "zh": "热情",
                    "pos": "名词",
                    "meaning": "热情、热忱",
                    "explanation": (
                        "enthusiasm 后接介词 for 表示「对……的热情」，"
                        "是 enthusiasm for sth. 的固定搭配，不能接 to。"
                    ),
                    "example_en": "Young people show growing enthusiasm for traditional opera.",
                    "example_zh": "年轻人对传统戏曲表现出越来越高的热情。",
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "in new forms",
                    "zh": "以新的形式",
                    "pos": "介词短语",
                    "meaning": "以新的形式",
                    "explanation": (
                        "「以……形式」用 in ... form(s)；注意介词是 in 而不是 with，"
                        "in new forms 作方式状语。"
                    ),
                    "example_en": "Traditional stories are retold in new forms.",
                    "example_zh": "传统故事正以新的形式被重新讲述。",
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": "例如，线上猜灯谜、云端赏月和数字红包等新做法，让年轻人以自己熟悉的方式参与传统。",
            "en": (
                "For example, new practices such as online lantern riddle guessing, "
                "live-streamed moon gazing and digital red envelopes enable young people "
                "to take part in tradition in ways they are familiar with."
            ),
            "explanation": (
                "本句信息量大，翻译时先立主干 new practices enable young people to do，"
                "再把三个例证用 such as 插入，最后用 in ways they are familiar with "
                "收尾，避免句子头重脚轻。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "digital red envelopes",
                    "zh": "数字红包",
                    "pos": "名词短语",
                    "meaning": "电子形式的红包",
                    "explanation": (
                        "「红包」在英语中没有对等词，通常直译为 red envelope 并作解释；"
                        "「数字红包」即 digital red envelopes，也可说 e-hongbao（需注释）。"
                    ),
                    "example_en": "Sending digital red envelopes has become common during the Spring Festival.",
                    "example_zh": "春节期间发送数字红包已很普遍。",
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "enable young people to take part in",
                    "zh": "让年轻人以自己熟悉的方式参与",
                    "pos": "动词短语",
                    "meaning": "使某人能够参与……",
                    "explanation": (
                        "「让……做……」用 enable sb. to do sth.，比 let 更正式；"
                        "take part in 强调亲身参与活动，与 join（加入组织）不同。"
                    ),
                    "example_en": "Online platforms enable students to take part in discussions.",
                    "example_zh": "线上平台使学生能够参与讨论。",
                },
            ],
        },
        {
            "paragraph": 2,
            "zh": "文化传承的关键，在于让传统与现代生活相连接。",
            "en": "The key to cultural inheritance lies in connecting tradition with modern life.",
            "explanation": (
                "「关键在于」用 The key to ... lies in ...，其中 to 是介词，"
                "因此 lies in 后面必须接动名词 connecting，不能接动词原形。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.SENTENCE_PATTERN,
                    "en": "The key to cultural inheritance lies in",
                    "zh": "文化传承的关键，在于",
                    "pos": "句型",
                    "meaning": "……的关键在于……",
                    "explanation": (
                        "The key to sth. lies in doing sth. 是说明文常用句型。"
                        "两个介词 to 和 in 后面都要接名词性成分，"
                        "in 后接动名词表示具体做法。"
                    ),
                    "example_en": "The key to fluency lies in daily practice.",
                    "example_zh": "流利的关键在于每日练习。",
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "connecting tradition with modern life",
                    "zh": "让传统与现代生活相连接",
                    "pos": "动名词短语",
                    "meaning": "把传统同现代生活联系起来",
                    "explanation": (
                        "「使 A 与 B 相连接」用 connect A with B，此处作 lies in 的宾语，"
                        "故用动名词形式 connecting。"
                    ),
                    "example_en": "Museums are connecting heritage with everyday life.",
                    "example_zh": "博物馆正让文化遗产与日常生活相连接。",
                },
            ],
        },
        {
            "paragraph": 2,
            "zh": "只有当传统节日能够回应当代人的情感需求时，它才真正具有生命力。",
            "en": (
                "Only when traditional festivals can respond to the emotional needs "
                "of contemporary people do they truly retain their vitality."
            ),
            "explanation": (
                "Only when 置于句首时，主句必须用部分倒装，即把助动词 do 提到主语之前。"
                "这是四六级翻译和写作中最容易漏掉的语法点之一。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.SENTENCE_PATTERN,
                    "en": (
                        "Only when traditional festivals can respond to the emotional needs "
                        "of contemporary people do they"
                    ),
                    "zh": "只有当传统节日能够回应当代人的情感需求时，它才",
                    "pos": "句型",
                    "meaning": "只有当……才……（Only when 置于句首引起部分倒装）",
                    "explanation": (
                        "Only + 状语从句置于句首时主句部分倒装："
                        "do they truly retain 而不是 they truly retain。"
                        "若改为 Traditional festivals can truly retain ... only when ... "
                        "则用正常语序。"
                    ),
                    "example_en": "Only when we understand the context can we translate accurately.",
                    "example_zh": "只有理解了语境，我们才能准确翻译。",
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "vitality",
                    "zh": "生命力",
                    "pos": "名词",
                    "meaning": "生命力、活力",
                    "explanation": (
                        "「具有生命力」用 retain / maintain vitality，"
                        "比 have life 更书面；vitality 是抽象名词，不可数。"
                    ),
                    "example_en": "Traditional arts regain vitality among young audiences.",
                    "example_zh": "传统艺术在年轻观众中重获生命力。",
                },
            ],
        },
        {
            "paragraph": 2,
            "zh": "因此，保护传统节日不应停留在形式上的复古，而应注重其精神内涵的传递。",
            "en": (
                "Therefore, protecting traditional festivals should not stop at "
                "a formal revival of the old, but should focus on passing on "
                "their spiritual essence."
            ),
            "explanation": (
                "「不应……而应……」是两个并列谓语，英语用 should not ... but should ... "
                "保持结构对称。注意主语是动名词短语 protecting ...，"
                "因此后面用 passing on 与之呼应。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.SENTENCE_PATTERN,
                    "en": "should not stop at a formal revival of the old, but should focus on",
                    "zh": "不应停留在形式上的复古，而应注重",
                    "pos": "句型",
                    "meaning": "不应……而应……（对比并列谓语）",
                    "explanation": (
                        "对比两个动作时保持 should 重复出现，结构对称更清晰；"
                        "stop at 表示「停留在（某层面）」，比 only stay in 简洁。"
                    ),
                    "example_en": "Learning should not stop at memorizing facts but should focus on thinking.",
                    "example_zh": "学习不应停留在记忆事实，而应注重思考。",
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "spiritual essence",
                    "zh": "精神内涵",
                    "pos": "名词短语",
                    "meaning": "精神实质、内在精神",
                    "explanation": (
                        "「精神内涵」可译为 spiritual essence 或 cultural essence；"
                        "essence 强调本质、核心，比 meaning 更贴切。"
                    ),
                    "example_en": "The spiritual essence of the festival matters more than its form.",
                    "example_zh": "节日的精神内涵比形式更重要。",
                },
            ],
        },
        {
            "paragraph": 3,
            "zh": "对大学生而言，学习用英语介绍中国传统节日，既是语言训练，也是文化自信的体现。",
            "en": (
                "For college students, learning to introduce traditional Chinese festivals "
                "in English is both language training and an expression of cultural confidence."
            ),
            "explanation": (
                "「既是……也是……」用 both ... and ... 连接两个名词性成分，"
                "保持并列项词性一致。主语是动名词短语，谓语用单数 is。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.SENTENCE_PATTERN,
                    "en": "is both language training and",
                    "zh": "既是语言训练，也是",
                    "pos": "句型",
                    "meaning": "既是……也是……",
                    "explanation": (
                        "both ... and ... 连接的两个成分必须词性一致，"
                        "此处都是名词短语；不能说 both language training and to show "
                        "cultural confidence。"
                    ),
                    "example_en": "Translation is both a skill and a habit of careful reading.",
                    "example_zh": "翻译既是一项技能，也是一种细读的习惯。",
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "cultural confidence",
                    "zh": "文化自信",
                    "pos": "名词短语",
                    "meaning": "对自身文化的认同与信心",
                    "explanation": (
                        "「文化自信」的通用译法是 cultural confidence；"
                        "也可用 cultural self-confidence，但前者更常见于正式文本。"
                    ),
                    "example_en": "Introducing one's own culture in English shows cultural confidence.",
                    "example_zh": "用英语介绍本国文化体现了文化自信。",
                },
            ],
        },
        {
            "paragraph": 3,
            "zh": "在翻译这类内容时，如何在准确与自然之间取得平衡，是一个值得反复练习的课题。",
            "en": (
                "When translating such content, how to strike a balance between accuracy "
                "and naturalness is a topic worth repeated practice."
            ),
            "explanation": (
                "「如何……」用 how to do 作主语；「值得反复练习的」用 worth + 动名词 "
                "作后置定语，worth 后不能接不定式。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "strike a balance between",
                    "zh": "在准确与自然之间取得平衡",
                    "pos": "动词短语",
                    "meaning": "在……之间取得平衡",
                    "explanation": (
                        "「取得平衡」用 strike / achieve a balance between A and B，"
                        "strike 更强调主动拿捏的分寸感。"
                    ),
                    "example_en": "Translators must strike a balance between fidelity and fluency.",
                    "example_zh": "译者必须在忠实与流畅之间取得平衡。",
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "worth repeated practice",
                    "zh": "值得反复练习的课题",
                    "pos": "形容词短语",
                    "meaning": "值得反复练习",
                    "explanation": (
                        "be worth doing 中 worth 是形容词，后面只能接动名词；"
                        "不能说 worth to practice。此处作 a topic 的后置定语。"
                    ),
                    "example_en": "This passage is worth reading twice.",
                    "example_zh": "这篇文章值得读两遍。",
                },
            ],
        },
    ],
}


ARTICLE_HIGH_SPEED_RAIL = {
    "slug": "china-high-speed-rail",
    "title": "中国高铁的发展",
    "subtitle": "从追赶到领跑：一张流动的国家名片",
    "summary": (
        "高铁是中国基础设施建设的代表性成果。本文用四段短文梳理它的规模、"
        "对生活方式的改变以及背后持续的研发投入，适合练习说明类文本的翻译。"
    ),
    "category": ArticleCategory.TECHNOLOGY_INNOVATION,
    "level": ArticleLevel.CET4_ADVANCED,
    "estimated_minutes": 10,
    "sentences": [
        {
            "paragraph": 0,
            "zh": "高速铁路是现代交通体系的重要组成部分。",
            "en": "High-speed rail is an important part of the modern transport system.",
            "explanation": (
                "「高速铁路」的固定译法是 high-speed rail，作不可数名词使用，不加 s。"
                "「交通体系」用 transport system。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "an important part of",
                    "zh": "重要组成部分",
                    "pos": "名词短语",
                    "meaning": "……的重要组成部分",
                    "explanation": (
                        "「是……的重要组成部分」用 be an important part of；"
                        "part 前的冠词 an 不能省略。"
                    ),
                    "example_en": "Tourism is an important part of the local economy.",
                    "example_zh": "旅游业是当地经济的重要组成部分。",
                }
            ],
        },
        {
            "paragraph": 0,
            "zh": "在过去十几年里，中国建成了世界上规模最大的高速铁路网络。",
            "en": (
                "Over the past decade and more, China has built the world's largest "
                "high-speed rail network."
            ),
            "explanation": (
                "「在过去十几年里」用 over the past decade and more，与现在完成时搭配；"
                "「规模最大的」用最高级 the world's largest 前置修饰。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "Over the past decade and more",
                    "zh": "在过去十几年里",
                    "pos": "介词短语",
                    "meaning": "在过去十多年间",
                    "explanation": (
                        "over the past + 时间段是现在完成时的典型时间状语；"
                        "decade and more 表示「十几年」而非整整十年。"
                    ),
                    "example_en": "Over the past decade and more, online learning has become mainstream.",
                    "example_zh": "在过去十几年里，在线学习已成为主流。",
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "network",
                    "zh": "网络",
                    "pos": "名词",
                    "meaning": "网络、网状系统",
                    "explanation": (
                        "network 常与 transport、rail、communication 搭配，"
                        "表示覆盖成网的系统，此处指铁路网。"
                    ),
                    "example_en": "The city has an efficient bus network.",
                    "example_zh": "这座城市拥有高效的公交网络。",
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": "高铁不仅缩短了城市之间的时间距离，也改变了人们的生活方式。",
            "en": (
                "High-speed rail has not only shortened the travel time between cities "
                "but also changed the way people live."
            ),
            "explanation": (
                "「不仅……也……」用 not only ... but also ...。「时间距离」指乘车耗时，"
                "不宜直译为 time distance，用 travel time 更自然。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.SENTENCE_PATTERN,
                    "en": "has not only shortened the travel time between cities but also changed",
                    "zh": "不仅缩短了城市之间的时间距离，也改变了",
                    "pos": "句型",
                    "meaning": "不仅……而且……（并列谓语）",
                    "explanation": (
                        "not only 放在助动词 has 之后、实义动词之前，两个动词都用过去分词，"
                        "保持并列。若 not only 置于句首，主句需要部分倒装。"
                    ),
                    "example_en": "The internet has not only changed how we work but also redefined privacy.",
                    "example_zh": "互联网不仅改变了我们的工作方式，也重新定义了隐私。",
                }
            ],
        },
        {
            "paragraph": 1,
            "zh": "许多年轻人因此可以选择在大城市工作，而在较小的城市居住。",
            "en": (
                "As a result, many young people can choose to work in big cities "
                "while living in smaller ones."
            ),
            "explanation": (
                "「因此」用 As a result 作句首状语，后用逗号隔开；"
                "「在……工作，而在……居住」的对比用 while + 现在分词表达。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "As a result",
                    "zh": "因此",
                    "pos": "连接短语",
                    "meaning": "因此、结果是",
                    "explanation": (
                        "As a result 表示客观结果，后接逗号；"
                        "若表达主观推论，用 therefore 更合适。"
                    ),
                    "example_en": "Housing costs rose, and as a result many people moved away.",
                    "example_zh": "住房成本上升，因此许多人搬走了。",
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "while living in smaller ones",
                    "zh": "而在较小的城市居住",
                    "pos": "分词短语",
                    "meaning": "同时在较小的城市居住",
                    "explanation": (
                        "while + 现在分词表示同时发生的对比动作，逻辑主语与主句主语一致；"
                        "ones 代指前文的 cities，避免重复。"
                    ),
                    "example_en": "She works in the city while living in the suburbs.",
                    "example_zh": "她在市区工作，却住在郊区。",
                },
            ],
        },
        {
            "paragraph": 2,
            "zh": "技术的进步离不开长期的研发投入。",
            "en": (
                "Technological progress would be impossible without long-term investment "
                "in research and development."
            ),
            "explanation": (
                "「离不开」用 would be impossible without 表达，强调必要条件，"
                "语气比 need 更重；「研发」固定译作 research and development。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.SENTENCE_PATTERN,
                    "en": "would be impossible without",
                    "zh": "离不开",
                    "pos": "句型",
                    "meaning": "没有……就不可能……",
                    "explanation": (
                        "用虚拟语气 would be impossible without 表达必要条件，"
                        "比 cannot leave 更符合英语习惯；也可用 depend on 改写。"
                    ),
                    "example_en": "Such accuracy would be impossible without careful checking.",
                    "example_zh": "没有细致的核查，这样的准确度是不可能的。",
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "long-term investment in research and development",
                    "zh": "长期的研发投入",
                    "pos": "名词短语",
                    "meaning": "在研发方面的长期投入",
                    "explanation": (
                        "「投入」在资金语境下用 investment，后接介词 in 表示投入方向；"
                        "long-term 作前置定语需加连字符。"
                    ),
                    "example_en": "The breakthrough came from years of investment in basic research.",
                    "example_zh": "这一突破源自多年对基础研究的投入。",
                },
            ],
        },
        {
            "paragraph": 2,
            "zh": "未来，高铁将在绿色出行中发挥更大的作用。",
            "en": "In the future, high-speed rail will play a greater role in green travel.",
            "explanation": (
                "「发挥更大的作用」用 play a greater role in；"
                "「绿色出行」是固定说法 green travel，指低碳环保的出行方式。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "play a greater role in",
                    "zh": "发挥更大的作用",
                    "pos": "动词短语",
                    "meaning": "在……中发挥更大的作用",
                    "explanation": (
                        "play a role in 中间可插入形容词比较级表示程度，"
                        "如 play a greater / key / vital role in。"
                    ),
                    "example_en": "Public transport will play a greater role in future cities.",
                    "example_zh": "公共交通将在未来城市中发挥更大作用。",
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "green travel",
                    "zh": "绿色出行",
                    "pos": "名词短语",
                    "meaning": "低碳环保的出行方式",
                    "explanation": (
                        "「绿色」在环保语境中固定译作 green，如 green energy、green travel；"
                        "不宜译为 green-colored。"
                    ),
                    "example_en": "The city encourages green travel by expanding bike lanes.",
                    "example_zh": "该市通过扩建自行车道鼓励绿色出行。",
                },
            ],
        },
    ],
}


ARTICLE_URBAN_GREEN_SPACE = {
    "slug": "urban-green-space",
    "title": "城市里的绿色空间",
    "subtitle": "有限的土地，如何容纳更多自然",
    "summary": (
        "城市绿地既是景观，也是公共健康基础设施。本文讨论土地紧张条件下"
        "增加绿化的现实困境与创新做法，语言难度接近六级，适合练习长句拆分。"
    ),
    "category": ArticleCategory.ECOLOGY_ENVIRONMENT,
    "level": ArticleLevel.CET6_ADVANCED,
    "estimated_minutes": 11,
    "sentences": [
        {
            "paragraph": 0,
            "zh": "城市公园为居民提供了接触自然的机会。",
            "en": "Urban parks offer residents the chance to get close to nature.",
            "explanation": (
                "「为……提供」用 offer sb. sth. 双宾语结构，比 provide sb. with sth. 简洁；"
                "「接触自然」用 get close to nature。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "offer",
                    "zh": "提供",
                    "pos": "动词",
                    "meaning": "提供、给予",
                    "explanation": (
                        "offer 可接双宾语 offer sb. sth.；"
                        "provide 则需用 provide sb. with sth.，两者搭配不可混用。"
                    ),
                    "example_en": "The program offers students the chance to study abroad.",
                    "example_zh": "该项目为学生提供出国学习的机会。",
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "get close to nature",
                    "zh": "接触自然",
                    "pos": "动词短语",
                    "meaning": "亲近自然、接触自然",
                    "explanation": (
                        "「接触自然」的常用表达是 get close to nature 或 connect with nature，"
                        "不宜直译为 touch nature。"
                    ),
                    "example_en": "City dwellers need places to get close to nature.",
                    "example_zh": "城市居民需要能够亲近自然的场所。",
                },
            ],
        },
        {
            "paragraph": 0,
            "zh": "在建筑密集的城区中，一片绿地往往能显著改善人们的心情。",
            "en": (
                "In densely built areas, a patch of green space can often noticeably "
                "improve people's mood."
            ),
            "explanation": (
                "「建筑密集的」用 densely built 作前置定语；"
                "「显著改善」用 noticeably improve，比 obviously improve 更贴切。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "In densely built areas",
                    "zh": "在建筑密集的城区中",
                    "pos": "介词短语",
                    "meaning": "在建筑密度高的区域",
                    "explanation": (
                        "「密集的」用副词 densely 修饰过去分词 built，构成复合定语；"
                        "area 在此指城区，比 district 更宽泛。"
                    ),
                    "example_en": "Green roofs are common in densely built areas.",
                    "example_zh": "绿色屋顶在建筑密集的区域很常见。",
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "a patch of green space",
                    "zh": "一片绿地",
                    "pos": "名词短语",
                    "meaning": "一小块绿地",
                    "explanation": (
                        "patch 指「小块土地」，比 piece 更具体；"
                        "green space 是不可数搭配，指城市中的绿化空间。"
                    ),
                    "example_en": "They turned an empty lot into a small patch of green space.",
                    "example_zh": "他们把一块空地改造成了小片绿地。",
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": "然而，城市土地资源有限，绿地的建设常常面临压力。",
            "en": (
                "However, urban land resources are limited, and the construction of "
                "green space often faces pressure."
            ),
            "explanation": (
                "汉语原句是两个短句的「意合」结构，中间的逻辑关系靠语序暗示。"
                "英译时用 and 连接两个并列分句，把隐含关系显性化。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.SENTENCE_PATTERN,
                    "en": "are limited, and the construction of green space often faces",
                    "zh": "有限，绿地的建设常常面临",
                    "pos": "句型",
                    "meaning": "用 and 连接两个并列分句",
                    "explanation": (
                        "汉语流水句英译时，常用 and / while / but 等并列连词"
                        "把短句合并，避免逐句对应造成的碎片化。"
                    ),
                    "example_en": "Resources are limited, and the demand keeps growing.",
                    "example_zh": "资源有限，而需求却在不断增长。",
                }
            ],
        },
        {
            "paragraph": 1,
            "zh": "如何在有限的土地上增加绿化，是许多城市共同面对的问题。",
            "en": "How to add greenery on limited land is a problem shared by many cities.",
            "explanation": (
                "「如何……」用 how to do 不定式短语作主语，谓语用单数 is；"
                "「共同面对的」用过去分词短语 shared by 作后置定语。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "How to add greenery on limited land",
                    "zh": "如何在有限的土地上增加绿化",
                    "pos": "名词性短语",
                    "meaning": "在有限土地上增加绿化的方式",
                    "explanation": (
                        "how to do 结构可作主语、宾语或表语，作主语时谓语用单数；"
                        "greenery 是不可数名词，指绿植总体。"
                    ),
                    "example_en": "How to balance work and study is a common question.",
                    "example_zh": "如何平衡工作与学习是一个常见问题。",
                },
                {
                    "type": AnnotationType.SENTENCE_PATTERN,
                    "en": "is a problem shared by many cities",
                    "zh": "是许多城市共同面对的问题",
                    "pos": "句型",
                    "meaning": "是……共同面临的问题（过去分词作后置定语）",
                    "explanation": (
                        "「共同面对的」不宜译成 which many cities face together，"
                        "用过去分词短语 shared by many cities 更简洁，"
                        "且避免定语从句过长。"
                    ),
                    "example_en": "Traffic jam is a problem shared by most big cities.",
                    "example_zh": "交通拥堵是大多数大城市共同面临的问题。",
                },
            ],
        },
        {
            "paragraph": 2,
            "zh": "一些城市开始利用屋顶和墙体种植植物。",
            "en": "Some cities have begun to grow plants on rooftops and walls.",
            "explanation": (
                "「开始做某事」用 begin to do；这里用现在完成时 have begun，"
                "强调这一做法已经出现并延续。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "rooftops",
                    "zh": "屋顶",
                    "pos": "名词",
                    "meaning": "屋顶、房顶",
                    "explanation": (
                        "rooftop 特指建筑物顶部可供使用的平面，"
                        "与 roof（泛指屋顶结构）略有区别。"
                    ),
                    "example_en": "They installed solar panels on the rooftops.",
                    "example_zh": "他们在屋顶安装了太阳能板。",
                }
            ],
        },
        {
            "paragraph": 2,
            "zh": "这种做法虽然成本较高，但能有效缓解城市热岛效应。",
            "en": (
                "Although this approach is costly, it can effectively ease the urban "
                "heat island effect."
            ),
            "explanation": (
                "「虽然……但……」在英语中只保留 although，主句不再加 but，"
                "这是中国学生最容易犯的中式英语错误之一。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.SENTENCE_PATTERN,
                    "en": "Although this approach is costly, it can effectively ease",
                    "zh": "虽然成本较高，但能有效缓解",
                    "pos": "句型",
                    "meaning": "虽然……但是……（让步状语从句）",
                    "explanation": (
                        "英语中 although 与 but 不能同时出现："
                        "要么 Although ..., 主句；要么 主句, but ...。"
                    ),
                    "example_en": "Although the method is simple, it works well.",
                    "example_zh": "这种方法虽然简单，但效果很好。",
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "the urban heat island effect",
                    "zh": "城市热岛效应",
                    "pos": "名词短语",
                    "meaning": "城市气温高于周边郊区的现象",
                    "explanation": (
                        "「热岛效应」是专业术语，固定译作 heat island effect，"
                        "前面加 urban 限定，冠词 the 不可省略。"
                    ),
                    "example_en": "More trees can reduce the urban heat island effect.",
                    "example_zh": "增加树木可以缓解城市热岛效应。",
                },
            ],
        },
    ],
}


ARTICLES: list[dict] = [
    ARTICLE_TRADITIONAL_FESTIVALS,
    ARTICLE_HIGH_SPEED_RAIL,
    ARTICLE_URBAN_GREEN_SPACE,
]
