"""教材配套素材 · 第 8 章 Culinary Culture（饮食文化）。

转录说明
--------
正文取自 ``F:\\中国文化概况`` 下两份 PDF 的逐页对照（英文见批注版 P171—P177，
中文见译文本同页），OCR 结果已逐句校订：补回丢失的词间空格、剔除混入正文的
页眉（``Culinary Culture / CHAPTER 8 / A Glimpse of Chinese Culture``）与行间红字注释、
修正明显的识别错误（如「月脆」→「酥脆」、「煎窝汤」→「燕窝汤」）。

原书译文有三处明显笔误，按英文原文订正并在「翻译思路」中说明：

* ``all main food colours`` 被译成「食用色素」，实指菜肴颜色的搭配；
* 「各式各样的广东粥和汤的足够营养物质可以弥补……」成分残缺，改为主谓宾结构；
* 「广东可能是最常见的中国菜中国以外的地方菜系」语序错乱。

本篇收录第 8 章前四节：中国食物的特点（色香味、烹饪方法、阴阳与药膳）、八大菜系上下两篇。
茶、酒与餐桌礼仪见 ``textbook_ch08b.py``。
"""

from __future__ import annotations

from app.models.article import (
    AnnotationType,
    ArticleCategory,
    ArticleLevel,
    ContentSourceType,
)

TEXTBOOK_LABEL = "转录自教材《中国文化概况》（批注版·英汉对照）第 8 章，教材配套素材，非历年真题"


ARTICLE_FEATURES = {
    "slug": "textbook-ch08-features",
    "title": "饮食之道：色、香、味与烹饪方法",
    "subtitle": "《中国文化概况》第 8 章 · 中国食物的特点（一）",
    "summary": (
        "中餐凭什么被评判？「色香味」三个字背后是一整套标准，再加上十五种烹饪动作和七种味型。"
        "本篇适合练习「分类 + 定义」型说明文的翻译，也是烹饪类词汇最密集的一段。"
    ),
    "category": ArticleCategory.TRADITIONAL_CULTURE,
    "level": ArticleLevel.CET4_ADVANCED,
    "estimated_minutes": 14,
    "source_type": ContentSourceType.TEXTBOOK,
    "source_label": TEXTBOOK_LABEL,
    "sentences": [
        {
            "paragraph": 0,
            "zh": "一般来说，判断中国烹饪有三个基本标准，即色、香、味，其中味是最重要的。",
            "en": (
                "Generally speaking, there are three essential standards by which Chinese "
                "cooking is judged, namely, colour, aroma, and taste, with taste being the "
                "most important."
            ),
            "explanation": (
                "「判断……的标准」用 standards by which sth is judged，by which 引出被动结构，"
                "比 standards to judge 更书面；「其中味是最重要的」若再起一句会显得零碎，"
                "用 with taste being the most important 独立主格挂在句尾最省力。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "colour, aroma, and taste",
                    "zh": "色、香、味",
                    "pos": "n.",
                    "meaning": "色、香、味（中餐评判的三项标准）",
                    "explanation": (
                        "英文语序固定为 colour → aroma → taste，对应「色 → 香 → 味」，"
                        "不要按中文习惯调换成 taste first。"
                    ),
                },
                {
                    "type": AnnotationType.SENTENCE_PATTERN,
                    "en": "with taste being the most important",
                    "zh": "其中味是最重要的",
                    "meaning": "独立主格：with + 名词 + 现在分词，作补充说明",
                    "explanation": (
                        "可替换为非限制性定语从句 of which taste is the most important，"
                        "但独立主格更紧凑，适合长句收尾。"
                    ),
                },
            ],
        },
        {
            "paragraph": 0,
            "zh": "色不仅指食物的美丽颜色，还包括布局和设计。",
            "en": (
                "Colour refers not only to the beautiful colour of the food, but also to the "
                "layout and design."
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "refers not only to",
                    "zh": "不仅指",
                    "meaning": "不仅指（还指）",
                    "explanation": (
                        "not only … but also 连接两个介词短语时，第二个 to 不能省："
                        "refers not only to A but also to B。省略 to 是最常见的低级错误。"
                    ),
                },
            ],
        },
        {
            "paragraph": 0,
            "zh": "香指的是上菜时的香味和开胃的味道。",
            "en": (
                "Aroma refers to the fragrant and appetising smell of the dishes served on the "
                "table before eating."
            ),
            "explanation": (
                "「香味」和「开胃的味道」在中文里是并列的两个名词，英文用两个形容词共同修饰"
                "一个 smell 更自然；「上菜时」译成 served on the table before eating，"
                "把时间状语嵌进分词短语，避免句末堆状语。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "Aroma refers to",
                    "zh": "香指的是",
                    "pos": "n.",
                    "meaning": "aroma 指食物散发的香气",
                    "explanation": (
                        "aroma 比 smell 高级，专指令人愉悦的香气；三字标准因此写作 colour, aroma and taste。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "appetising",
                    "zh": "开胃的",
                    "pos": "adj.",
                    "meaning": "开胃的，诱人的",
                    "explanation": (
                        "英式拼写 appetising，美式 appetizing；同根名词 appetite（食欲）。"
                    ),
                },
            ],
        },
        {
            "paragraph": 0,
            "zh": "味觉不仅与品尝食物本身有关，还与对调味料和口感的欣赏有关。",
            "en": (
                "Taste is not only associated with tasting the food itself, but also with the "
                "appreciation of seasonings and texture."
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "is not only associated with",
                    "zh": "不仅与品尝食物本身有关",
                    "meaning": "不仅与……有关",
                    "explanation": (
                        "be associated with 后接动名词 tasting，与后面的 with the appreciation 保持平行，"
                        "这是 not only … but also 写作得分的要点。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "texture",
                    "zh": "口感",
                    "pos": "n.",
                    "meaning": "口感，质地",
                    "explanation": (
                        "指食物在口中的触感，如 firm texture（有嚼劲）、silky texture（顺滑）。"
                    ),
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": "地点和气候在烹饪中起着重要作用。",
            "en": "Locality and climate play an important role in cooking.",
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "play an important role in",
                    "zh": "起着重要作用",
                    "meaning": "在……中起重要作用",
                    "explanation": (
                        "四六级高频搭配。可替换为 be of great importance to，但后者更书面、"
                        "更适合议论而不适合说明。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "Locality",
                    "zh": "地点",
                    "pos": "n.",
                    "meaning": "地点，地区",
                    "explanation": (
                        "比 place 正式，强调所处的地理位置；形容词 local，名词复数 localities。"
                    ),
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": "它们影响着人们对烹饪材料的选择和对烹饪过程的偏好。",
            "en": (
                "They affect people's choice of cooking materials and preference of cooking "
                "process."
            ),
            "explanation": (
                "「对……的选择」用 choice of，「对……的偏好」用 preference of / for；"
                "两个名词短语共用一个 people's，既省词又对仗。"
            ),
        },
        {
            "paragraph": 1,
            "zh": (
                "几个世纪以来，中国人掌握了许多烹饪方法，其中包括煮、炖、煨、焖、煎、炒、爆、炸、"
                "扒、快煎、熏、烤、烘、蒸、白灼等。"
            ),
            "en": (
                "Over the centuries, Chinese people have acquired many cooking methods, which "
                "include boiling, stewing, frying, stir-frying, quick-frying, deep-frying, "
                "frying and simmering, sauteing, smoking, roasting or barbecuing, baking, "
                "steaming, scalding, etc."
            ),
            "explanation": (
                "这一串动词是全章最难译的部分，核心是「动词 + -ing 变名词」："
                "fry 是总称（煎），stir-fry 是炒，quick-fry 是爆，deep-fry 是炸，"
                "而「扒」在英文里没有对应词，只能描述成 frying and simmering。"
                "中文十个单字动词，英文靠前缀区分，这一点在翻译时要主动补出。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "Over the centuries",
                    "zh": "几个世纪以来",
                    "meaning": "几个世纪以来",
                    "explanation": (
                        "与现在完成时连用。同类表达有 through the centuries、down the ages，"
                        "写作中用它可以自然引出「历史积淀」。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "stir-frying",
                    "zh": "炒",
                    "pos": "n.",
                    "meaning": "翻炒，炒",
                    "explanation": (
                        "stir-fry 是专为中式烹饪造的英语动词，已被《牛津英语词典》收录；"
                        "deep-fry（炸）、quick-fry（爆）用的是同一构词法。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "scalding",
                    "zh": "白灼",
                    "pos": "n.",
                    "meaning": "焯，白灼（沸水短时烫熟）",
                    "explanation": (
                        "scald 本义「用沸水烫」；粤菜「白灼虾」英文菜单常写 blanched prawns，"
                        "blanch 与 scald 在此语境可互换。"
                    ),
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": (
                "味道在某种程度上取决于调味料。口味有很多种——咸（盐、酱油）、甜（糖、蜂蜜）、"
                "酸（醋）、香（香油、香菜、酒）、辣（辣椒、蒜、姜）、浓（味精）、苦（陈皮、苦杏仁）等。"
            ),
            "en": (
                "Taste, to some extent, depends on the seasonings. There are many tastes — "
                "salty (salt, soy sauce), sweet (sugar, honey), sour (vinegar), fragrant "
                "(sesame oil, coriander, wine), spicy (chilli, garlic, ginger), tangy "
                "(monosodium glutamate or MSG), bitter (dried tangerine, bitter apricot "
                "kernel), etc."
            ),
            "explanation": (
                "七种味型用「形容词 + 括号举例」的并列结构排开，翻译时不要拆成七个句子，"
                "否则原文的清单感就丢了。括号内的调味料名称要按英文固定说法："
                "酱油 soy sauce、香油 sesame oil、味精 MSG。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "to some extent",
                    "zh": "在某种程度上",
                    "meaning": "在某种程度上",
                    "explanation": (
                        "插入语，位置灵活（句首、句中、句末均可）。写作中用来避免绝对化表述，"
                        "是议论文提分短语。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "seasonings",
                    "zh": "调味料",
                    "pos": "n.",
                    "meaning": "调味料，佐料",
                    "explanation": (
                        "与 condiment 近义但有别：seasoning 指烹饪过程中加入的盐、酱油等，"
                        "condiment 多指餐桌上佐食的酱料。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "monosodium glutamate",
                    "zh": "味精",
                    "pos": "n.",
                    "meaning": "谷氨酸钠，味精",
                    "explanation": (
                        "缩写 MSG，正式文本用全称，口语直接说 MSG；不要生造味精的拼音译名。"
                    ),
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": "有时候调味料也很复杂。调味料的适当运用，就会做出适合各种口味的各种菜肴。",
            "en": (
                "Sometimes the seasonings are complex. The suitable application of seasonings "
                "will produce a variety of dishes to suit a variety of tastes."
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "a variety of dishes",
                    "zh": "各种菜肴",
                    "meaning": "各种各样的菜肴",
                    "explanation": (
                        "a variety of + 复数名词，谓语用复数。后半句 to suit a variety of tastes "
                        "与它形成同构呼应，翻译时可保留这种重复带来的节奏。"
                    ),
                },
            ],
        },
    ],
}


ARTICLE_YIN_YANG = {
    "slug": "textbook-ch08-yin-yang-medicine",
    "title": "阴阳平衡与药膳",
    "subtitle": "《中国文化概况》第 8 章 · 中国食物的特点（二）",
    "summary": (
        "为什么中国人吃螃蟹要配姜？「药食同源」不只是说法，背后是一整套阴阳寒热的分类逻辑。"
        "本篇是全章最抽象的一段，适合练习因果论证与「A 比 B 更……」的比较结构。"
    ),
    "category": ArticleCategory.TRADITIONAL_CULTURE,
    "level": ArticleLevel.CET6_ADVANCED,
    "estimated_minutes": 15,
    "source_type": ContentSourceType.TEXTBOOK,
    "source_label": TEXTBOOK_LABEL,
    "sentences": [
        {
            "paragraph": 0,
            "zh": "中国人认为宇宙万物有正有负、有热有冷、有湿有干等。",
            "en": (
                "Chinese people hold that everything in the universe is either positive or "
                "negative, hot or cold, wet or dry, etc."
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "either positive or negative",
                    "zh": "有正有负",
                    "meaning": "非正即负，或正或负",
                    "explanation": (
                        "either … or 表二者择一，此处连用三组构成排比。"
                        "注意英文用形容词并列，中文用「有……有……」动词结构，转换时要补系动词 is。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "hold that",
                    "zh": "认为",
                    "pos": "v.",
                    "meaning": "认为，主张（持有某种观点）",
                    "explanation": (
                        "hold 表「持有观点」，比 think 正式，学术与议论性文本常用；"
                        "同类有 maintain、contend。"
                    ),
                },
            ],
        },
        {
            "paragraph": 0,
            "zh": (
                "所以人们认为，他们所吃的食物应该保持这些宇宙力量的和谐平衡，"
                "如果想要保持身体、情感和精神健康。"
            ),
            "en": (
                "So people think that the food they eat should keep a harmonious balance of "
                "these cosmic forces if they want to stay physically, emotionally and "
                "spiritually healthy."
            ),
            "explanation": (
                "中文把条件句甩在最后，英文照搬也能成立，但更地道的处理是把条件前置："
                "If they want to stay healthy …, the food they eat should …。"
                "英文偏好「先条件、后结论」，这一点在中译英时值得主动调整。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "harmonious balance",
                    "zh": "和谐平衡",
                    "pos": "n.",
                    "meaning": "和谐平衡",
                    "explanation": (
                        "harmony / harmonious 是文化类翻译的高频词，如 harmonious society（和谐社会）、"
                        "in harmony with nature（与自然和谐相处）。"
                    ),
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "physically, emotionally and spiritually",
                    "zh": "身体、情感和精神",
                    "meaning": "身体上、情感上和精神上",
                    "explanation": (
                        "三个副词并列修饰 healthy。若只译「身心健康」，physically and mentally 即可，"
                        "不必强行凑三项。"
                    ),
                },
            ],
        },
        {
            "paragraph": 0,
            "zh": (
                "每种食物都有自己的阴或阳的特点。阴的食物是薄的、凉的、低热量的。"
                "阳食物丰富、辛辣、热，热量高。煮使食物阴；煎炸使食物变阳。"
                "所以中国菜总是平衡这两者。"
            ),
            "en": (
                "Each kind of food has its own characteristics of yin or yang. Yin foods are "
                "thin, cold and low in calories. Yang foods are rich, spicy, hot and high in "
                "calories. Boiling makes food yin; frying makes food yang. So Chinese cuisine "
                "always balances the two."
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "low in calories",
                    "zh": "低热量的",
                    "meaning": "热量低的",
                    "explanation": (
                        "「高/低 + 某成分」用 be high / low in + 名词，如 low in fat、high in protein、"
                        "rich in vitamins。不要写成 low calorie food 之外的自造结构。"
                    ),
                },
                {
                    "type": AnnotationType.SENTENCE_PATTERN,
                    "en": "Boiling makes food yin",
                    "zh": "煮使食物阴",
                    "meaning": "make + 宾语 + 补语，表示「使……变成……」",
                    "explanation": (
                        "此处 yin 作宾语补足语，抽象概念不加冠词。同类：Exercise makes you fit。"
                    ),
                },
            ],
        },
        {
            "paragraph": 0,
            "zh": "据说一顿饭应该包括各种主要颜色的食物，以确保营养全面。",
            "en": (
                "It's said that all main food colours should be included in a meal to ensure a "
                "range of nutrients."
            ),
            "explanation": (
                "原书译文把 food colours 译成「食用色素」，属于误译——原文说的是菜品的颜色搭配"
                "（红绿黄白黑），不是添加剂。此处按原文订正为「各种主要颜色的食物」。"
                "这也提醒一点：遇到译文与原文冲突时，以英文原文为准。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "It's said that",
                    "zh": "据说",
                    "meaning": "据说，听说",
                    "explanation": (
                        "形式主语结构，可换成 People say that …，但后者口语化；"
                        "同类 It is believed / reported / estimated that。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "a range of nutrients",
                    "zh": "营养全面",
                    "meaning": "多种营养成分",
                    "explanation": (
                        "a range of 强调种类跨度而非数量。nutrient 是可数名词「营养素」，"
                        "nutrition 是不可数名词「营养」，不可混用。"
                    ),
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": "中国菜非常重视营养。",
            "en": "Chinese cuisine attaches great importance to nutrition.",
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "attaches great importance to",
                    "zh": "非常重视",
                    "meaning": "高度重视",
                    "explanation": (
                        "attach importance to 后接名词或动名词；importance 前可加 great、much、little "
                        "来调节程度，是四六级写作的万能句式。"
                    ),
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": (
                "药膳是在传统中草药实践的基础上，将严格加工的中药与传统烹饪材料相结合，"
                "制作出具有养生功能的美味佳肴。"
            ),
            "en": (
                "Based on traditional Chinese herbal medicine practice, medicinal cuisine "
                "combines strictly processed traditional Chinese medicine with traditional "
                "culinary materials to produce delicious food with health-restoring functions."
            ),
            "explanation": (
                "这一句中文四十余字、四个动词短语，英文必须重新分层："
                "Based on …（状语）＋ combines A with B（主干）＋ to produce …（目的）。"
                "「在……的基础上」不要直译 on the basis of，Based on 更简洁。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "medicinal cuisine",
                    "zh": "药膳",
                    "pos": "n.",
                    "meaning": "药膳",
                    "explanation": (
                        "也可译 herbal cuisine。medicinal 强调「有疗效的」，herbal 强调「用草本的」，"
                        "正式文本多用前者。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "culinary materials",
                    "zh": "烹饪材料",
                    "pos": "n.",
                    "meaning": "烹饪原料",
                    "explanation": (
                        "culinary 与 culture 同源，意为「烹饪的」，如 culinary art（烹饪艺术）、"
                        "culinary skills（厨艺）。"
                    ),
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "combines",
                    "zh": "相结合",
                    "meaning": "combine A with B：把 A 与 B 结合起来",
                    "explanation": (
                        "注意搭配：combine A with B，被动为 A is combined with B。"
                        "不要写成 combine A and B into，那是「合并成」的意思。"
                    ),
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": "几个世纪以来，中国人探索了植物、根茎、草药、菌菇和种子的世界，以寻找赋予生命的元素。",
            "en": (
                "Over the centuries, the Chinese have explored the world of plants, roots, "
                "herbs, fungus and seeds to find life-giving elements."
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "life-giving",
                    "zh": "赋予生命的",
                    "pos": "adj.",
                    "meaning": "赋予生命的，维持生命的",
                    "explanation": (
                        "复合形容词：名词 + 现在分词。同类 life-saving（救命的）、"
                        "health-restoring（养生的）。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "fungus",
                    "zh": "菌菇",
                    "pos": "n.",
                    "meaning": "真菌（复数 fungi）",
                    "explanation": (
                        "可数名词，复数形式为 fungi，属不规则变化；日常食材语境也可直接用 mushrooms。"
                    ),
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": "他们发现许多食物都有药用价值，而烹饪不当会破坏一些食物的营养价值。",
            "en": (
                "They have discovered that many items have medicinal value and that improper "
                "cooking can destroy the nutritional value of some items."
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "improper cooking",
                    "zh": "烹饪不当",
                    "meaning": "不当的烹饪方式",
                    "explanation": (
                        "improper 是 proper 的反义词，前缀 im- 用于 p 开头的形容词，"
                        "如 impossible、impatient。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "nutritional value",
                    "zh": "营养价值",
                    "pos": "n.",
                    "meaning": "营养价值",
                    "explanation": (
                        "固定搭配：destroy / preserve / enhance the nutritional value。"
                    ),
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": "例如，生姜是人们最喜欢的调味品之一，也被用来缓解胃部不适和治疗感冒。",
            "en": (
                "For example, ginger, one of people's favourite condiments, is also used to "
                "soothe an upset stomach and as a remedy to relieve cold."
            ),
            "explanation": (
                "「缓解胃部不适」和「治疗感冒」在句中是并列成分，但不能都用 used to do："
                "后半句用 as a remedy to relieve cold 换结构，避免 used to soothe … and used to relieve 的重复。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "soothe",
                    "zh": "缓解胃部不适",
                    "pos": "v.",
                    "meaning": "缓解，舒缓",
                    "explanation": (
                        "常搭配 soothe pain（止痛）、soothe a sore throat（缓解喉咙痛）、"
                        "soothe an upset stomach（缓解肠胃不适）。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "condiments",
                    "zh": "调味品",
                    "pos": "n.",
                    "meaning": "佐料，调味品",
                    "explanation": (
                        "与 seasoning 的区别见前一篇：condiment 多指佐餐用的姜、蒜、辣椒酱等。"
                    ),
                },
            ],
        },
        {
            "paragraph": 2,
            "zh": "在中国，人们认为食物补品在强身健体方面比药物要好得多。",
            "en": (
                "In China, people contend that a food tonic is much better than a medicine in "
                "fortifying one's health."
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "contend",
                    "zh": "认为",
                    "pos": "v.",
                    "meaning": "主张，坚决认为",
                    "explanation": (
                        "比 think 语气强硬，含「争辩」意味；此处译「认为」略重，"
                        "若想中性可换 maintain 或 argue。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "food tonic",
                    "zh": "食物补品",
                    "pos": "n.",
                    "meaning": "食补，滋补食品",
                    "explanation": (
                        "tonic 指「补品、滋补剂」；「食补」在中医语境也常译 dietary therapy。"
                    ),
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "much better than",
                    "zh": "比药物要好得多",
                    "meaning": "比……好得多",
                    "explanation": (
                        "比较级前用 much、far、a lot 修饰，不能用 very；这是四六级写作的高频扣分点。"
                    ),
                },
            ],
        },
        {
            "paragraph": 2,
            "zh": (
                "要烹饪药膳，人们有各种各样的上等材料可供选择，每种成分都有自己独特的味道。"
                "慢煮的方法，如炖，被用来提取更多的草药的治疗特性。"
            ),
            "en": (
                "To cook medicinal food, one has a large variety of fine materials to select "
                "from and each ingredient has its own unique flavour. Slow cooking methods such "
                "as stewing are utilised to extract more of the herbs' healing properties."
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "to select from",
                    "zh": "可供选择",
                    "meaning": "可供挑选",
                    "explanation": (
                        "have sth to select from 中 from 不能省，否则语义不完整；"
                        "同类 have sth to choose from。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "healing properties",
                    "zh": "治疗特性",
                    "pos": "n.",
                    "meaning": "药性，疗效",
                    "explanation": (
                        "property 指「性质、特性」，描述功效时常用复数；"
                        "同类 medicinal properties（药性）。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "utilised",
                    "zh": "被用来",
                    "pos": "v.",
                    "meaning": "利用，使用",
                    "explanation": (
                        "英式拼写 utilised，美式 utilized；比 use 正式，适合说明性文本。"
                    ),
                },
            ],
        },
        {
            "paragraph": 2,
            "zh": "总的来说，中国食物有自己的特色。无论家庭富裕与否，中国家庭主妇都能做出特别美味的菜肴。",
            "en": (
                "In general, Chinese food has its own characteristics. Whether a family is rich "
                "or not, a Chinese housewife can cook special delicious dishes."
            ),
            "annotations": [
                {
                    "type": AnnotationType.SENTENCE_PATTERN,
                    "en": "Whether a family is rich or not",
                    "zh": "无论家庭富裕与否",
                    "meaning": "whether … or not 引导让步状语从句",
                    "explanation": (
                        "从句必须用陈述语序（a family is rich），不能倒装；"
                        "也可写 Rich or poor, a Chinese housewife can …，更简洁。"
                    ),
                },
            ],
        },
    ],
}


ARTICLE_CUISINES_1 = {
    "slug": "textbook-ch08-cuisines-north",
    "title": "八大菜系（上）：鲁、川、粤",
    "subtitle": "《中国文化概况》第 8 章 · 地方菜系（一）",
    "summary": (
        "「南甜北咸、西酸东辣」这句概括怎么译才对称？八大菜系里最出名的三家——鲁菜的汤、"
        "川菜的麻辣、粤菜的广谱，是四六级翻译里出现频率最高的中国饮食话题。"
    ),
    "category": ArticleCategory.TRADITIONAL_CULTURE,
    "level": ArticleLevel.CET6_ADVANCED,
    "estimated_minutes": 16,
    "source_type": ContentSourceType.TEXTBOOK,
    "source_label": TEXTBOOK_LABEL,
    "sentences": [
        {
            "paragraph": 0,
            "zh": "中国是一个幅员辽阔的国家，气候、风俗、产品和习惯各不相同。人们喜爱的菜肴因地区而异。",
            "en": (
                "China is a vast country with diverse climates, customs, products, and habits. "
                "Favoured dishes vary from region to region."
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "vast",
                    "zh": "幅员辽阔",
                    "pos": "adj.",
                    "meaning": "辽阔的，广大的",
                    "explanation": (
                        "修饰国土、面积常用 vast；「幅员辽阔」整句也可译 China has a vast territory。"
                        "注意 vast 不修饰人。"
                    ),
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "vary from region to region",
                    "zh": "因地区而异",
                    "meaning": "各地不同，因地而异",
                    "explanation": (
                        "vary from A to A 结构表「因……而异」，同类 vary from person to person"
                        "（因人而异）、vary from season to season。"
                    ),
                },
            ],
        },
        {
            "paragraph": 0,
            "zh": (
                "沿海地区的人们更喜欢海鲜和水产品，而中国中部和西北部的人们则更多地吃家畜和家禽。"
                "口味也因气候的不同而有所不同。"
            ),
            "en": (
                "People in coastal areas prefer seafood and aquatic products, whereas those in "
                "central and northwestern China eat more domestic animals and poultry. Tastes "
                "also differ regionally because of the climatic differences."
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "aquatic products",
                    "zh": "水产品",
                    "pos": "n.",
                    "meaning": "水产品",
                    "explanation": (
                        "aquatic 指「水生的」，如 aquatic plants（水生植物）；"
                        "海产品另说 marine products。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "poultry",
                    "zh": "家禽",
                    "pos": "n.",
                    "meaning": "家禽（总称）",
                    "explanation": (
                        "集合名词，不加 -s，谓语按复数处理；牲畜总称是 livestock。"
                    ),
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "whereas",
                    "zh": "而中国中部和西北部的人们",
                    "meaning": "然而，而（表对比）",
                    "explanation": (
                        "对比连词，比 while 更书面，前后必须各接一个完整分句；"
                        "不能像 and 那样连接两个名词短语。"
                    ),
                },
            ],
        },
        {
            "paragraph": 0,
            "zh": "对中国美食的一个流行概括是「南甜北咸西酸东辣」。",
            "en": (
                'One popular summary of Chinese food is "sweet in the south, salty in the '
                'north, sour in the west and spicy in the east".'
            ),
            "explanation": (
                "中文八字四组对照，英文用「形容词 + in the + 方位」并列，结构完全对称。"
                "「概括」此处译 summary 比 generalization 更贴切，因为是民间说法而非学术结论。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "sweet in the south, salty in the north",
                    "zh": "南甜北咸",
                    "meaning": "南方口味偏甜、北方偏咸",
                    "explanation": (
                        "方位名词前必须加定冠词 the（in the south），这是照抄中文结构时最容易漏掉的一处。"
                    ),
                },
            ],
        },
        {
            "paragraph": 0,
            "zh": "尽管菜肴的选择有所不同，但全国各地的人们都采用各自地区流行的传统烹饪方式。",
            "en": (
                "Despite differences in choice of dishes, people throughout the country adopt "
                "the traditional cooking style prevalent in their respective regions."
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "prevalent",
                    "zh": "流行的",
                    "pos": "adj.",
                    "meaning": "普遍的，盛行的",
                    "explanation": (
                        "比 popular 更强调「普遍存在」这一事实，常搭配 prevalent in / among。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "respective",
                    "zh": "各自地区",
                    "pos": "adj.",
                    "meaning": "各自的，分别的",
                    "explanation": (
                        "只作定语且后接复数名词；副词 respectively 意为「分别地」，位置在句末。"
                    ),
                },
            ],
        },
        {
            "paragraph": 0,
            "zh": (
                "总共有八大菜系：山东、四川、广东、福建、江苏、浙江、安徽和湖南菜系。"
                "这些地方菜系经过几个世纪的演变，所以它们的名称没有特定的地理界限。"
            ),
            "en": (
                "All together, there are eight schools of cuisine: Shandong, Sichuan, "
                "Guangdong, Fujian, Jiangsu, Zhejiang, Anhui and Hunan cuisines. These regional "
                "cuisines have evolved over centuries, so their designations have no specific "
                "geographical boundaries."
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "schools of cuisine",
                    "zh": "八大菜系",
                    "pos": "n.",
                    "meaning": "菜系，烹饪流派",
                    "explanation": (
                        "school 此处指「流派、门派」，与 school of thought（学派）同源；"
                        "「八大菜系」也常说 the eight major cuisines。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "designations",
                    "zh": "名称",
                    "pos": "n.",
                    "meaning": "名称，称号",
                    "explanation": (
                        "正式用词，指正式赋予的称谓；动词 designate 表「指定、命名」。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "geographical boundaries",
                    "zh": "地理界限",
                    "pos": "n.",
                    "meaning": "地理边界",
                    "explanation": (
                        "geographical 与 geographic 通用，前者更常见于英式英语；"
                        "boundary 指界线，border 指国界。"
                    ),
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": "山东菜被称为鲁菜，是中国北方烹饪的代表，其技术在中国东北广泛应用。",
            "en": (
                "Shandong Cuisine, known as Lucai, is representative of northern China's "
                "cooking and its techniques are widely practised in northeast China."
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "is representative of",
                    "zh": "是中国北方烹饪的代表",
                    "meaning": "代表……，是……的典型",
                    "explanation": (
                        "be representative of 后接名词；不能写成 represent of。"
                        "同类：be typical of（是……的典型）。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "practised",
                    "zh": "广泛应用",
                    "pos": "v.",
                    "meaning": "被实践，被施行",
                    "explanation": (
                        "英式拼写 practised，美式 practiced；此处指技艺被广泛使用。"
                    ),
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": (
                "鲁菜的特点是强调香气、新鲜、酥脆和柔嫩，并尽量少用脂肪。"
                "调味料，如酱糊、洋葱和大蒜经常使用，所以鲁菜通常味道辛辣。"
            ),
            "en": (
                "Shandong Cuisine is characterised by its emphasis on aroma, freshness, "
                "crispness and tenderness and the use of minimal fat. Seasonings such as sauce "
                "paste, onion and garlic are frequently used so Shandong dishes usually taste "
                "pungent."
            ),
            "explanation": (
                "「A 的特点是 B」是文化类翻译的固定句式，直接套 be characterised by。"
                "注意后面并列了两个 of 宾语（emphasis on … 和 the use of …），"
                "共享一个 by，不要重复写 characterised by … and characterised by …。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "is characterised by",
                    "zh": "的特点是",
                    "meaning": "以……为特征",
                    "explanation": (
                        "文化介绍类文本的高频句式，主语多为事物。也可写 A distinguishing "
                        "feature of X is …，但后者更啰嗦。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "crispness and tenderness",
                    "zh": "酥脆和柔嫩",
                    "pos": "n.",
                    "meaning": "脆与嫩",
                    "explanation": (
                        "crisp 指「脆」，tender 指「嫩」；形容肉类火候常说 tender and juicy。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "pungent",
                    "zh": "辛辣",
                    "pos": "adj.",
                    "meaning": "辛辣的，刺鼻的",
                    "explanation": (
                        "比 spicy 更强调刺鼻的刺激感；garlic、onion 的气味就是 pungent，"
                        "而 chilli 的辣更常用 spicy / hot。"
                    ),
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": "山东以汤为主。薄汤清澈新鲜，而奶油汤浓稠，味道浓郁。",
            "en": (
                "Soups are given much emphasis in Shandong Cuisine. Thin soups are clear and "
                "fresh while creamy soups are thick and full-flavoured."
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "Soups are given much emphasis",
                    "zh": "山东以汤为主",
                    "meaning": "汤类备受重视",
                    "explanation": (
                        "被动结构 be given emphasis，主动形式为 give emphasis to soups。"
                        "翻译「以……为主」时不要一律用 mainly，要看是「重视」还是「占比大」。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "full-flavoured",
                    "zh": "味道浓郁",
                    "pos": "adj.",
                    "meaning": "味道浓郁的",
                    "explanation": (
                        "复合形容词：形容词 + 名词 + -ed。同类 full-bodied（酒体醇厚）、"
                        "mild-flavoured（味淡的）。"
                    ),
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": "山东最著名的菜肴是糖醋黄河鲤鱼、燕窝汤、蟹烧海参、德州扒鸡等。",
            "en": (
                "Shandong's most famous dishes are the Yellow River carp in sweet and sour "
                "sauce, bird's nest soup, braised sea slug with crabmeat in brown sauce, Dezhou "
                "stewed chicken, etc."
            ),
            "explanation": (
                "菜名英译的通行公式是「烹饪法 + 主料 + in + 味型酱汁」："
                "糖醋黄河鲤鱼 = the Yellow River carp in sweet and sour sauce。"
                "先写主料、再补做法和酱汁，比逐字对应更好懂。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "the Yellow River carp",
                    "zh": "黄河鲤鱼",
                    "pos": "n.",
                    "meaning": "黄河鲤鱼",
                    "explanation": (
                        "carp 单复数同形（two carp）；中国江河名英译一律加 the，如 the Yangtze River。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "braised sea slug",
                    "zh": "蟹烧海参",
                    "pos": "n.",
                    "meaning": "烧海参",
                    "explanation": (
                        "braise 指「文火焖烧」；sea slug 与 sea cucumber 都指海参，后者更常见于菜单。"
                    ),
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": "德州扒鸡在中国闻名。鸡肉煮得很熟，肉很容易从骨头中分离出来，而鸡的形状却被保留了下来。",
            "en": (
                "Dezhou stewed chicken is known throughout China. The chicken is so well-cooked "
                "that the meat easily separates from the bone while the shape of the chicken is "
                "preserved."
            ),
            "annotations": [
                {
                    "type": AnnotationType.SENTENCE_PATTERN,
                    "en": "is so well-cooked that",
                    "zh": "煮得很熟",
                    "meaning": "so + 形容词 + that：如此……以至于",
                    "explanation": (
                        "用来解释「熟到什么程度」，比 very well-cooked 更能带出结果；"
                        "注意 so … that 与 such … that 的分工：so 修饰形容词/副词。"
                    ),
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "separates from the bone",
                    "zh": "从骨头中分离出来",
                    "meaning": "脱骨，与骨头分离",
                    "explanation": (
                        "separate from 是不及物用法「与……分离」；"
                        "separate A from B 才是及物「把 A 与 B 分开」。"
                    ),
                },
            ],
        },
        {
            "paragraph": 2,
            "zh": "四川菜，也被称为川菜，可以说是中国最著名的菜系，尤其是辛辣和美味。",
            "en": (
                "Sichuan Cuisine, also known as Chuancai, is arguably the most famous of "
                "Chinese cuisines, especially for being spicy and flavourful."
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "arguably",
                    "zh": "可以说是",
                    "pos": "adv.",
                    "meaning": "可以说，大概",
                    "explanation": (
                        "用于委婉表达观点，学术与评论性写作高频词。"
                        "注意它不是「有争议地」，而是「有理由认为」。"
                    ),
                },
            ],
        },
        {
            "paragraph": 2,
            "zh": (
                "四川菜口味繁多，特别强调辣椒的使用。胡椒和花椒总是与川菜相伴，产生典型的刺激味道。"
                "蒜、姜、豆豉也经常在烹饪过程中用到。"
            ),
            "en": (
                "With a myriad of tastes, Sichuan Cuisine emphasises the use of chili. Pepper "
                "and Chinese prickly ash are always in accompaniment, producing typical "
                "exciting tastes. Garlic, ginger and fermented soybean are also often used in "
                "the cooking process."
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "a myriad of",
                    "zh": "繁多",
                    "pos": "n.",
                    "meaning": "无数的，大量的",
                    "explanation": (
                        "a myriad of + 复数名词，比 many 更有文采；也可直接作形容词：myriad tastes。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "Chinese prickly ash",
                    "zh": "花椒",
                    "pos": "n.",
                    "meaning": "花椒",
                    "explanation": (
                        "也叫 Sichuan pepper。prickly ash 直译「多刺的梣」，"
                        "是植物学上的正式名；菜单上多用 Sichuan pepper。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "fermented soybean",
                    "zh": "豆豉",
                    "pos": "n.",
                    "meaning": "发酵豆，豆豉",
                    "explanation": (
                        "fermented 表「发酵的」，如 fermented bean curd（腐乳）、"
                        "fermented glutinous rice（酒酿）。"
                    ),
                },
            ],
        },
        {
            "paragraph": 2,
            "zh": (
                "制作川菜的原料是来自陆地和河流的美味佳肴、可食用的野菜，以及家畜和禽类的肉。"
                "牛肉在川菜中比在其他中国菜系中更常见，也许是因为该地区广泛使用牛。"
            ),
            "en": (
                "The raw materials for Sichuan Cuisine are delicacies from land and river, "
                "edible wild herbs, and the meat of domestic animals and birds. Beef is more "
                "common in Sichuan Cuisine than it is in other Chinese cuisines, perhaps due to "
                "the widespread use of oxen in the region."
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "delicacies from land and river",
                    "zh": "来自陆地和河流的美味佳肴",
                    "pos": "n.",
                    "meaning": "山珍河鲜",
                    "explanation": (
                        "delicacy 指「美味珍馐」；「山珍海味」通行译法是 delicacies from land and sea。"
                    ),
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "perhaps due to",
                    "zh": "也许是因为",
                    "meaning": "也许是由于……",
                    "explanation": (
                        "due to 后接名词短语，不能接从句；口语可用 because of 替换。"
                        "前加 perhaps 表示推测，符合原文「也许」的口气。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "the widespread use of oxen",
                    "zh": "广泛使用牛",
                    "pos": "n.",
                    "meaning": "牛的广泛使用（ox 的复数为 oxen）",
                    "explanation": (
                        "ox 复数是 oxen，属 -en 型不规则变化（同 children）；"
                        "泛指牛群或肉牛用 cattle。widespread 比 wide 更常修饰 use、belief。"
                    ),
                },
            ],
        },
        {
            "paragraph": 3,
            "zh": (
                "广东菜被称为粤菜。大部分海外华人，尤其是东南亚的华人，来自广东，"
                "因此，广东菜可能是中国境外最常见的中国地方菜系。"
            ),
            "en": (
                "Guangdong Cuisine is known as Yuecai. The majority of overseas Chinese, "
                "especially in Southeast Asia, are from Guangdong, so Guangdong Cuisine is "
                "perhaps the most widely available Chinese regional cuisine outside China."
            ),
            "explanation": (
                "原书译文「广东可能是最常见的中国菜中国以外的地方菜系」语序错乱，"
                "此处按原文订正。「海外华人」译 overseas Chinese，注意 Chinese 首字母大写且单复数同形。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "The majority of",
                    "zh": "大部分",
                    "meaning": "大多数",
                    "explanation": (
                        "the majority of + 复数名词，谓语用复数；"
                        "a majority of 也成立，但特指语境用 the 更自然。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "widely available",
                    "zh": "最常见的",
                    "pos": "adj.",
                    "meaning": "随处可得的，普及的",
                    "explanation": (
                        "available 表「可获得的」，widely available 强调覆盖面广；"
                        "译「最常见」是意译，直译应是「最容易找到的」。"
                    ),
                },
            ],
        },
        {
            "paragraph": 3,
            "zh": (
                "广东人以喜欢冒险的口味而闻名，他们敢于吃各种各样的肉和蔬菜。"
                "各种不同寻常的食材用于他们的菜肴中。广东菜鲜、脆、嫩、味淡。"
            ),
            "en": (
                "Cantonese are known to have an adventurous palate and dare eat many different "
                "kinds of meat and vegetable. Various unusual materials are used for their "
                "dishes. Guangdong dishes are fresh, crisp, tender, and lightly seasoned."
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "adventurous palate",
                    "zh": "喜欢冒险的口味",
                    "pos": "n.",
                    "meaning": "敢于尝新的口味",
                    "explanation": (
                        "palate 指「味觉、口味」，与 palette（调色板）、pallet（托盘）拼写极易混，"
                        "是写作中的经典陷阱。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "lightly seasoned",
                    "zh": "味淡",
                    "pos": "adj.",
                    "meaning": "调味清淡的",
                    "explanation": (
                        "lightly / heavily seasoned 是描述口味轻重的标准说法，"
                        "比 light taste 地道得多。"
                    ),
                },
            ],
        },
        {
            "paragraph": 3,
            "zh": (
                "广东的基本烹饪方法包括烤、炒、煎、炸、炖和蒸。"
                "蒸和炒是最常用的保存食材天然风味的方法。"
            ),
            "en": (
                "The basic cooking methods of Guangdong Cuisine include roasting, stir-frying, "
                "sauteing, deep-frying, stewing and steaming. Steaming and stir-frying are most "
                "commonly used to preserve the ingredients' natural flavours."
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "are most commonly used to preserve",
                    "zh": "最常用的保存",
                    "meaning": "最常用于保留……",
                    "explanation": (
                        "be used to do 表目的「被用来做」；"
                        "与 be used to doing（习惯于）只差一个 to，但意思完全不同。"
                    ),
                },
            ],
        },
        {
            "paragraph": 3,
            "zh": "各式各样的广东粥和汤能提供足够的营养，以弥补在漫长而炎热的夏天通过排汗流失的水分。",
            "en": (
                "Many kinds of Guangdong porridges and soups provide enough nutrients to make "
                "up for the water lost through perspiration during the long, hot summer."
            ),
            "explanation": (
                "原书译文「各式各样的广东粥和汤的足够营养物质可以弥补……」是个没有谓语的病句，"
                "此处按英文改为主谓宾：soups provide enough nutrients to make up for the water lost。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "make up for",
                    "zh": "弥补",
                    "meaning": "补偿，弥补",
                    "explanation": (
                        "及物短语动词，宾语常为 loss、deficiency、lost time；"
                        "不要与 make up（编造、化妆）混淆。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "perspiration",
                    "zh": "排汗",
                    "pos": "n.",
                    "meaning": "出汗，汗液",
                    "explanation": (
                        "正式用词，日常口语说 sweat；动词 perspire，形容词 perspiring。"
                    ),
                },
            ],
        },
        {
            "paragraph": 3,
            "zh": "广东的典型菜式是老火靓汤、蒸海鲈鱼、烤乳猪、美味蒸甲鱼等。",
            "en": (
                "Typical menu items of Guangdong Cuisine are double-stewed soup, steamed "
                "seabass, roast piglet, steamed turtle with chive sauce, etc."
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "double-stewed soup",
                    "zh": "老火靓汤",
                    "pos": "n.",
                    "meaning": "老火汤（隔水双炖）",
                    "explanation": (
                        "double-stew 指「隔水炖」，粤式汤的常见译法；"
                        "意译可用 slow-simmered soup，但会丢掉「双炖」的做法信息。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "roast piglet",
                    "zh": "烤乳猪",
                    "pos": "n.",
                    "meaning": "烤乳猪",
                    "explanation": (
                        "piglet 指小猪；整只上桌也可说 whole roast pig / suckling pig。"
                    ),
                },
            ],
        },
    ],
}


ARTICLE_CUISINES_2 = {
    "slug": "textbook-ch08-cuisines-south",
    "title": "八大菜系（下）：闽、苏、浙、徽、湘",
    "subtitle": "《中国文化概况》第 8 章 · 地方菜系（二）",
    "summary": (
        "剩下五家菜系各有绝活：闽菜擅海鲜、苏菜偏甜、浙菜讲究清淡、徽菜重火功、湘菜酸辣。"
        "本篇句子密度高、专有菜名多，正好用来练「菜名英译公式」和「特点句式」的复用。"
    ),
    "category": ArticleCategory.TRADITIONAL_CULTURE,
    "level": ArticleLevel.CET6_ADVANCED,
    "estimated_minutes": 16,
    "source_type": ContentSourceType.TEXTBOOK,
    "source_label": TEXTBOOK_LABEL,
    "sentences": [
        {
            "paragraph": 0,
            "zh": "福建菜被称为闽菜。闽菜以清淡、酸甜著称。它的特点是选材严格，因此特别适合制作海鲜菜肴。",
            "en": (
                "Fujian Cuisine is known as Mincai. Fujian Cuisine is noted for its light taste "
                "and sweet and sour flavour. It has the characteristic of strictly selected "
                "ingredients, and is thus particularly apt in preparing seafood dishes."
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "is noted for",
                    "zh": "以清淡、酸甜著称",
                    "meaning": "以……著称，因……而闻名",
                    "explanation": (
                        "be noted for = be famous for，但更书面；"
                        "同类 be renowned for、be celebrated for。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "apt in preparing",
                    "zh": "特别适合制作",
                    "pos": "adj.",
                    "meaning": "善于，适于",
                    "explanation": (
                        "apt 后接 at / in + 动名词表「擅长」；"
                        "be apt to do 则是「易于、往往会」，两者含义不同。"
                    ),
                },
            ],
        },
        {
            "paragraph": 0,
            "zh": "福建菜的典型菜肴有荔枝鲳鱼、荷叶米粉肉、太极明虾等。",
            "en": (
                "Typical dishes of Fujian Cuisine are crisp pomfret with litchi, pork roll with "
                "rice flour steamed in lotus leaf, fried prawn shaped as a pair of fish, etc."
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "pomfret",
                    "zh": "鲳鱼",
                    "pos": "n.",
                    "meaning": "鲳鱼",
                    "explanation": (
                        "海鱼名，菜名英译常保留物种名；荔枝通行拼写 litchi / lychee 均可。"
                    ),
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": (
                "江苏菜素有「苏菜」之称，以其独特的风格和独特的甜味而闻名。"
                "它保留了烹饪材料的原始风味，同时强调选材严格、工艺精湛和造型优雅。"
            ),
            "en": (
                "Jiangsu Cuisine, known as Sucai, is acclaimed for its distinctive style and "
                "characteristically sweet taste. It preserves the original flavour of cooking "
                "materials, while emphasising the strict selection of ingredients, exquisite "
                "workmanship, and elegant shapes."
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "acclaimed",
                    "zh": "闻名",
                    "pos": "adj.",
                    "meaning": "受赞誉的，广受好评的",
                    "explanation": (
                        "be acclaimed for / as；名词 acclaim（赞誉），"
                        "常见搭配 critical acclaim（评论界好评）。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "exquisite workmanship",
                    "zh": "工艺精湛",
                    "pos": "n.",
                    "meaning": "精湛的工艺",
                    "explanation": (
                        "workmanship 指「做工、手艺」；exquisite 常搭配 craftsmanship、taste、detail。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "elegant shapes",
                    "zh": "造型优雅",
                    "pos": "n.",
                    "meaning": "优雅的造型",
                    "explanation": (
                        "「造型、摆盘」在餐饮语境也译 presentation，"
                        "如 elegant presentation（精致的摆盘）。"
                    ),
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": "江苏菜的典型菜式是金陵盐水鸭、清炖蟹肉狮子头、银菜鸡丝、三套鸭等。",
            "en": (
                "Typical courses of Jiangsu Cuisine are Jinling salted dried duck, clear crab "
                "and pork meatballs, yincai cooked with chicken slices, triple combo duck, etc."
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "salted dried duck",
                    "zh": "盐水鸭",
                    "pos": "n.",
                    "meaning": "盐水鸭（腌渍风干的鸭）",
                    "explanation": (
                        "「盐水鸭」通行译法是 salted duck；salted dried 更强调腌后风干的工序。"
                    ),
                },
            ],
        },
        {
            "paragraph": 2,
            "zh": "浙江菜以其鲜、嫩、软、滑、香而著称。它由浙江杭州、宁波和绍兴的特色菜组成，其中以杭州菜最为著名。",
            "en": (
                "Zhejiang Cuisine or Zhecai has won a reputation for its freshness, tenderness, "
                "softness, and smoothness with mellow fragrance. It comprises the specialties of "
                "Hangzhou, Ningbo and Shaoxing in Zhejiang province, with Hangzhou Cuisine being "
                "the most famous one."
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "has won a reputation for",
                    "zh": "而著称",
                    "meaning": "赢得了……的声誉",
                    "explanation": (
                        "现在完成时配合 for 短语；同类 has earned a name for、"
                        "has established itself as。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "freshness, tenderness, softness, and smoothness with mellow fragrance",
                    "zh": "鲜、嫩、软、滑、香",
                    "pos": "n.",
                    "meaning": "鲜、嫩、软、滑、香（浙菜五大特点）",
                    "explanation": (
                        "中文四个单字加一个「香」，英文只能译成四个名词 + with mellow fragrance，"
                        "「香」无法与其余四项并列，只能降为伴随状语。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "comprises",
                    "zh": "由浙江杭州、宁波和绍兴的特色菜组成",
                    "pos": "v.",
                    "meaning": "包含，由……组成",
                    "explanation": (
                        "comprise = consist of = be composed of，但 comprise 后直接接宾语，"
                        "不加 of；be comprised of 虽常见但有争议，考试中尽量避开。"
                    ),
                },
            ],
        },
        {
            "paragraph": 2,
            "zh": (
                "这三种亚菜系都以其独特的风味和味道而闻名，"
                "但它们的特点都是精心挑选和准备食材，以及独特、新鲜和鲜嫩的味道。"
            ),
            "en": (
                "Each of these three sub-cuisine traditions is noted for its distinctive "
                "flavour and taste, but they are all characterised by the careful selection and "
                "preparation of ingredients, and their unique, fresh and tender tastes."
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "sub-cuisine",
                    "zh": "亚菜系",
                    "pos": "n.",
                    "meaning": "分支菜系，次级菜系",
                    "explanation": (
                        "sub- 前缀表「次级、分支」，如 sub-region（次区域）、"
                        "sub-category（子类）。"
                    ),
                },
            ],
        },
        {
            "paragraph": 2,
            "zh": (
                "浙江菜的特色是通过快炸、炒、爆炒、炖和蒸来保留食物的自然风味和味道。"
                "烹饪过程中特别小心的做法确保了食物新鲜、酥脆、鲜嫩。"
                "精致的摆盘，菜肴是赏心悦目的，也是胃的慰藉。"
            ),
            "en": (
                "Zhejiang Cuisine specialises in retaining the natural flavour and taste of the "
                "food by quick frying, stir-frying, deep-frying, simmering and steaming. The "
                "special care taken in the cooking process ensures that the food is fresh, "
                "crispy and tender. With their elegant presentation, the dishes are a pleasure "
                "to the eyes and a comfort for the stomach."
            ),
            "explanation": (
                "最后一句是全章最值得记的表达：a pleasure to the eyes and a comfort for the stomach，"
                "把「色香味俱全」拆成「悦目」＋「暖胃」两层，比逐字译好得多。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "specialises in",
                    "zh": "特色是",
                    "meaning": "专门从事，以……见长",
                    "explanation": (
                        "英式 specialises，美式 specializes；后接名词或动名词，"
                        "同类 be good at 但更正式。"
                    ),
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "a pleasure to the eyes",
                    "zh": "赏心悦目",
                    "meaning": "赏心悦目（悦目 + 暖胃）",
                    "explanation": (
                        "pleasure to the eyes / comfort for the stomach 是英文里现成的搭配，"
                        "可整句背下来，用于描写菜品或景致。"
                    ),
                },
            ],
        },
        {
            "paragraph": 2,
            "zh": "浙江菜的典型菜式是叫花鸡、东坡肉、西湖醋鱼，还有龙井虾仁。",
            "en": (
                "Typical courses of Zhejiang Cuisine are beggar's chicken, Dongpo pork, West "
                "Lake fish in vinegar sauce, and shelled shrimps cooked with longjing tea "
                "leaves."
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "beggar's chicken",
                    "zh": "叫花鸡",
                    "pos": "n.",
                    "meaning": "叫花鸡",
                    "explanation": (
                        "菜名意译，保留「叫花子」的传说背景；"
                        "同类 shelled shrimps（虾仁）用 shelled 表「去壳的」。"
                    ),
                },
            ],
        },
        {
            "paragraph": 3,
            "zh": "安徽菜被称为徽菜，其独特之处不仅在于其对烹饪材料的精心选择，还在于其对烹饪过程的严格控制。",
            "en": (
                "Anhui Cuisine, known as Huicai, is highly distinctive not only for its "
                "elaborate selection of cooking ingredients but also for its strict control of "
                "the cooking process."
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "elaborate selection",
                    "zh": "精心选择",
                    "pos": "n.",
                    "meaning": "精细的挑选",
                    "explanation": (
                        "elaborate 作形容词读 /ɪˈlæbərət/，意为「精心制作的、繁复的」，"
                        "作动词时读 /ɪˈlæbəreɪt/，意为「详述」。"
                    ),
                },
            ],
        },
        {
            "paragraph": 3,
            "zh": (
                "安徽菜厨师非常注重菜肴的味道、颜色和烹饪温度。"
                "他们特别擅长焖炖，是烹调山珍海味的专家。"
            ),
            "en": (
                "Anhui chefs pay great attention to the taste, colour and cooking temperature of "
                "their dishes. They are particularly skilled at braising and stewing and are "
                "experts in cooking delicacies from the mountain and the sea."
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "are particularly skilled at",
                    "zh": "特别擅长",
                    "meaning": "特别擅长于",
                    "explanation": (
                        "be skilled at / in + 名词或动名词；"
                        "形容词 skilful（熟练的）与 skilled（有技能的）均可，但搭配不同。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "delicacies from the mountain and the sea",
                    "zh": "山珍海味",
                    "pos": "n.",
                    "meaning": "山珍海味",
                    "explanation": (
                        "固定意译，与前面 delicacies from land and river 同构；"
                        "「山珍海味」不要直译成 treasures of mountain and sea。"
                    ),
                },
            ],
        },
        {
            "paragraph": 3,
            "zh": (
                "安徽菜保留了大部分食材的原味和营养。菜的味道微辣，偏咸。"
                "有些名菜是用浓棕色油酱炖的。通常会加入火腿和糖来改善口感，增强新鲜度。"
            ),
            "en": (
                "Anhui dishes preserve most of the original taste and nutrition of the "
                "ingredients. The food is slightly spicy and salty. Some master dishes are "
                "stewed in a heavy brown oily sauce. Ham and sugar are often added to improve "
                "the taste and enhance freshness."
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "to improve the taste and enhance freshness",
                    "zh": "改善口感，增强新鲜度",
                    "meaning": "改善口味、提升鲜味",
                    "explanation": (
                        "不定式作目的状语。improve 与 enhance 近义，"
                        "同一句中换用可避免重复，也符合英文忌复的写作习惯。"
                    ),
                },
            ],
        },
        {
            "paragraph": 3,
            "zh": "在安徽菜菜单上排名靠前的是火腿炖甲鱼、黄山炖鸽、松子米酥肉、李鸿章大杂烩等。",
            "en": (
                "High up on the menu of Anhui Cuisine are stewed soft-shell turtle with ham, "
                "Huangshan braised pigeon, crisp pork with pine nuts, Li Hongzhang hotchpotch, "
                "etc."
            ),
            "annotations": [
                {
                    "type": AnnotationType.SENTENCE_PATTERN,
                    "en": "High up on the menu",
                    "zh": "排名靠前",
                    "meaning": "表语前置的倒装结构",
                    "explanation": (
                        "正常语序为 Stewed turtle … are high up on the menu。"
                        "倒装是为了强调「地位高」，翻译时可还原为「名列前茅的是……」。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "hotchpotch",
                    "zh": "大杂烩",
                    "pos": "n.",
                    "meaning": "大杂烩，混杂物",
                    "explanation": (
                        "英式拼写 hotchpotch，美式 hodgepodge；"
                        "李鸿章大杂烩是晚清外交宴席的典故菜，译名保留人名。"
                    ),
                },
            ],
        },
        {
            "paragraph": 4,
            "zh": "湖南菜或湘菜类似于富含辣椒的川菜。湘菜的另一个特点是味道浓烈辛辣。辣椒、胡椒粉和青葱是湖南菜的必需品。",
            "en": (
                "Hunan Cuisine or Xiangcai is akin to the chili-rich Sichuan Cuisine. It is also "
                "characterised by a dense pungent flavour. Chili, pepper and shallot are "
                "necessities in Hunan Cuisine."
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "is akin to",
                    "zh": "类似于",
                    "pos": "adj.",
                    "meaning": "与……相似",
                    "explanation": (
                        "be akin to 后接名词；akin 不能单独作定语，"
                        "不能说 an akin cuisine。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "chili-rich",
                    "zh": "富含辣椒的",
                    "pos": "adj.",
                    "meaning": "多辣椒的，辣椒丰富的",
                    "explanation": (
                        "名词 + rich 构成复合形容词，同类 vitamin-rich（富含维生素的）、"
                        "protein-rich（高蛋白的）。"
                    ),
                },
            ],
        },
        {
            "paragraph": 4,
            "zh": (
                "湖南菜的特点是酸辣、鲜香、油腻、色泽深等。当地人吃辣椒是为了除湿御寒。"
                "湖南菜的主要烹饪方法是焖、煮、蒸和炖。它也以经常使用腊肉来烹饪而闻名。"
            ),
            "en": (
                "Hunan Cuisine is characterised by hot and sour flavour, fresh aroma, "
                "greasiness, deep colour, etc. The local people eat hot peppers to help fight "
                "dampness and cold. The main cooking methods for Hunan dishes are braising, "
                "double-boiling, steaming and stewing. It is also renowned for its frequent use "
                "of preserved meat in cooking."
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "greasiness",
                    "zh": "油腻",
                    "pos": "n.",
                    "meaning": "油腻",
                    "explanation": (
                        "形容词 greasy；描述菜品油腻也说 oily，但 greasy 更强调口感。"
                    ),
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "fight dampness and cold",
                    "zh": "除湿御寒",
                    "meaning": "祛湿、驱寒",
                    "explanation": (
                        "fight 此处表「抵抗、对抗」，后可接 disease、inflation、dampness；"
                        "中医「湿气」通译 dampness。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "preserved meat",
                    "zh": "腊肉",
                    "pos": "n.",
                    "meaning": "腊肉，腌肉",
                    "explanation": (
                        "「腊」即腌渍后风干，preserved / cured 均可；"
                        "bacon 特指西式培根，不能泛指腊肉。"
                    ),
                },
            ],
        },
        {
            "paragraph": 5,
            "zh": "八大菜系还不足以涵盖所有类型的中国食物。中国充满了各种各样的地方美食；甚至一个县、一个小村庄都可以有自己特色的地方菜。",
            "en": (
                "The eight cuisines are not enough to cover all the types of Chinese food. "
                "China is full of varieties of local food; even a county or a small village can "
                "have its own distinctive local dishes."
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "not enough to cover",
                    "zh": "还不足以涵盖",
                    "meaning": "不足以覆盖/包括",
                    "explanation": (
                        "cover 在列举性语境中表「涵盖、涉及」，"
                        "如 cover the topic（涵盖该话题）、cover all aspects。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "distinctive",
                    "zh": "有自己特色的",
                    "pos": "adj.",
                    "meaning": "独特的，有辨识度的",
                    "explanation": (
                        "distinctive（独特的）与 distinct（明显的、截然不同的）不同；"
                        "前者强调「一眼可辨」，后者强调「界限分明」。"
                    ),
                },
            ],
        },
    ],
}


CH08_ARTICLES = [
    ARTICLE_FEATURES,
    ARTICLE_YIN_YANG,
    ARTICLE_CUISINES_1,
    ARTICLE_CUISINES_2,
]
