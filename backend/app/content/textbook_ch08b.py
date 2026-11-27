"""教材配套素材 · 第 8 章 Culinary Culture（饮食文化）· 茶。

转录说明
--------
英文取自批注版 P180—P183，中文取自译文本同页（文字层），OCR 后逐句校订。
本文件承接 ``textbook_ch08.py``，收录茶文化三篇：茶的地位与分类、六大茶类细说、奉茶之礼与白族三道茶。

原书译文的三处问题已处理：

* ``plum`` 译成「李子」，在窨茶语境下应为「梅花」（腊梅窨茶），已订正；
* 「白毫银珍」为「白毫银针」的形近误植，已订正；
* 产地一句原书作「福建、广东和台湾」，按我国出版规范补为「福建、广东和中国台湾」。
"""

from __future__ import annotations

from app.models.article import (
    AnnotationType,
    ArticleCategory,
    ArticleLevel,
    ContentSourceType,
)

TEXTBOOK_LABEL = "转录自教材《中国文化概况》（批注版·英汉对照）第 8 章，教材配套素材，非历年真题"


ARTICLE_TEA_BASICS = {
    "slug": "textbook-ch08-tea-basics",
    "title": "茶：从「柴米油盐酱醋茶」说起",
    "subtitle": "《中国文化概况》第 8 章 · 茶文化（一）",
    "summary": (
        "中国人把茶和柴米油盐并列，说明它从来不是饮品，而是生活本身。"
        "本篇从这句俗语讲到六大茶类的划分依据，再用绿茶作范例，"
        "练「最高级并列」「分词作状语」和茶名音译。"
    ),
    "category": ArticleCategory.TRADITIONAL_CULTURE,
    "level": ArticleLevel.CET4_ADVANCED,
    "estimated_minutes": 14,
    "source_type": ContentSourceType.TEXTBOOK,
    "source_label": TEXTBOOK_LABEL,
    "sentences": [
        {
            "paragraph": 0,
            "zh": "中国有丰富而精致的茶文化。",
            "en": "China has a rich and sophisticated tea culture.",
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "sophisticated",
                    "zh": "精致",
                    "pos": "adj.",
                    "meaning": "精致的，讲究的，复杂精妙的",
                    "explanation": (
                        "sophisticated 修饰文化、技艺时指「积淀深厚、层次丰富」，"
                        "不是「世故的」；修饰人时才带贬义。"
                    ),
                },
            ],
        },
        {
            "paragraph": 0,
            "zh": (
                "中国人有句俗话说：「家里有七样东西：柴、米、油、盐、酱、醋、茶」。"
                "从这句话中可以看出，茶在中国人的日常生活中扮演着重要的角色。"
            ),
            "en": (
                'The Chinese have a common saying, "Seven things in the house: firewood, '
                'rice, oil, salt, soy sauce, vinegar and tea." From this saying, it can be seen '
                "that tea plays an important role in Chinese people's daily life."
            ),
            "explanation": (
                "「开门七件事」是中文里极熟的俗语，英文没有对应说法，只能直译七样东西再补一句解释。"
                "注意「酱」在这里是酱油（soy sauce），不是 sauce。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "a common saying",
                    "zh": "有句俗话说",
                    "meaning": "一句俗话，常言道",
                    "explanation": (
                        "saying 指「谚语、俗话」；as the saying goes（常言道）是固定搭配，"
                        "写作中可用来引出引语。"
                    ),
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "it can be seen that",
                    "zh": "可以看出",
                    "meaning": "由此可见，可以看出",
                    "explanation": (
                        "形式主语 it + 被动结构，是说明文里的过渡句；"
                        "同类 it is obvious that、it should be noted that。"
                    ),
                },
            ],
        },
        {
            "paragraph": 0,
            "zh": "众所周知，中国是最早种茶、产茶、饮茶的国家。饮茶已成为中国人的日常习惯。",
            "en": (
                "It is universally acknowledged that China is the first country to grow, "
                "produce and drink tea. Drinking tea has become a daily habit of Chinese people."
            ),
            "annotations": [
                {
                    "type": AnnotationType.SENTENCE_PATTERN,
                    "en": "It is universally acknowledged that",
                    "zh": "众所周知",
                    "meaning": "众所周知，普遍认为",
                    "explanation": (
                        "比 it is well known that 更正式，四六级写作开头句的常用模板。"
                        "universally 意为「普遍地」，不能换成 university。"
                    ),
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "the first country to grow, produce and drink tea",
                    "zh": "最早种茶、产茶、饮茶的国家",
                    "meaning": "第一个种茶、制茶、饮茶的国家",
                    "explanation": (
                        "序数词（the first / last / only）后用不定式作定语，"
                        "不能写成 the first country which grows；三个动词并列共用 to。"
                    ),
                },
            ],
        },
        {
            "paragraph": 0,
            "zh": "泡茶和饮茶的艺术，经过不同朝代的演变，现在的重点是泡茶的方法、茶具和服务礼仪。",
            "en": (
                "The art of tea making and drinking, after evolving through different "
                "dynasties, now focuses on the method of brewing tea, the drinking utensils and "
                "the serving etiquette."
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "after evolving through different dynasties",
                    "zh": "经过不同朝代的演变",
                    "meaning": "在历经不同朝代演变之后",
                    "explanation": (
                        "介词 after + 动名词，作插入成分挂在主语后；"
                        "若改成从句 after it evolved …，句子会变得笨重。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "brewing tea",
                    "zh": "泡茶的方法",
                    "pos": "v.",
                    "meaning": "泡（茶），冲泡",
                    "explanation": (
                        "brew 专用于茶、咖啡、啤酒的「冲泡/酿制」；"
                        "泡茶也可说 make tea，但 brew 更专业。"
                    ),
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": "虽然中国茶有几百个品种，但它们可以按其不同的生产工艺分为五类。",
            "en": (
                "Although there are hundreds of varieties of Chinese tea, they can be "
                "classified into five basic categories according to their different processing "
                "techniques."
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "classified into five basic categories",
                    "zh": "分为五类",
                    "meaning": "被划分为五个基本类别",
                    "explanation": (
                        "classify A into B（把 A 分成 B）；分类依据用 according to / by / on the "
                        "basis of 引出。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "processing techniques",
                    "zh": "生产工艺",
                    "pos": "n.",
                    "meaning": "加工工艺，制作工艺",
                    "explanation": (
                        "processing 指「加工处理」，technique 指「技艺、手法」；"
                        "工艺也可译 craftsmanship，但侧重手工。"
                    ),
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": "这五种茶分别是绿茶、红茶、乌龙茶、砖茶和花茶。少数几种是白茶和黄茶。",
            "en": (
                "The five types are green tea, black tea, oolong tea, compressed tea, and "
                "scented tea. Some minor types are white tea and yellow tea."
            ),
            "explanation": (
                "这里有个经典陷阱：中文的「红茶」不是 red tea，而是 black tea——"
                "英国人按茶叶颜色命名，中国人按茶汤颜色命名，两套命名逻辑不同。"
                "同理「砖茶」译 compressed tea（压制茶），「花茶」译 scented tea（窨香茶）。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "black tea",
                    "zh": "红茶",
                    "pos": "n.",
                    "meaning": "红茶",
                    "explanation": (
                        "固定译法，不能写成 red tea。若确实要指「红色的茶汤」，"
                        "应说 the reddish tea liquid。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "compressed tea",
                    "zh": "砖茶",
                    "pos": "n.",
                    "meaning": "紧压茶，砖茶",
                    "explanation": (
                        "compressed 意为「压紧的」；砖茶、饼茶、沱茶都属紧压茶，"
                        "英文统称 compressed tea。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "scented tea",
                    "zh": "花茶",
                    "pos": "n.",
                    "meaning": "花茶，窨制茶",
                    "explanation": (
                        "scented 指「用花香熏制的」，不是「有香味的」；"
                        "茉莉花茶即 jasmine scented tea。"
                    ),
                },
            ],
        },
        {
            "paragraph": 2,
            "zh": "绿茶未经发酵，是所有中国茶中最天然的一种。它被称为绿茶，是因为茶汤和茶叶呈绿色。",
            "en": (
                "Green tea, which is unfermented, is the most natural of all types of Chinese "
                "tea. It's called green tea because the tea liquid and tea leaves are greenish."
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "unfermented",
                    "zh": "未经发酵",
                    "pos": "adj.",
                    "meaning": "未发酵的",
                    "explanation": (
                        "否定前缀 un- + fermented。同族：semi-fermented（半发酵）、"
                        "post-fermented（后发酵）、non-fermented。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "greenish",
                    "zh": "呈绿色",
                    "pos": "adj.",
                    "meaning": "略带绿色的",
                    "explanation": (
                        "-ish 后缀表「略带某种颜色/性质」，如 reddish（微红的）、"
                        "yellowish（发黄的）。"
                    ),
                },
            ],
        },
        {
            "paragraph": 2,
            "zh": "与其他类型的中国茶相比，它的药用价值最高，咖啡因含量最低。它可以帮助人们清内热。",
            "en": (
                "Compared with other types of Chinese tea, it has the most medicinal value and "
                "the least caffeine content. It can help people reduce their inner heat."
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "the most medicinal value and the least caffeine content",
                    "zh": "药用价值最高，咖啡因含量最低",
                    "meaning": "最高药用价值与最低咖啡因含量",
                    "explanation": (
                        "两个最高级并列，各自带 the，不可共用；"
                        "most / least 分别对应「最多」「最少」，读题时别只看 most。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "inner heat",
                    "zh": "内热",
                    "pos": "n.",
                    "meaning": "内热，上火",
                    "explanation": (
                        "中医「上火」的常见译法有 inner heat、internal heat，"
                        "口语也直接说 shanghuo（拼音借用）。"
                    ),
                },
            ],
        },
        {
            "paragraph": 2,
            "zh": "绿茶历史最悠久，如今产区和产量都居首位。",
            "en": (
                "Green tea has the longest history with now the broadest production area and "
                "largest production volume."
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "production volume",
                    "zh": "产量",
                    "pos": "n.",
                    "meaning": "产量",
                    "explanation": (
                        "volume 在产业语境中指「总量」，如 sales volume（销量）、"
                        "traffic volume（交通量）。"
                    ),
                },
            ],
        },
        {
            "paragraph": 2,
            "zh": "各种绿茶中最有名的是浙江的西湖龙井、安徽的黄山毛峰、江苏的碧螺春和江西的庐山云雾。",
            "en": (
                "The most famous among various types of green tea are longjing of West Lake in "
                "Zhejiang province, maofeng of Mount Huangshan in Anhui province, biluochun "
                "produced in Jiangsu and yunwu from Mount Lushan in Jiangxi province."
            ),
            "explanation": (
                "中国名茶英译通行两条路：一是音译 + 产地（longjing of West Lake），"
                "二是意译（West Lake fish）。茶名用音译更稳，因为意译会丢掉品种信息。"
                "注意此处是倒装句：表语 The most famous 前置，主语是四个茶名。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "longjing of West Lake",
                    "zh": "西湖龙井",
                    "pos": "n.",
                    "meaning": "西湖龙井（绿茶名品）",
                    "explanation": (
                        "茶名音译时首字母小写、不斜体，产地用 of 引出；"
                        "同类 biluochun、tieguanyin 均按此处理。"
                    ),
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "The most famous among various types of green tea are",
                    "zh": "各种绿茶中最有名的是",
                    "meaning": "……中最有名的是……",
                    "explanation": (
                        "表语前置的倒装，主语在后；翻译时若照搬语序会显得别扭，"
                        "中文习惯「最有名的是 A、B、C」。"
                    ),
                },
            ],
        },
    ],
}


ARTICLE_TEA_TYPES = {
    "slug": "textbook-ch08-tea-types",
    "title": "六大茶类：红茶、乌龙、砖茶与花茶",
    "subtitle": "《中国文化概况》第 8 章 · 茶文化（二）",
    "summary": (
        "为什么红茶叫 black tea？乌龙为什么「绿叶红镶边」？砖茶能存几十年是怎么回事？"
        "本篇按发酵程度把六大茶类讲透，是茶文化话题里信息密度最高的一段。"
    ),
    "category": ArticleCategory.TRADITIONAL_CULTURE,
    "level": ArticleLevel.CET6_ADVANCED,
    "estimated_minutes": 16,
    "source_type": ContentSourceType.TEXTBOOK,
    "source_label": TEXTBOOK_LABEL,
    "sentences": [
        {
            "paragraph": 0,
            "zh": (
                "绿茶和红茶的主要区别在于：绿茶在加工时不发酵，保持茶叶原有的色泽；"
                "而红茶是在烘烤前发酵。"
            ),
            "en": (
                "The main difference between green tea and black tea is that green tea keeps "
                "the original colour of tea leaves without fermentation when being processed, "
                "whereas black tea is fermented before being baked."
            ),
            "explanation": (
                "「A 和 B 的主要区别在于……」用 The main difference between A and B is that + 从句，"
                "这是对比类说明文最经济的句式，比 A differs from B in that 更好用。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.SENTENCE_PATTERN,
                    "en": "The main difference between green tea and black tea is that",
                    "zh": "绿茶和红茶的主要区别在于",
                    "meaning": "A 与 B 的主要区别在于……",
                    "explanation": (
                        "between A and B is that + 完整从句。注意 that 不能省，"
                        "否则 is 后直接跟句子会造成结构混乱。"
                    ),
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "when being processed",
                    "zh": "在加工时",
                    "meaning": "在被加工的过程中",
                    "explanation": (
                        "when + 现在分词被动式，省略了主语 it 和 be 动词；"
                        "完整形式为 when it is being processed。"
                    ),
                },
            ],
        },
        {
            "paragraph": 0,
            "zh": "红茶因茶汤和茶叶呈红黑色而得名。它味道甘甜，能助长阳气，也能消除体内的油腻。",
            "en": (
                "Black tea is so named because the tea liquid and tea leaves are reddish black. "
                "It tastes sweet and can facilitate the fostering of yang energy and erase the "
                "greasiness in the human body."
            ),
            "annotations": [
                {
                    "type": AnnotationType.SENTENCE_PATTERN,
                    "en": "is so named because",
                    "zh": "而得名",
                    "meaning": "因……而得名",
                    "explanation": (
                        "so named 是「如此命名」的固定说法，后接 because 从句说明原因；"
                        "同类 so called because。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "erase the greasiness",
                    "zh": "消除体内的油腻",
                    "pos": "v.",
                    "meaning": "去除油腻",
                    "explanation": (
                        "erase 本义「擦除」，此处引申为「消除」；"
                        "油腻也可用 greasiness / oiliness，前者更强调口感。"
                    ),
                },
            ],
        },
        {
            "paragraph": 0,
            "zh": "最好的红茶是安徽的祁红、云南的滇红、江苏的苏红、四川的川红和湖南的湖红。",
            "en": (
                "The best types of black tea are qihong tea of Anhui, dianhong tea of Yunnan, "
                "suhong tea of Jiangsu, chuanhong tea of Sichuan and huhong tea of Hunan."
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "qihong tea of Anhui",
                    "zh": "安徽的祁红",
                    "pos": "n.",
                    "meaning": "祁红（祁门红茶）",
                    "explanation": (
                        "「祁红」取地名首字 + 红，音译为 qihong；"
                        "同类 dianhong（滇红）、suhong（苏红）都是「产地简称 + hong」。"
                    ),
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": "从某种意义上说，乌龙茶介于绿茶和红茶之间，因为它是半发酵的。",
            "en": (
                "Oolong tea sits half way between green tea and black tea in the sense that it's "
                "semi-fermented."
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "sits half way between",
                    "zh": "介于绿茶和红茶之间",
                    "meaning": "处于……之间（居中）",
                    "explanation": (
                        "sit half way between A and B 是地道的「居中」表达，"
                        "比 be between 更形象；同类 fall midway between。"
                    ),
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "in the sense that",
                    "zh": "从某种意义上说",
                    "meaning": "在……意义上，即",
                    "explanation": (
                        "用于对前句作限定性解释，后接完整从句；"
                        "它与 in a sense（在某种程度上）不同，后者不接从句。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "semi-fermented",
                    "zh": "半发酵",
                    "pos": "adj.",
                    "meaning": "半发酵的",
                    "explanation": (
                        "前缀 semi- 表「一半、部分」，如 semi-final（半决赛）、"
                        "semi-automatic（半自动）。"
                    ),
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": (
                "典型的乌龙茶叶片中间呈绿色、边缘呈红色，这是软化工艺造成的。"
                "乌龙茶是著名的功夫茶冲泡法所选用的茶。它的香气从清淡到中等不等。"
            ),
            "en": (
                "Typical oolong tea leaves are green in the middle and red on the edges as a "
                "result of being softened. Oolong tea is the chosen tea for the famous gong fu "
                "tea brewing process. Its aroma ranges from mild to medium."
            ),
            "explanation": (
                "「绿叶红镶边」是乌龙茶最直观的辨识特征，英文用 green in the middle and red on the "
                "edges，靠介词 in / on 区分「内部」与「边缘」。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "as a result of being softened",
                    "zh": "这是软化工艺造成的",
                    "meaning": "由于被软化",
                    "explanation": (
                        "as a result of + 名词/动名词；此处用 being softened 是因为主语 leaves "
                        "是被软化的对象，需用被动式动名词。"
                    ),
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "ranges from mild to medium",
                    "zh": "从清淡到中等不等",
                    "meaning": "在……之间浮动",
                    "explanation": (
                        "range from A to B 表「在 A 到 B 之间变化」，"
                        "常用于描述程度、价格、温度等连续区间。"
                    ),
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": "初学乌龙茶的人要小心：虽然它闻起来只是清淡到中等，茶劲却可能很足。",
            "en": (
                "Beginners of oolong tea should take care, as even though its flavour seems only "
                "mild to medium, the tea can be very strong."
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "Beginners of oolong tea should take care",
                    "zh": "初学乌龙茶的人要小心",
                    "meaning": "刚开始喝乌龙茶的人要当心",
                    "explanation": (
                        "take care 在此不是告别语「保重」，而是「当心、留神」；"
                        "后接 as 引导的原因从句。"
                    ),
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": "乌龙茶也因药用功效而备受青睐。福建、广东和中国台湾是这类茶的主要产区。",
            "en": (
                "Oolong tea is also favoured for its medicinal functions. Fujian, Guangdong and "
                "Taiwan of China are the major producers of this kind of tea."
            ),
            "explanation": (
                "原文只列三地地名，按我国出版规范，行文中涉及台湾时统一写作「中国台湾」，"
                "英文相应补 of China，避免被读成并列的国家。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "is also favoured for",
                    "zh": "备受青睐",
                    "meaning": "因……而受喜爱",
                    "explanation": (
                        "be favoured for / by；favour 作动词表「偏爱」，"
                        "名词 favourite 即由此而来。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "major producers",
                    "zh": "主要产区",
                    "pos": "n.",
                    "meaning": "主要生产地/生产国",
                    "explanation": (
                        "producer 指「生产地、生产国」，也可指厂商；"
                        "译「产区」比「生产者」更贴合农产品语境。"
                    ),
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": (
                "乌龙茶按发酵程度可分为轻、中、重三个等级。轻发酵乌龙香气高扬、精细度高，"
                "泡出的茶汤呈金黄色。"
            ),
            "en": (
                "Oolong tea can be classified into three grades based on its light, medium or "
                "heavy fermentation. Lightly fermented oolong tea has the characteristics of "
                "strong aroma and high refinement, making a golden-coloured drink."
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "based on its light, medium or heavy fermentation",
                    "zh": "按发酵程度可分为轻、中、重三个等级",
                    "meaning": "依据轻、中、重发酵程度",
                    "explanation": (
                        "based on 分词短语作状语，逻辑主语与主句一致；"
                        "「发酵程度」也可简作 by fermentation degree。"
                    ),
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "making a golden-coloured drink",
                    "zh": "泡出的茶汤呈金黄色",
                    "meaning": "从而泡出金黄色的茶汤",
                    "explanation": (
                        "现在分词作结果状语，相当于 which makes …；"
                        "这类「主句 + 分词」结构能让长句保持单句形态。"
                    ),
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": (
                "中度发酵的乌龙包括铁观音，它色泽褐黄，滋味稳定。重发酵乌龙呈橙色，"
                "带有熟果的甜香。"
            ),
            "en": (
                "Medium fermented oolong tea includes tieguanyin. It is brown in colour and "
                "steady in taste. Heavily fermented oolong tea is orange-coloured with the "
                "sweetness and fragrance of ripe fruits."
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "tieguanyin",
                    "zh": "铁观音",
                    "pos": "n.",
                    "meaning": "铁观音（乌龙茶名品）",
                    "explanation": (
                        "音译不意译。若意译成 Iron Goddess of Mercy，读者反而不认识，"
                        "茶名一律音译 + 必要时加注释。"
                    ),
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "orange-coloured with the sweetness and fragrance of ripe fruits",
                    "zh": "呈橙色，带有熟果的甜香",
                    "meaning": "呈橙色，带熟果的甜香",
                    "explanation": (
                        "with 短语补充特征，是描写感官体验的通用结构："
                        "形容词 + with the + 名词 + of + 具体事物。"
                    ),
                },
            ],
        },
        {
            "paragraph": 2,
            "zh": "砖茶是把蒸过的茶叶压入砖、饼、柱等模具制成的，可以存放数年乃至数十年。陈年砖茶味道醇和。",
            "en": (
                "Compressed tea is made by compressing steamed tea leaves into molds such as "
                "bricks, cakes, columns, etc. Compressed tea can be stored for years or even "
                "decades. Aged compressed tea has a gentle flavour."
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "is made by compressing",
                    "zh": "压入砖、饼、柱等模具制成",
                    "meaning": "通过压制……制成",
                    "explanation": (
                        "be made by + 动名词强调「工艺手段」，be made of / from 强调「材料来源」，"
                        "三者不可混用。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "Aged compressed tea",
                    "zh": "陈年砖茶",
                    "pos": "adj.",
                    "meaning": "陈化的，年份久的",
                    "explanation": (
                        "aged 作形容词指「陈年的」，如 aged wine（陈酿）、aged cheese；"
                        "此处不是「年老的」。"
                    ),
                },
            ],
        },
        {
            "paragraph": 2,
            "zh": (
                "中国花茶是独特的品类，把玫瑰、茉莉、兰花、梅花等花与茶叶混合，"
                "茶叶多为绿茶，也掺有红茶或乌龙茶。二者精细拼合后密封一段时间，让花香渗入茶叶。"
                "中国花茶有轻至中香与中至浓香之分。"
            ),
            "en": (
                "Chinese scented tea is a unique category. It is a mixture of flowers such as "
                "rose, jasmine, orchid, and plum and tea leaves, mostly green but also with "
                "elements of black or oolong tea. The two are finely blended and sealed for a "
                "time to let the sweet scent of flowers pervade tea leaves. Chinese scented tea "
                "has light-to-medium aroma and medium-to-strong aroma."
            ),
            "explanation": (
                "原书把 plum 译成「李子」，但在窨茶语境里 plum 指腊梅（梅花），"
                "此处按工艺常识订正为「梅花」。"
                "「二者」指花与茶，英文用 The two 承接，避免重复 the flowers and the tea leaves。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "finely blended",
                    "zh": "精细拼合",
                    "meaning": "精细混合、拼配",
                    "explanation": (
                        "blend 指「混合（尤指茶、酒、烟草的拼配）」，"
                        "花茶的「窨制」核心动作就是 blend + seal。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "pervade tea leaves",
                    "zh": "渗入茶叶",
                    "pos": "v.",
                    "meaning": "弥漫，渗透",
                    "explanation": (
                        "pervade 是及物动词，直接接场所或物体，不用 pervade in；"
                        "同义表达 spread through、infuse into。"
                    ),
                },
            ],
        },
        {
            "paragraph": 2,
            "zh": "白茶是不经烘烤、不经揉捻的茶，香气自然。著名品种有白毫银针和白牡丹。",
            "en": (
                "White tea is non-roasted and non-rubbed tea with natural fragrance. Famous "
                "varieties include baihao yinzhen and baimudan."
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "non-roasted and non-rubbed",
                    "zh": "不经烘烤、不经揉捻",
                    "pos": "adj.",
                    "meaning": "不烘不揉的",
                    "explanation": (
                        "双重否定前缀 non- 表示「不经……处理」，是描述工艺最简单的方式；"
                        "rub 在制茶中指「揉捻」。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "baihao yinzhen",
                    "zh": "白毫银针",
                    "pos": "n.",
                    "meaning": "白毫银针（白茶名品）",
                    "explanation": (
                        "原书此处误植为「白毫银珍」，已订正。茶名音译，不拆词意译。"
                    ),
                },
            ],
        },
        {
            "paragraph": 2,
            "zh": "黄茶有黄色的叶片和黄色的茶汤，是中国茶中不常见的一类。滋味温和爽口。",
            "en": (
                "Yellow tea has yellow leaves and yellow tea colour. It's an uncommon class of "
                "Chinese tea. The flavour is mild and refreshing."
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "an uncommon class",
                    "zh": "不常见的一类",
                    "pos": "n.",
                    "meaning": "少见的一类",
                    "explanation": (
                        "uncommon（少见的）与 uncommon 的反义 common 相对，"
                        "程度弱于 rare，不宜译成「稀有」。"
                    ),
                },
            ],
        },
    ],
}


ARTICLE_TEA_ETIQUETTE = {
    "slug": "textbook-ch08-tea-etiquette",
    "title": "奉茶之礼与白族三道茶",
    "subtitle": "《中国文化概况》第 8 章 · 茶文化（三）",
    "summary": (
        "「酒满杯，茶半杯」——七个字讲的是分寸；「剩下的三分盛的是情意」——一句话讲的是人情。"
        "本篇从斟茶规矩讲到白族三道茶，适合练习分数表达与文化意译。"
    ),
    "category": ArticleCategory.TRADITIONAL_CULTURE,
    "level": ArticleLevel.CET4_ADVANCED,
    "estimated_minutes": 12,
    "source_type": ContentSourceType.TEXTBOOK,
    "source_label": TEXTBOOK_LABEL,
    "sentences": [
        {
            "paragraph": 0,
            "zh": (
                "中国有以茶待客的习俗。端上一杯茶不仅仅是一种礼貌，"
                "它是团聚的象征，是分享美好事物的方式，也是向客人表示尊重的方式。"
            ),
            "en": (
                "China has a custom of serving guests with tea. Serving a cup of tea is more "
                "than mere politeness. It is a symbol of togetherness, a sharing of something "
                "enjoyable, and a way of showing respect to guests."
            ),
            "explanation": (
                "三个并列表语（a symbol / a sharing / a way）都带不定冠词，构成排比，"
                "翻译时中文也要保持三个「是……的象征／方式」，否则气势会散。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "more than mere politeness",
                    "zh": "不仅仅是一种礼貌",
                    "meaning": "不止是礼貌而已",
                    "explanation": (
                        "more than + 名词 = 「不只是」，mere 加强「仅仅」的语气；"
                        "注意 more than 后接名词时不表示比较。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "a symbol of togetherness",
                    "zh": "团聚的象征",
                    "pos": "n.",
                    "meaning": "团聚、相聚的状态",
                    "explanation": (
                        "togetherness 是不可数名词，指「相聚的温暖状态」，"
                        "比 gathering（聚会活动）更抽象、更带情感。"
                    ),
                },
            ],
        },
        {
            "paragraph": 0,
            "zh": "泡茶之前，应先询问客人的喜好。水不能太烫，否则会烫到客人。",
            "en": (
                "You should ask for the preference of the guest before making tea. The water "
                "should not be too hot or it will scald the guest."
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "ask for the preference of the guest",
                    "zh": "询问客人的喜好",
                    "meaning": "问客人偏好什么",
                    "explanation": (
                        "preference 后接 for：preference for green tea（偏好绿茶）；"
                        "动词 prefer 则是 prefer A to B。"
                    ),
                },
                {
                    "type": AnnotationType.SENTENCE_PATTERN,
                    "en": "or it will scald the guest",
                    "zh": "否则会烫到客人",
                    "meaning": "祈使/建议句 + or + 结果：否则就会……",
                    "explanation": (
                        "此处 or 不是「或者」，而是「否则」，相当于 otherwise；"
                        "同类 Hurry up, or we'll be late。"
                    ),
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": (
                "倒茶时要遵守「酒满杯，茶半杯」的原则。按习俗，主人只把茶杯倒到七分满，"
                "据说剩下的三分盛的是友情与情意。"
            ),
            "en": (
                'When you pour tea, the rule of "full cup for wine and half cup for tea" should '
                "be observed. Custom dictates that a host will only fill a teacup to "
                "seven-tenths of its capacity. It is said that the other three-tenths will be "
                "filled with friendship and affection."
            ),
            "explanation": (
                "「七分满」不能用 seventy percent（那是百分比），要用分数 seven-tenths；"
                "「三分」对应 three-tenths。英语分数表达是翻译中的常见盲点。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "full cup for wine and half cup for tea",
                    "zh": "酒满杯，茶半杯",
                    "meaning": "酒要斟满，茶只斟半杯",
                    "explanation": (
                        "四字对偶用 for 结构并列，保持对称；"
                        "直译比意译更能保留这条谚语的分寸感。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "Custom dictates that",
                    "zh": "按习俗",
                    "pos": "v.",
                    "meaning": "习俗规定……",
                    "explanation": (
                        "dictate 此处意为「（规则、习俗）规定」，后接 that 从句用陈述语气；"
                        "同类 Tradition has it that（相传）。"
                    ),
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "seven-tenths of its capacity",
                    "zh": "七分满",
                    "meaning": "容量的十分之七",
                    "explanation": (
                        "分数用序数词复数：three-tenths、two-thirds；"
                        "「七分满」即 fill a cup to seven-tenths of its capacity。"
                    ),
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": "客人接过茶时至少要喝一口，这在中国人看来是有礼貌的表现。",
            "en": (
                "When offered tea, the guest should take a sip at least, which is considered "
                "polite by the Chinese."
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "take a sip at least",
                    "zh": "至少要喝一口",
                    "pos": "n.",
                    "meaning": "抿一口",
                    "explanation": (
                        "sip 指「小口喝」，gulp 是「大口吞」；"
                        "「喝一口」也可说 take a taste / have a mouthful。"
                    ),
                },
                {
                    "type": AnnotationType.SENTENCE_PATTERN,
                    "en": "which is considered polite",
                    "zh": "是有礼貌的表现",
                    "meaning": "非限制性定语从句，指代前面的整个行为",
                    "explanation": (
                        "which 指代「至少喝一口」这件事，不是指某个名词；"
                        "非限制性从句前必须有逗号。"
                    ),
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": "另外，要确保茶壶的壶嘴不朝向任何人，正确做法是让它朝向桌子外侧。",
            "en": (
                "Moreover, make sure that the spout of the teapot is not facing anyone. The "
                "proper way is to direct it outwards from the table."
            ),
            "annotations": [
                {
                    "type": AnnotationType.SENTENCE_PATTERN,
                    "en": "make sure that",
                    "zh": "要确保",
                    "meaning": "确保、务必使",
                    "explanation": (
                        "make sure that + 从句，从句用现在时表将来；"
                        "同类 see to it that、ensure that。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "the spout of the teapot",
                    "zh": "茶壶的壶嘴",
                    "pos": "n.",
                    "meaning": "壶嘴，喷嘴",
                    "explanation": (
                        "spout 指容器出水的嘴；水壶、茶壶通用。"
                        "「壶嘴不能对着人」是中式待客的忌讳，源于「壶嘴指人＝不敬」。"
                    ),
                },
            ],
        },
        {
            "paragraph": 2,
            "zh": (
                "三杯茶是白族的著名习俗，在一定程度上能反映中国茶文化。"
                "客人会受到这一温暖而独特的仪式迎接：献上三杯茶。"
            ),
            "en": (
                "Three cups of tea, the famous custom of the Bai ethnic group, can reflect "
                "Chinese tea culture to some extent. Visitors are greeted with this warm and "
                "unique ceremony: they are offered three cups of tea."
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "the Bai ethnic group",
                    "zh": "白族",
                    "pos": "n.",
                    "meaning": "白族（中国少数民族）",
                    "explanation": (
                        "少数民族统一译 ethnic group，如 the Miao ethnic group；"
                        "ethnic 是「族群的」，不要用 race（种族）。"
                    ),
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "can reflect Chinese tea culture to some extent",
                    "zh": "在一定程度上能反映中国茶文化",
                    "meaning": "在某种程度上反映了中国茶文化",
                    "explanation": (
                        "to some extent 可前置也可后置；"
                        "reflect 后直接接宾语，不加 on（reflect on 意为「反思」）。"
                    ),
                },
            ],
        },
        {
            "paragraph": 2,
            "zh": (
                "第一杯茶用当地苦叶制成，味道很苦；第二杯由核桃、奶酪和糖制成，看起来像汤，"
                "喝起来是甜的；第三杯把花椒、生姜、肉桂与蜂蜜、苦茶混合，味道辛辣，回味明显。"
            ),
            "en": (
                "The first cup of tea, made from local bitter leaves, tastes very bitter. The "
                "second, made from walnuts, cheese and sugar, looks like soup and tastes sweet. "
                "The third cup, made by mixing Chinese prickly ash, ginger and cinnamon with "
                "honey and bitter tea, is pungent, with a distinct aftertaste."
            ),
            "explanation": (
                "三杯茶的写法完全平行：The first cup …, The second …, The third cup …，"
                "每句都用过去分词短语插入说明做法。翻译时要刻意保持这种排比，"
                "否则三段会散成三句无关的话。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "made by mixing",
                    "zh": "混合",
                    "meaning": "通过混合……制成",
                    "explanation": (
                        "be made by + 动名词表工艺；此处 mixing A with B 结构完整，"
                        "注意 with 引出被混合的另一方。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "with a distinct aftertaste",
                    "zh": "回味明显",
                    "pos": "n.",
                    "meaning": "余味，回味",
                    "explanation": (
                        "aftertaste 指咽下后的余味，可褒可贬；"
                        "形容好茶常用 a long-lasting aftertaste（回甘悠长）。"
                    ),
                },
            ],
        },
        {
            "paragraph": 2,
            "zh": "三杯茶象征人生旅途的三个阶段：历尽艰辛、品味人生的甘甜、回味苦与乐的经历。",
            "en": (
                "The three cups of tea are symbolic of the three stages of one's life journey: "
                "going through all kinds of hardships, exploring the joy of life, and recalling "
                "both bitter and happy experiences."
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "are symbolic of",
                    "zh": "象征",
                    "meaning": "是……的象征",
                    "explanation": (
                        "be symbolic of = symbolise，前者后接名词，后者直接带宾语；"
                        "注意 symbolic 与 symbolical 同义，但前者更常用。"
                    ),
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "going through all kinds of hardships",
                    "zh": "历尽艰辛",
                    "meaning": "经历种种艰难",
                    "explanation": (
                        "go through 表「经历（不好的事）」，hardship 可数，"
                        "常用复数；同类 endure / undergo hardships。"
                    ),
                },
            ],
        },
    ],
}


CH08_TEA_ARTICLES = [
    ARTICLE_TEA_BASICS,
    ARTICLE_TEA_TYPES,
    ARTICLE_TEA_ETIQUETTE,
]
