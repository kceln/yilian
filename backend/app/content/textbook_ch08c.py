"""教材配套素材 · 第 8 章 Culinary Culture（饮食文化）· 酒与餐桌礼仪。

转录说明
--------
英文取自批注版 P178—P180、P183—P186，中文取自译文本同页。扫描页有个别行被插图截断
（如「Then the host and …」「soy …」），已按对面中文译文补全，补全处不影响原意。

原书译文的两处笔误已订正：

* ``unavoidable`` 译成「可避免的」，正相反，应为「不可避免／必不可少」；
* 「所以这样的宴会是可避免的」同上，改为「所以这类宴席必不可少」。
"""

from __future__ import annotations

from app.models.article import (
    AnnotationType,
    ArticleCategory,
    ArticleLevel,
    ContentSourceType,
)

TEXTBOOK_LABEL = "转录自教材《中国文化概况》（批注版·英汉对照）第 8 章，教材配套素材，非历年真题"


ARTICLE_WINE_FEASTS = {
    "slug": "textbook-ch08-wine-feasts",
    "title": "酒宴：从婚宴到寿宴",
    "subtitle": "《中国文化概况》第 8 章 · 酒文化（一）",
    "summary": (
        "酒在中国古代是祭天的圣物，后来才变成日常饮品。婚宴、满月酒、寿宴、上梁酒、"
        "开业宴……每一种酒席都对应一件人生大事。本篇适合练习「A 是 B 的代名词」"
        "「随着……的发展」等说明文高频结构。"
    ),
    "category": ArticleCategory.TRADITIONAL_CULTURE,
    "level": ArticleLevel.CET4_ADVANCED,
    "estimated_minutes": 15,
    "source_type": ContentSourceType.TEXTBOOK,
    "source_label": TEXTBOOK_LABEL,
    "sentences": [
        {
            "paragraph": 0,
            "zh": "酒在中国有着悠久的历史，在中国人的生活中扮演着重要角色，可与米、盐、油、水等生活必需品相提并论。",
            "en": (
                "Wine has a long history in China and plays an important part in the life of "
                "Chinese people. It is comparable with such daily necessities as rice, salt, "
                "oil and water."
            ),
            "explanation": (
                "「可与……相提并论」用 be comparable with；"
                "「米、盐、油、水等生活必需品」用 such + 复数名词 + as，"
                "这是英文举例最紧凑的结构，比 for example 更贴句子。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "plays an important part in",
                    "zh": "扮演着重要角色",
                    "meaning": "在……中起重要作用",
                    "explanation": (
                        "play a part / role in 后接名词或动名词；"
                        "与 play an important role in 完全同义，可交替使用避免重复。"
                    ),
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "such daily necessities as",
                    "zh": "生活必需品",
                    "meaning": "诸如……这类生活必需品",
                    "explanation": (
                        "such + 名词 + as 引出例证，注意 as 后列举的必须是前面名词的下位概念；"
                        "不能写成 such as rice, salt … 后再补名词。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "is comparable with",
                    "zh": "相提并论",
                    "pos": "adj.",
                    "meaning": "可与……相比",
                    "explanation": (
                        "comparable with 强调「可比较」，comparable to 强调「比得上、类似」；"
                        "此处两者皆可，书面语多用 with。"
                    ),
                },
            ],
        },
        {
            "paragraph": 0,
            "zh": (
                "在中国古代，酒被视为一种神圣的液体，只用作祭天、祭地或祭祖的祭品。"
                "后来，随着蒸馏与酿造技术的发展，酒成为普通的日常饮品。"
            ),
            "en": (
                "In ancient China, as wine was regarded as a kind of sacred liquid, it was only "
                "used as sacrificial offerings to Heaven, Earth or ancestors. Later, along with "
                "the development of distilling and brewing techniques, wine became an ordinary, "
                "everyday drink."
            ),
            "explanation": (
                "「随着……的发展」是四六级翻译的万能状语，英文用 along with / with the development "
                "of，不要用 following the development（语义偏「跟随」）。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "was regarded as a kind of sacred liquid",
                    "zh": "被视为一种神圣的液体",
                    "meaning": "被看作一种神圣的液体",
                    "explanation": (
                        "regard A as B 的被动式；同类 be seen as、be viewed as、be thought of as。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "sacrificial offerings to Heaven, Earth or ancestors",
                    "zh": "祭天、祭地或祭祖的祭品",
                    "pos": "n.",
                    "meaning": "祭品",
                    "explanation": (
                        "offering 指「供奉之物」，sacrificial 是 sacrifice 的形容词；"
                        "「祭祖」译 offer sacrifices to ancestors，此处用 offerings 更简洁。"
                    ),
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "along with the development of distilling and brewing techniques",
                    "zh": "随着蒸馏与酿造技术的发展",
                    "meaning": "随着蒸馏、酿造技术的进步",
                    "explanation": (
                        "distil（蒸馏）与 brew（酿造）是两种不同的制酒工艺，"
                        "白酒靠蒸馏、黄酒靠酿造，英文用了两个词，中文不能笼统译成「酿酒技术」。"
                    ),
                },
            ],
        },
        {
            "paragraph": 0,
            "zh": "中国的酒文化以其独特的民族特色不断丰富和发展，酿造的酒种类越来越多，与酒有关的习俗也日益增多。",
            "en": (
                "Chinese wine culture, with its unique national characteristics, has been "
                "constantly enriched and developed. More and more kinds of wine have been "
                "brewed, and more and more customs concerning wine have emerged accordingly."
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "has been constantly enriched and developed",
                    "zh": "不断丰富和发展",
                    "meaning": "不断被丰富和发展",
                    "explanation": (
                        "现在完成时被动语态，强调「持续至今」；"
                        "constantly 位置在助动词后、过去分词前。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "customs concerning wine",
                    "zh": "与酒有关的习俗",
                    "pos": "prep.",
                    "meaning": "关于，涉及",
                    "explanation": (
                        "concerning 是介词，等于 about / regarding，比 about 正式；"
                        "不要与 concerning 作分词（令人担忧的）混淆。"
                    ),
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": "中国的饮酒习俗几乎与酒的发明同时产生，有些习俗一直流传至今。",
            "en": (
                "Chinese drinking customs were born almost at the same time when wine was "
                "invented. Some customs have survived till today."
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "almost at the same time when",
                    "zh": "几乎与酒的发明同时产生",
                    "meaning": "几乎在……的同一时间",
                    "explanation": (
                        "at the same time when 是口语化的定语从句搭配，"
                        "更严谨的写法是 at the same time as wine was invented。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "have survived till today",
                    "zh": "流传至今",
                    "pos": "v.",
                    "meaning": "留存下来，延续至今",
                    "explanation": (
                        "survive 在此为不及物动词「存续下来」；"
                        "及物用法 survive the earthquake 意为「经历……而幸存」。"
                    ),
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": "婚宴长期以来就是婚礼的代名词，「喝喜酒」意思就是「去参加婚礼」。",
            "en": (
                "The marriage wine feast has long been synonymous with weddings. To drink "
                'marriage wine means "going to attend a wedding".'
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "has long been synonymous with weddings",
                    "zh": "长期以来就是婚礼的代名词",
                    "meaning": "长期以来与婚礼同义",
                    "explanation": (
                        "be synonymous with 是「A 就是 B 的代名词」的标准句式，"
                        "写作中用来强调两者绑定关系，比 equal to 更雅。"
                    ),
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": "婚宴上，新人必须向父母和到场的宾客敬酒，还要喝交杯酒，以此祝愿百年好合。",
            "en": (
                "At a wedding banquet, the new couple must propose toasts to their parents and "
                "the guests present. They must also drink arm-crossed wine, which will bless "
                "them with a hundred years of happy marriage."
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "propose toasts to",
                    "zh": "向父母和到场的宾客敬酒",
                    "meaning": "向某人敬酒、提议干杯",
                    "explanation": (
                        "propose a toast to sb 是固定搭配；"
                        "toast 在此是名词「祝酒」，不是「烤面包」。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "arm-crossed wine",
                    "zh": "交杯酒",
                    "pos": "n.",
                    "meaning": "交杯酒（手臂交错而饮）",
                    "explanation": (
                        "直译「手臂交叉的酒」，形象准确；"
                        "纯音译 jiaobei jiu 对外国读者无信息量，需加注。"
                    ),
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "bless them with a hundred years of happy marriage",
                    "zh": "祝愿百年好合",
                    "meaning": "祝福他们百年好合",
                    "explanation": (
                        "bless sb with sth 表「赐予、祝福」；"
                        "「百年好合」直译 a hundred years of happy marriage，比意译 lifelong happiness 更保留文化意象。"
                    ),
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": (
                "满月酒和百日宴都是为新生儿举办的常见宴席。孩子满一个月或一百天时，"
                "家人会摆酒庆祝，赴宴的客人通常送上礼物或红包——红包就是内装钱币的红纸信封。"
            ),
            "en": (
                "The one-month-old wine feast and hundredth-day wine feast, which are for newly "
                "born babies, are popular banquets. When a baby is a month or one hundred days "
                "old, his or her family will hold a wine feast to celebrate and those guests who "
                "participate in the feast usually give the baby some gifts or a red packet, "
                "which is a red paper envelop with some money wrapped inside."
            ),
            "explanation": (
                "「红包」这类文化专有词，英文处理原则是「音译或直译 + 同位语解释」，"
                "此处用 a red packet, which is a red paper envelop with some money wrapped inside，"
                "让不了解中国文化的读者也能懂。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "The one-month-old wine feast and hundredth-day wine feast",
                    "zh": "满月酒和百日宴",
                    "pos": "n.",
                    "meaning": "满月酒与百日宴",
                    "explanation": (
                        "「满月」直译 one-month-old，「百日」用序数 hundredth-day；"
                        "两个复合形容词都靠连字符连接。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "a red packet",
                    "zh": "红包就是内装钱币的红纸信封",
                    "pos": "n.",
                    "meaning": "红包（压岁钱、礼金）",
                    "explanation": (
                        "red packet / red envelope 为通行译法，正式文本首次出现时应加解释；"
                        "受英语影响也有人写 hongbao，属拼音借用。"
                    ),
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": "寿宴是家中为长辈准备的生日宴。五十、六十、七十岁生日要大办，参加者包括家人、亲戚和挚友。",
            "en": (
                "The longevity wine feast is a birthday feast prepared for elders in the family. "
                "The 50th, 60th and 70th birthdays are entitled to great celebration. Attendees "
                "include family members, relatives and close friends."
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "The longevity wine feast",
                    "zh": "寿宴",
                    "pos": "n.",
                    "meaning": "寿宴",
                    "explanation": (
                        "longevity（长寿）是寿宴、寿桃等祝寿文化的核心词；"
                        "「寿星」译 the birthday elder / the person honoured。"
                    ),
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "are entitled to great celebration",
                    "zh": "要大办",
                    "meaning": "理应大加庆祝",
                    "explanation": (
                        "be entitled to 本义「有资格享有」，此处活用为「值得」；"
                        "注意 to 是介词，后接名词。"
                    ),
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": (
                "上梁酒与乔迁宴起源于中国农村。上梁是建房过程中极重要的一环，乔迁也是人生大事，"
                "所以这类宴席必不可少。"
            ),
            "en": (
                "The wine feast for setting a roof beam in place and for moving into a new house "
                "originate in the countryside of China. Setting a roof beam in place is a "
                "remarkable process in building a house. Moving into a new house is also very "
                "important in one's life. So such feasts are unavoidable."
            ),
            "explanation": (
                "原书译文把 unavoidable 译成「可避免的」，意思正好相反，已订正为「必不可少」。"
                "这类错误在翻译题里属于硬伤，见到 -able 结尾务必确认是「能」还是「不能不」。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "setting a roof beam in place",
                    "zh": "上梁是建房过程中极重要的一环",
                    "meaning": "上梁（安放屋脊大梁）",
                    "explanation": (
                        "beam 指「梁」，roof beam 即屋梁；"
                        "「上梁」直译 set the roof beam in place，是建筑施工的通用说法。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "are unavoidable",
                    "zh": "必不可少",
                    "pos": "adj.",
                    "meaning": "不可避免的，躲不掉的",
                    "explanation": (
                        "un- + avoidable = 「不可避免」。"
                        "把 unavoidable 读成「可避免」是最常见的否定前缀误读。"
                    ),
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": "中国人办酒宴的理由多种多样，例如开业宴、分红宴、送别宴等。",
            "en": (
                "There are varieties of reasons for the Chinese to hold wine feasts, such as a "
                "feast for opening a business, a feast for division of dividends, and a feast "
                "for farewell, etc."
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "There are varieties of reasons",
                    "zh": "理由多种多样",
                    "meaning": "有各种各样的理由",
                    "explanation": (
                        "varieties of = various，后接复数名词；"
                        "更常见的写法是 There are various reasons for …。"
                    ),
                },
            ],
        },
        {
            "paragraph": 2,
            "zh": "此外，中国人在不同场合举办不同的酒宴。除夕夜喝新年酒，祝愿来年身体健康、阖家团圆。",
            "en": (
                "Also, Chinese people hold different wine feasts on different occasions. On the "
                "Chinese New Year's Eve, people drink New Year's wine, wishing good health and "
                "closeness in the family in the coming year."
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "on different occasions",
                    "zh": "在不同场合",
                    "pos": "n.",
                    "meaning": "场合",
                    "explanation": (
                        "occasion 前用介词 on；"
                        "on occasion 意为「偶尔」，是另一个固定短语，别混。"
                    ),
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "wishing good health and closeness in the family",
                    "zh": "祝愿来年身体健康、阖家团圆",
                    "meaning": "祝愿身体健康、家人亲近",
                    "explanation": (
                        "现在分词作伴随状语，逻辑主语是 people；"
                        "「阖家团圆」译 closeness in the family，比 reunion 更侧重情感而非事件。"
                    ),
                },
            ],
        },
        {
            "paragraph": 2,
            "zh": (
                "端午节喝菖蒲酒以驱邪祈福，中秋节边赏月边饮酒是庆祝活动的一部分。"
                "此时正值桂花盛开，喝桂花酒也是节日的传统。"
            ),
            "en": (
                "On the Dragon Boat Festival, people have changpu wine to ward off evil spirits "
                "and hope for peace and security. On the Mid-Autumn Festival, drinking while "
                "appreciating the full moon is a part of the celebration. This is also the time "
                "when sweet-scented osmanthus flowers are in full bloom. So, drinking osmanthus "
                "wine is also a tradition of the festival."
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "to ward off evil spirits",
                    "zh": "驱邪",
                    "meaning": "驱避邪祟",
                    "explanation": (
                        "ward off 是「挡开、避开」的固定动词短语，常搭配 evil spirits、"
                        "disease、danger。"
                    ),
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "in full bloom",
                    "zh": "盛开",
                    "meaning": "正值盛花期",
                    "explanation": (
                        "in bloom（开花）／in full bloom（盛开）是描写花期的固定表达；"
                        "bloom 也可作动词，如 The chrysanthemums are blooming。"
                    ),
                },
            ],
        },
    ],
}


ARTICLE_WINE_GAMES = {
    "slug": "textbook-ch08-wine-games",
    "title": "酒令与酒桌上的社交",
    "subtitle": "《中国文化概况》第 8 章 · 酒文化（二）",
    "summary": (
        "劝酒为什么是「好客」？酒令怎么从助兴游戏变成罚酒规则？"
        "本篇讲酒令的三大类（普通、文学、竞技），并延伸到酒与艺术、酒与商业，"
        "适合练习「the more…the more…」「no matter how…」等高分句式。"
    ),
    "category": ArticleCategory.TRADITIONAL_CULTURE,
    "level": ArticleLevel.CET6_ADVANCED,
    "estimated_minutes": 15,
    "source_type": ContentSourceType.TEXTBOOK,
    "source_label": TEXTBOOK_LABEL,
    "sentences": [
        {
            "paragraph": 0,
            "zh": (
                "中国人习惯劝客人多喝，以表达诚意与友情。客人喝得越多，主人越高兴，"
                "因为他们认为这说明客人看得起自己；客人若拒酒，主人便会觉得没面子。"
            ),
            "en": (
                "Chinese people tend to urge their guests to drink in order to express their "
                "sincerity and friendship. The more the guests drink, the more cheerful they "
                "feel, because they believe the guests have good opinions of them. If the "
                "guests refuse to drink, they will feel disgraced."
            ),
            "explanation": (
                "「越……越……」用 the + 比较级 …, the + 比较级 …，两个分句都倒装；"
                "这是四六级写作的高分句式，但要注意两边必须都是完整分句。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "urge their guests to drink",
                    "zh": "劝客人多喝",
                    "meaning": "力劝客人喝酒",
                    "explanation": (
                        "urge sb to do sth 语气比 advise 强，含「极力劝说」；"
                        "此处译「劝酒」很贴切。"
                    ),
                },
                {
                    "type": AnnotationType.SENTENCE_PATTERN,
                    "en": "The more the guests drink, the more cheerful they feel",
                    "zh": "客人喝得越多，主人越高兴",
                    "meaning": "the + 比较级，the + 比较级：越……越……",
                    "explanation": (
                        "前半句用正常语序（主语 the guests 在动词前），后半句常用倒装 the more "
                        "cheerful they feel；两句之间用逗号，不能加 and。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "feel disgraced",
                    "zh": "觉得没面子",
                    "pos": "adj.",
                    "meaning": "感到丢脸、失面子",
                    "explanation": (
                        "disgraced 指「蒙受耻辱的」，语气较重；"
                        "「没面子」也可译 lose face，是更中式的对应说法。"
                    ),
                },
            ],
        },
        {
            "paragraph": 0,
            "zh": (
                "酒令是中国人在饮酒时营造欢快气氛的特有方式。一般来说，酒令被用作劝人多喝的惩罚，"
                "但其主要目的还是营造更欢快的气氛。"
            ),
            "en": (
                "The drinkers' wager game is a particular method in China to help create more "
                "joyous atmosphere while drinking. In general, the drinkers' wager game is used "
                "as a penalty to urge drinkers to drink more, but its main purpose is to create "
                "more cheerful atmosphere."
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "The drinkers' wager game",
                    "zh": "酒令是中国人在饮酒时营造欢快气氛的特有方式",
                    "pos": "n.",
                    "meaning": "酒令（饮酒时助兴的游戏）",
                    "explanation": (
                        "wager 意为「打赌」，wager game 直译「赌赛游戏」；"
                        "也可意译 drinking game，但会丢掉「令」的规则性。"
                    ),
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "is used as a penalty",
                    "zh": "被用作劝人多喝的惩罚",
                    "meaning": "被当作惩罚手段",
                    "explanation": (
                        "be used as + 名词（作为……使用）；"
                        "be used for + 动名词/名词（用于），两者介词不同。"
                    ),
                },
            ],
        },
        {
            "paragraph": 0,
            "zh": "酒令形式多样，取决于饮酒者的社会地位、文化程度和兴趣，大致分为三类：普通游戏、文学游戏与竞技游戏。",
            "en": (
                "The drinkers' wager game has many forms, depending on the drinkers' social "
                "status, literacy status, and interest. Generally, there are three categories: "
                "general games, literary games and competing games."
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "depending on",
                    "zh": "取决于",
                    "meaning": "视……而定",
                    "explanation": (
                        "现在分词短语作状语，逻辑主语与主句一致；"
                        "同类 regardless of（不论）、according to（根据）。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "literacy status",
                    "zh": "文化程度",
                    "pos": "n.",
                    "meaning": "识字程度，文化水平",
                    "explanation": (
                        "literacy 本义「读写能力」，literacy rate 即识字率；"
                        "译「文化程度」比 education level 更贴原文。"
                    ),
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": (
                "出席宴会的女士可以玩讲笑话、击鼓传花之类的普通游戏。击鼓传花要求宾客在鼓声中依次传花，"
                "鼓声骤停时，花在谁手里谁就罚酒一杯。传花时那份紧张感为游戏增添了乐趣和刺激。"
            ),
            "en": (
                "Ladies attending banquets may play general games such as telling jokes and "
                "passing down a flower to the beats of a drum. The latter game requires diners "
                "to pass a flower round to the accompaniment of drumbeats. When the drumbeats "
                "suddenly stop, the diner found with the flower still in his or her hand will "
                "have to pay a forfeit by drinking a cup of wine. The great tension while the "
                "flower is being passed round adds fun and excitement to the game."
            ),
            "explanation": (
                "「击鼓传花」没有现成英文名，只能描述成 passing a flower to the beats of a drum，"
                "后文再用 to the accompaniment of drumbeats 复述一次，避免读者一次读不懂。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "passing down a flower to the beats of a drum",
                    "zh": "击鼓传花之类的普通游戏",
                    "meaning": "随鼓点依次传花",
                    "explanation": (
                        "to the beats of 意为「合着……的节拍」；"
                        "这类游戏名一律「描述动作 + 加引号或同位解释」。"
                    ),
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "to the accompaniment of drumbeats",
                    "zh": "在鼓声中依次传花",
                    "meaning": "伴随着鼓声",
                    "explanation": (
                        "to the accompaniment of 是「在……伴奏下」的固定搭配，"
                        "可用于音乐、舞蹈等场景。"
                    ),
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "pay a forfeit by drinking a cup of wine",
                    "zh": "罚酒一杯",
                    "meaning": "以喝一杯酒作为惩罚",
                    "explanation": (
                        "forfeit 指「（游戏中的）罚物、罚则」，pay a forfeit 即「认罚」；"
                        "此处 by + 动名词说明惩罚方式。"
                    ),
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": (
                "文学游戏更受学者与文人青睐，因为他们受过的教育使其具备参与竞争的知识。"
                "他们通过赋诗、解字谜、猜谜语来行令。"
            ),
            "en": (
                "Literary games are more popular with scholars and intellectuals, since their "
                "education equips them with the knowledge to compete. They play it by composing "
                "poems, solving word puzzles and guessing riddles."
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "are more popular with",
                    "zh": "更受学者与文人青睐",
                    "meaning": "更受某人欢迎",
                    "explanation": (
                        "be popular with / among sb（受某人欢迎）与 be popular in（在某地流行）介词不同。"
                    ),
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "equips them with the knowledge",
                    "zh": "使其具备参与竞争的知识",
                    "meaning": "使他们具备……的知识",
                    "explanation": (
                        "equip sb with sth 表「为某人配备」；"
                        "同类 furnish sb with、provide sb with。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "composing poems",
                    "zh": "赋诗",
                    "pos": "v.",
                    "meaning": "创作（诗歌、乐曲）",
                    "explanation": (
                        "compose 用于诗歌、音乐创作；"
                        "「写诗」也可说 write poems，但 compose 更强调「构思成篇」。"
                    ),
                },
            ],
        },
        {
            "paragraph": 2,
            "zh": (
                "射箭、投壶、掷骰子和猜拳都属于竞技类游戏。最常见、最简单的酒令是两人猜拳："
                "双方同时伸出手指表示一到十之间的某个数，同时喊出两数之和，猜对者胜，输者罚酒一杯。"
            ),
            "en": (
                "Archery, arrow pitching, dice throwing and finger guessing are competing games. "
                "The most common and simplest way of playing the wager game is the "
                "finger-guessing game played by two drinkers. Both should stretch out their "
                "fingers at the same time to indicate a certain number from one to ten, while "
                "they both should shout out the sum of the two numbers at the same time. The one "
                "who guesses right is the winner, and the other has to pay a forfeit by drinking "
                "a cup of wine."
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "arrow pitching",
                    "zh": "投壶",
                    "pos": "n.",
                    "meaning": "投壶（古代宴饮游戏）",
                    "explanation": (
                        "pitch 有「投掷」义，arrow pitching 直译「投箭」；"
                        "投壶也有音译 touhu，正式文本首次出现宜加解释。"
                    ),
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "stretch out their fingers",
                    "zh": "伸出手指",
                    "meaning": "伸出手指",
                    "explanation": (
                        "stretch out 强调「伸展、伸出」；"
                        "「划拳」即 finger-guessing game，也可意译 morra（意大利同类游戏名）。"
                    ),
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "shout out the sum of the two numbers",
                    "zh": "喊出两数之和",
                    "meaning": "喊出两个数字的和",
                    "explanation": (
                        "sum 指「和」，数学用语；句末 at the same time 与前半句同时发生，"
                        "形成「同时出手、同时喊数」的对照。"
                    ),
                },
            ],
        },
        {
            "paragraph": 3,
            "zh": (
                "酒似乎对中国艺术家的影响胜过其他饮品，许多人是在醉中写就传世之作。"
                "醉能让人摆脱束缚，历来是部分中国艺术家释放艺术与创造才能的重要途径。"
                "李白、杜甫等许多著名诗人都爱饮酒。"
            ),
            "en": (
                "It seems that alcoholic drinks have a greater impact on Chinese artists than "
                "other beverages as many of them have produced their masterpieces in the state "
                "of drunkenness. Being drunk, which can free people from inhibitions, has always "
                "been an important way for some Chinese artists to unleash their artistic and "
                "creative talents. Many famous poets such as Li Bai and Du Fu were fond of "
                "drinking wine."
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "have a greater impact on",
                    "zh": "影响胜过其他饮品",
                    "meaning": "对……有更大的影响",
                    "explanation": (
                        "have an impact on 是高频搭配，impact 前可加 great、profound、lasting 修饰程度。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "free people from inhibitions",
                    "zh": "让人摆脱束缚",
                    "pos": "n.",
                    "meaning": "抑制、拘束感",
                    "explanation": (
                        "inhibition 指心理上的「抑制、拘谨」；"
                        "lose one's inhibitions 即「放下拘束」。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "unleash their artistic and creative talents",
                    "zh": "释放艺术与创造才能",
                    "pos": "v.",
                    "meaning": "释放、发挥",
                    "explanation": (
                        "unleash 原义「解开皮带、放出」，引申为「释放（能量、才能）」；"
                        "比 release 更有画面感。"
                    ),
                },
            ],
        },
        {
            "paragraph": 3,
            "zh": "有些中国人甚至认为，酒与艺术之间可能存在一种非常浪漫的关联。",
            "en": (
                "Some Chinese people even think there may be a very romantic connection between "
                "wine and arts."
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "a very romantic connection between",
                    "zh": "一种非常浪漫的关联",
                    "meaning": "……之间的浪漫联系",
                    "explanation": (
                        "connection between A and B；"
                        "there may be 表推测，比 there is 更谨慎，符合「认为可能」的语气。"
                    ),
                },
            ],
        },
        {
            "paragraph": 4,
            "zh": (
                "在中国，酒在社交生活中扮演着不可或缺的角色。饮酒有助于加深、巩固友谊；"
                "无论局面多么紧张，饮酒总能缓和误解与敌意。"
            ),
            "en": (
                "In China, alcohol plays an integral role in social life. Drinking wine serves to "
                "deepen and strengthen the bonds of friendship. Drinking is always used as a way "
                "to relieve misunderstanding and animosity no matter how tense the situation is."
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "plays an integral role in",
                    "zh": "扮演着不可或缺的角色",
                    "pos": "adj.",
                    "meaning": "不可或缺的，构成整体必需的",
                    "explanation": (
                        "integral 指「整体不可分割的一部分」，比 important 更强调必要性；"
                        "be integral to 也是常见搭配。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "the bonds of friendship",
                    "zh": "加深、巩固友谊",
                    "pos": "n.",
                    "meaning": "纽带，联结",
                    "explanation": (
                        "bond 指人与人之间的「联结、情谊」，如 family bonds、"
                        "strengthen the bond between A and B。"
                    ),
                },
                {
                    "type": AnnotationType.SENTENCE_PATTERN,
                    "en": "no matter how tense the situation is",
                    "zh": "无论局面多么紧张",
                    "meaning": "no matter how + 形容词 + 主语 + 系动词：无论多么……",
                    "explanation": (
                        "no matter how 引导让步状语从句，必须用陈述语序；"
                        "同类 however tense the situation is。"
                    ),
                },
            ],
        },
        {
            "paragraph": 5,
            "zh": (
                "宴会是商人寻找新商机的场合。他们试图捕捉商业趋势的细微变化，或获取对手的商业信息，"
                "以取得竞争优势。毫无疑问，宴会有助于建立、加强和巩固商业伙伴关系，酒在其中至关重要。"
            ),
            "en": (
                "Banquets are occasions where businessmen search for new business opportunities. "
                "They try to discover the slightest changes in business trends or gain their "
                "rivals' business information so as to acquire a competitive edge. Unarguably, "
                "banquets serve to form, strengthen and consolidate business partnerships and "
                "alcohol plays a key role in this process."
            ),
            "annotations": [
                {
                    "type": AnnotationType.SENTENCE_PATTERN,
                    "en": "occasions where",
                    "zh": "场合",
                    "meaning": "……的场合（定语从句）",
                    "explanation": (
                        "先行词是 occasion 时，定语从句用关系副词 where（= on which），"
                        "不用 which，因为 occasion 表「时间点/情境」。"
                    ),
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "so as to acquire a competitive edge",
                    "zh": "以取得竞争优势",
                    "meaning": "从而获得竞争优势",
                    "explanation": (
                        "so as to do 表目的，逻辑主语与主句一致；"
                        "competitive edge（竞争优势）是商务文本高频词。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "consolidate business partnerships",
                    "zh": "巩固商业伙伴关系",
                    "pos": "v.",
                    "meaning": "巩固，加强",
                    "explanation": (
                        "consolidate 常搭配 position、power、relationship；"
                        "form、strengthen、consolidate 三个动词递进，中文也应保持层次。"
                    ),
                },
            ],
        },
    ],
}


ARTICLE_TABLE_MANNERS = {
    "slug": "textbook-ch08-table-manners",
    "title": "筷子、座次与餐桌礼仪",
    "subtitle": "《中国文化概况》第 8 章 · 餐桌礼仪",
    "summary": (
        "「南尊北卑」的座次怎么排？为什么筷子不能插在米饭里？上菜顺序为何由冷到热？"
        "本篇是全章最实用的一节：既有可背诵的礼仪规则，也有大量祈使句与否定句，"
        "正好对应四六级翻译里「介绍风俗」类题目。"
    ),
    "category": ArticleCategory.TRADITIONAL_CULTURE,
    "level": ArticleLevel.CET4_ADVANCED,
    "estimated_minutes": 16,
    "source_type": ContentSourceType.TEXTBOOK,
    "source_label": TEXTBOOK_LABEL,
    "sentences": [
        {
            "paragraph": 0,
            "zh": (
                "中国人以好客著称，喜欢邀朋友到家吃饭，通常尽可能多做几道特色菜，这在中国是常规做法。"
                "但在正式宴会上，餐桌礼仪必不可少，应当遵守。"
            ),
            "en": (
                "Chinese people are well known for their hospitality. They like to invite "
                "friends to their homes for dinner. Usually, they cook as many special dishes as "
                "they can, which is a normal practice of Chinese people. But at a formal banquet, "
                "table manners are essential and should be observed."
            ),
            "explanation": (
                "「尽可能多……」用 as many + 复数名词 + as one can，是可数名词的固定句式；"
                "不可数名词则用 as much … as one can。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "are well known for their hospitality",
                    "zh": "以好客著称",
                    "meaning": "因好客而闻名",
                    "explanation": (
                        "be known for（因……而闻名）与 be known as（作为……而闻名）、"
                        "be known to（为某人所知）三者介词不同。"
                    ),
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "as many special dishes as they can",
                    "zh": "尽可能多做几道特色菜",
                    "meaning": "尽可能多地做特色菜",
                    "explanation": (
                        "as … as one can 结构中，第二个 as 后接从句，情态动词 can 后省略动词；"
                        "此处省略了 cook。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "should be observed",
                    "zh": "应当遵守",
                    "pos": "v.",
                    "meaning": "遵守，奉行",
                    "explanation": (
                        "observe 除「观察」外，还有「遵守（法规、礼仪）」义；"
                        "observe the rules / customs / a moment of silence 均属此义。"
                    ),
                },
            ],
        },
        {
            "paragraph": 0,
            "zh": (
                "正式宴会上，主人会为客人备好充足的座位。客人较多时，长者或地位高者通常被安排特定座位——"
                "位于餐桌北侧或正对房门处。「南尊北卑」的观念与中国传统礼仪密切相关。"
            ),
            "en": (
                "At a formal banquet, the host prepares adequate seats for the guests. For a "
                "large number of guests, the elderly or people of high status are usually "
                "allocated specific seats, which are at the northern side of the table or "
                "directly face the entrance to the room. The concept of \"honoured south, humble "
                "north\" is closely related with traditional Chinese etiquette."
            ),
            "explanation": (
                "「南尊北卑」是中式建筑与礼仪的方位观：坐北朝南为尊。"
                "英文无法直译这四个字，只能意译成 honoured south, humble north 并靠上下文说明。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "are usually allocated specific seats",
                    "zh": "通常被安排特定座位",
                    "pos": "v.",
                    "meaning": "分配，拨给",
                    "explanation": (
                        "allocate sth to sb（把某物分配给某人）的被动式；"
                        "allocate 强调「按计划分配」，比 give 正式。"
                    ),
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "directly face the entrance to the room",
                    "zh": "正对房门",
                    "meaning": "正对房间入口",
                    "explanation": (
                        "face 作动词「朝向」，可直接接宾语；"
                        "entrance to（……的入口）用 to，不用 of。"
                    ),
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "honoured south, humble north",
                    "zh": "南尊北卑",
                    "meaning": "以南方为尊、北方为卑",
                    "explanation": (
                        "形容词并列 + 方位名词，靠逗号分隔保持对称；"
                        "这类四字格意译时优先保结构，其次才保字面。"
                    ),
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": (
                "客人落座后，主人向客人敬酒，同时说「先干为敬」。随后主人与客人饮尽杯中酒，再斟满，"
                "为下一轮敬酒做准备。"
            ),
            "en": (
                "Once the guests are seated, the host proposes a toast to the guests while saying "
                '"Drink first to show respect". Then the host and the guests drain their glasses, '
                "refill them and prepare for the next round of toasts."
            ),
            "explanation": (
                "「先干为敬」直译 Drink first to show respect，四个词把「先喝」与「示敬」的因果关系说清，"
                "比音译 xianganweijing 有效得多。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "Once the guests are seated",
                    "zh": "客人落座后",
                    "meaning": "客人一经就座",
                    "explanation": (
                        "once 作连词表「一……就」，比 when 更强调先后紧接；"
                        "be seated 是「就座」的状态表达。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "drain their glasses",
                    "zh": "饮尽杯中酒",
                    "pos": "v.",
                    "meaning": "喝干，一饮而尽",
                    "explanation": (
                        "drain 本义「排干」，用于饮酒即「干杯」；"
                        "同义表达 empty one's glass、finish one's drink。"
                    ),
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": (
                "中国的祝酒词是「干杯」。按传统，客人应一饮而尽，并与在座每位各饮一杯。"
                "酒量小的人最好事先说明，以免尴尬。全场共敬三次（传统上象征友谊）完全可以，"
                "不必与每个人单独碰杯。也可以说「为你的健康干杯」「为我们的友谊干杯」等。"
            ),
            "en": (
                "The Chinese toast with the word ganbei (bottoms up), and traditionally the "
                "guests are expected to drain their glass in one swig and to drink one glass "
                "with each person present. For those with low alcohol tolerance, it is wise to "
                "declare this beforehand in order to avoid awkward situations. It is perfectly "
                "acceptable to have three toasts (traditionally signifying friendship) with the "
                'entire company, rather than one separate toast for every individual present. '
                'Some other toasts can be offered: "Toast to your health", "Toast to our '
                'friendship", etc.'
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "in one swig",
                    "zh": "一饮而尽",
                    "pos": "n.",
                    "meaning": "一大口，一口气喝完",
                    "explanation": (
                        "swig 指「大口喝」，in one swig 即「一口闷」；"
                        "bottoms up 是「干杯」的口语说法。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "low alcohol tolerance",
                    "zh": "酒量小",
                    "pos": "n.",
                    "meaning": "酒量低，不耐酒",
                    "explanation": (
                        "tolerance 指「耐受度」；"
                        "「酒量好」即 have a high tolerance for alcohol。"
                    ),
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "have three toasts",
                    "zh": "全场共敬三次",
                    "meaning": "敬三轮酒",
                    "explanation": (
                        "「敬三次」不能说 toast three times（那指动作重复），"
                        "而应用 have three toasts，因为 toast 在此是可数名词。"
                    ),
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": (
                "上菜顺序由冷到热。热菜应从主宾对面座位的左侧开始上。宴席先上至少四道凉菜，"
                "再上热荤素主菜；接着上汤（粤式餐厅除外）；米饭、面条、饺子等主食最后上。"
                "主人往往宁肯点多，也不愿出现菜被吃光的尴尬。"
            ),
            "en": (
                "The serving order of courses is from cold to hot. Hot entrees should be served "
                "starting on the left of the seat across from the main guests. The meal then "
                "begins with a set of at least four cold dishes followed by the main courses of "
                "hot meat and vegetable dishes. Soup is served next (unless in Guangdong-style "
                "restaurants); and the local staples such as rice, noodles and dumplings are "
                "served last. Hosts tend to over-order food to avoid the embarrassment that all "
                "the food should be consumed."
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "The serving order of courses",
                    "zh": "上菜顺序",
                    "pos": "n.",
                    "meaning": "一道菜；菜序",
                    "explanation": (
                        "course 指宴席上的「一道菜」，如 main course（主菜）、"
                        "a three-course meal（三道菜的餐）。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "the local staples",
                    "zh": "主食",
                    "pos": "n.",
                    "meaning": "主食",
                    "explanation": (
                        "staple 指「主食、主要农产品」，staple food 即主食；"
                        "米饭、面条、馒头都是 Chinese staples。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "tend to over-order food",
                    "zh": "往往宁肯点多",
                    "pos": "v.",
                    "meaning": "过量点菜",
                    "explanation": (
                        "over- 前缀表「过度」，如 overeat（吃撑）、overcharge（多收费）；"
                        "tend to 表习惯性倾向。"
                    ),
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": (
                "为表示好客，主人可能用自己的筷子给客人夹菜，这是礼貌的表示。"
                "恰当的做法是：无论夹的是什么，都吃下去，并称赞美味。"
            ),
            "en": (
                "To demonstrate his hospitality, the host may pick up some dishes for the guests "
                "with his own chopsticks. This is a sign of politeness. The appropriate thing to "
                "do is to eat whatever it is and say how delicious it is."
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "To demonstrate his hospitality",
                    "zh": "为表示好客",
                    "meaning": "为了表现好客",
                    "explanation": (
                        "不定式置于句首作目的状语；"
                        "demonstrate 比 show 正式，常搭配 concern、commitment、hospitality。"
                    ),
                },
                {
                    "type": AnnotationType.SENTENCE_PATTERN,
                    "en": "The appropriate thing to do is to",
                    "zh": "恰当的做法是",
                    "meaning": "合适的做法是……",
                    "explanation": (
                        "不定式作表语，前后两个 to 需呼应；"
                        "同类 The best way to do it is to …。"
                    ),
                },
            ],
        },
        {
            "paragraph": 2,
            "zh": "握筷子的正确方式是握在中间，确保两端齐平。使用筷子有一些禁忌。",
            "en": (
                "The correct way of holding chopsticks is to hold chopsticks in the middle, "
                "making sure that the ends are even. There are some taboos about using "
                "chopsticks."
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "the ends are even",
                    "zh": "两端齐平",
                    "pos": "adj.",
                    "meaning": "齐平的，一般高的",
                    "explanation": (
                        "even 此处指「齐平、等高」，不是「偶数」；"
                        "「长短不齐」即 uneven。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "taboos",
                    "zh": "禁忌",
                    "pos": "n.",
                    "meaning": "禁忌，忌讳",
                    "explanation": (
                        "taboo 可数，常用复数；"
                        "「触犯禁忌」译 break a taboo，不用 violate。"
                    ),
                },
            ],
        },
        {
            "paragraph": 2,
            "zh": (
                "不要把筷子竖插在饭碗里，因为在中国大部分地区，这表示饭是给逝者吃的。"
                "把筷子放在碗或盘子旁边。不要在菜上方挥舞筷子，也不要用筷子敲碗——只有乞丐才敲碗，"
                "所以这样做不礼貌。不要吮吸筷子末端，也不要长时间含在嘴里。"
                "绝不要用筷子指人，也不要用筷子戳食物来取食。这些都被视为不礼貌、粗鲁的行为。"
            ),
            "en": (
                "Don't stick your chopsticks upright in the rice bowl because, in most parts of "
                "China, it indicates the food is for the dead. Lay them beside your bowl or "
                "plate. Don't wave chopsticks above the dishes. Don't tap on your bowl with your "
                "chopsticks. Beggars tap on their bowls, so this is not polite. Avoid sucking the "
                "ends of your chopsticks or keeping them in your mouth for a long time. Never "
                "point at someone with your chopsticks and do not use them to prick food in "
                "order to pick it up. These are also regarded as impolite and rude."
            ),
            "explanation": (
                "这一串禁忌句全是祈使句，英文也用 Don't / Avoid / Never 开头，"
                "三种否定手段交替使用，避免连续五个 Don't 造成的单调。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "stick your chopsticks upright in the rice bowl",
                    "zh": "把筷子竖插在饭碗里",
                    "meaning": "把筷子直立插在饭里",
                    "explanation": (
                        "upright 作补语表状态；stick 在此是「插入」，"
                        "过去式 stuck，与 stick（棍子）同形不同义。"
                    ),
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "Beggars tap on their bowls",
                    "zh": "只有乞丐才敲碗",
                    "meaning": "乞丐才敲碗（讨饭）",
                    "explanation": (
                        "tap on 表「轻敲」，与 knock（重击）不同；"
                        "此处用乞丐讨饭的联想解释禁忌来源，是文化类说明文常见的「溯源」写法。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "prick food",
                    "zh": "戳食物",
                    "pos": "v.",
                    "meaning": "刺，戳",
                    "explanation": (
                        "prick 指用尖物轻刺，如 prick a balloon；"
                        "「用筷子戳」译 prick / stab with chopsticks，后者语气更重。"
                    ),
                },
            ],
        },
        {
            "paragraph": 2,
            "zh": (
                "中国人从小就被教导「站有站相、坐有坐相、吃有吃相」，并接受餐桌礼仪训练。"
                "训练内容包括如何选座、如何对长辈彬彬有礼、如何握筷，以及何时说话要风趣幽默。"
            ),
            "en": (
                'Chinese people are taught from childhood to "stand properly, sit properly and '
                'eat properly", and receive training about table manners. The training includes '
                "seat selection, being courteous to the elderly, how to hold chopsticks, and "
                "when to speak cheerfully and humorously."
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "stand properly, sit properly and eat properly",
                    "zh": "站有站相、坐有坐相、吃有吃相",
                    "meaning": "站、坐、吃都要有规矩",
                    "explanation": (
                        "中文三段对偶，英文只能用同一个副词 properly 重复三次，"
                        "重复在这里不是缺点，而是保留原文节奏的唯一办法。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "being courteous to the elderly",
                    "zh": "对长辈彬彬有礼",
                    "pos": "adj.",
                    "meaning": "有礼貌的，恭敬的",
                    "explanation": (
                        "be courteous to sb；名词 courtesy（礼貌）。"
                        "与 polite 相比，courteous 更强调「出于尊重的礼数」。"
                    ),
                },
            ],
        },
        {
            "paragraph": 2,
            "zh": "尽管有些年轻人觉得这些规矩繁琐而拘束，但餐桌礼仪依然存在，相关的中国传统也因此得以保留。",
            "en": (
                "Although some youngsters feel these are tedious and restrictive, the rules of "
                "table manners still remain, and the Chinese traditions concerned are thus "
                "preserved."
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "tedious and restrictive",
                    "zh": "繁琐而拘束",
                    "pos": "adj.",
                    "meaning": "冗长乏味的；限制性的",
                    "explanation": (
                        "原书译为「乏味的和受限制的」，是两个形容词的直译叠加；"
                        "中文表达习惯用「繁琐而拘束」更自然。"
                    ),
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "the Chinese traditions concerned",
                    "zh": "相关的中国传统",
                    "meaning": "所涉及的/相关的中国传统",
                    "explanation": (
                        "concerned 作后置定语意为「相关的、涉及的」；"
                        "前置时（a concerned look）则意为「担忧的」，位置决定词义。"
                    ),
                },
            ],
        },
    ],
}


CH08_WINE_ARTICLES = [
    ARTICLE_WINE_FEASTS,
    ARTICLE_WINE_GAMES,
    ARTICLE_TABLE_MANNERS,
]
