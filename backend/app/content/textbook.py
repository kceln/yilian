"""教材配套素材：转录自《中国文化概况》（批注版 · 英汉对照）。

来源与用途
----------
本文件内容按用户提供的教材扫描件（F:\\中国文化概况）逐段转录整理，保留教材原有的
中英对照关系与页面上标注的重点词汇。**这不是历年真题**，source_type 统一为
TEXTBOOK，source_label 写明书名，避免与平台原创素材、真题混淆。

当前覆盖范围
------------
《中国文化概况》Overview（概述）章的第 1、2 节：

* ``textbook-overview-national-symbols`` —— 国家象征：国旗、国徽与国歌
* ``textbook-overview-capital-geography`` —— 首都北京与疆域地理

教材为扫描件、无文字层，内容由逐页转录得到，个别标点按中文出版规范统一为全角，
词句未做改写。后续章节按同样的结构追加即可。

偏移量约定
----------
与 app/content/articles.py 一致：标注位置由 `_locate()` 反查子串得到，子串必须唯一。
"""

from __future__ import annotations

from app.models.article import (
    AnnotationType,
    ArticleCategory,
    ArticleLevel,
    ContentSourceType,
)

from app.content.textbook_ch07 import CHAPTER7_ARTICLES
from app.content.textbook_ch08 import CH08_ARTICLES
from app.content.textbook_ch08b import CH08_TEA_ARTICLES
from app.content.textbook_ch08c import CH08_WINE_ARTICLES

TEXTBOOK_LABEL = (
    "转录自教材《中国文化概况》（批注版·英汉对照）概述章，教材配套素材，非历年真题"
)

TEXTBOOK_SOURCE = ContentSourceType.TEXTBOOK


ARTICLE_NATIONAL_SYMBOLS = {
    "slug": "textbook-overview-national-symbols",
    "title": "国家象征：国旗、国徽与国歌",
    "subtitle": "《中国文化概况》概述章 · 第 1 节",
    "summary": (
        "从国庆节、五星红旗到国徽与《义勇军进行曲》，国家象征是最容易被考到的"
        "「中国话题」开篇。本节练习「以……为标志」「象征着」等高频结构，"
        "以及机构名、专有名词的固定译法。"
    ),
    "category": ArticleCategory.TRADITIONAL_CULTURE,
    "level": ArticleLevel.CET6_ADVANCED,
    "estimated_minutes": 12,
    "source_type": TEXTBOOK_SOURCE,
    "source_label": TEXTBOOK_LABEL,
    "sentences": [
        {
            "paragraph": 0,
            "zh": "1949年10月1日，中国庆祝10月1日为国庆日，以纪念中华人民共和国成立。",
            "en": (
                "The Chinese celebrate 1 October as the National Day in honour of "
                "the founding of the People's Republic of China (PRC) on 1 October 1949."
            ),
            "explanation": (
                "「以纪念……」在英语里不写 to remember，而用 in honour of，"
                "这是纪念性活动、纪念日的高频固定搭配。日期表达上，"
                "英语习惯先说 celebrate 1 October as…，把「庆祝某日为某节日」合并成一个动宾结构。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "in honour of",
                    "zh": "以纪念",
                    "pos": "介词短语",
                    "meaning": "为纪念……；向……致敬",
                    "explanation": (
                        "honour 在此不是「荣誉」，而是「敬意」。in honour of 后接纪念的对象，"
                        "比 in memory of 更强调「致敬」而非「追思」，纪念日、纪念活动都用它。"
                    ),
                    "example_en": "A ceremony was held in honour of the scientists who developed the vaccine.",
                    "example_zh": "人们举行仪式，向研发疫苗的科学家致敬。",
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "the National Day",
                    "zh": "国庆日",
                    "pos": "n.",
                    "meaning": "国庆日；国庆节",
                    "explanation": (
                        "节日名称作专有名词处理，National Day 首字母大写并加定冠词，"
                        "与 the Spring Festival 同类。"
                    ),
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": (
                "1949年9月27日，中国人民政治协商会议第一次全体会议通过了"
                "以五星红旗为中华人民共和国国旗的建议。"
            ),
            "en": (
                "On 27 September 1949, the First Plenary Session of the Chinese People's "
                "Political Consultative Conference (CPPCC) approved the proposal for using "
                "the Five-Starred Flag as the National Flag of the PRC."
            ),
            "explanation": (
                "这句是典型的「某会议通过了某建议」句式。中文的「通过了」在英语里"
                "要区分 approve（批准、通过提案）与 adopt（正式采纳并采用），"
                "本句是审议提案，用 approve 更准确。长机构名首次出现给出全称并附缩写，"
                "是正式文本的通行做法。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "Plenary Session",
                    "zh": "全体会议",
                    "pos": "名词短语",
                    "meaning": "全体会议（plenary 意为「全体出席的」）",
                    "explanation": (
                        "plenary 是政治、学术会议文本里的高频形容词，"
                        "the First Plenary Session 即「一届一次全体会议」，"
                        "不要译成 all-member meeting。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "approved",
                    "zh": "通过了",
                    "pos": "v.",
                    "meaning": "批准；通过（提案、决议）",
                    "explanation": (
                        "「通过决议/提案」用 approve，强调审议后予以认可；"
                        "与下文 adopt（采纳并正式采用）构成对照，是四六级翻译的常见考点。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "the proposal",
                    "zh": "建议",
                    "pos": "n.",
                    "meaning": "提案，建议（会议文件中的正式提议）",
                    "explanation": (
                        "proposal 比 suggestion 正式，专用于会议、方案语境；"
                        "「通过某项建议」规范译法是 approve the proposal。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "the Five-Starred Flag",
                    "zh": "五星红旗",
                    "pos": "n.",
                    "meaning": "五星红旗（国旗的固定译名）",
                    "explanation": (
                        "「五星」指五颗星，不是五角的五个角，因此用 Five-Starred 而不是 "
                        "Five-Angled；这是国名、旗帜名等专有译法，必须按固定译名记。"
                    ),
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": "国旗的红色象征着革命，而新兴的黄色象征着从广阔的红色土地上散布出金色的灿烂光芒。",
            "en": (
                "The red colour of the flag symbolises revolution and the yellow colour "
                "of the stars the golden brilliant rays radiating from the vast red land."
            ),
            "explanation": (
                "后半句省略了重复的谓语 symbolises（the yellow colour of the stars "
                "[symbolises] the golden brilliant rays），英文靠省略避免重复，"
                "翻译成中文时反而要把「象征着」补出来，否则读者会断句困难。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "symbolises revolution",
                    "zh": "象征着革命",
                    "pos": "v.",
                    "meaning": "象征（英式拼写 -ise，美式 symbolize）",
                    "explanation": (
                        "symbolise / symbolize、signify、stand for 都可表「象征」，"
                        "其中 symbolise 最中性常用，正式文体首选。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "radiating from",
                    "zh": "散布出",
                    "pos": "v.-ing",
                    "meaning": "从……辐射、散发而出",
                    "explanation": (
                        "radiate 本义是「辐射」，用于光线时表「向四周散发」；"
                        "此处作后置定语修饰 rays。"
                    ),
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "the vast red land",
                    "zh": "广阔的红色土地",
                    "pos": "名词短语",
                    "meaning": "广袤的红色土地",
                    "explanation": "vast 强调「辽阔」，比 big / large 更适合land、territory 等地理名词。",
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": "四颗小星围绕一颗大星的设计，标志着中国人民在中国共产党的领导下团结。",
            "en": (
                "The design of four smaller stars surrounding a bigger one signifies "
                "the unity of the Chinese people under the leadership of the "
                "Communist Party of China (CPC)."
            ),
            "explanation": (
                "中文的「……的设计」是主语中心词，英语用 The design of … 承接；"
                "「标志着」在此不是「标记时间」，而是「意味着、表示」，"
                "用 signifies 比 marks 更贴切。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "signifies",
                    "zh": "标志着",
                    "pos": "v.",
                    "meaning": "表示，意味着（较 mean 正式）",
                    "explanation": (
                        "signify 常用于象征、标志等抽象意义，与 symbolise 近义；"
                        "「标志着」不要一律译成 mark，mark 更偏「标记、纪念」。"
                    ),
                    "example_en": "A red lantern signifies good fortune in Chinese culture.",
                    "example_zh": "在中国文化中，红灯笼象征着好运。",
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "under the leadership of",
                    "zh": "在中国共产党的领导下",
                    "pos": "介词短语",
                    "meaning": "在……的领导下",
                    "explanation": (
                        "「在……领导下」是政治、文化类文本的高频搭配，"
                        "固定用 under the leadership of，介词必须是 under。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "surrounding",
                    "zh": "围绕",
                    "pos": "v.-ing",
                    "meaning": "环绕，围绕",
                    "explanation": "现在分词作后置定语，等于 four smaller stars which surround a bigger one。",
                },
            ],
        },
        {
            "paragraph": 2,
            "zh": "1950年6月18日，政协第一届全国委员会第二次会议通过了中华人民共和国国徽的设计和插图。",
            "en": (
                "On 18 June 1950, the Second Session of the First CPPCC National Committee "
                "adopted the design and illustration of the National Emblem of the PRC."
            ),
            "explanation": (
                "同是「通过」，这里用 adopted 而非 approved："
                "国徽的设计方案是被正式采纳并采用的，adopt 强调「采纳并采用」。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "adopted",
                    "zh": "通过了",
                    "pos": "v.",
                    "meaning": "采纳；正式通过并采用",
                    "explanation": (
                        "adopt 与 approve 的差别是四六级翻译的常见考点："
                        "approve 侧重「批准、认可」，adopt 侧重「采纳并付诸使用」。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "illustration",
                    "zh": "插图",
                    "pos": "n.",
                    "meaning": "插图；图示",
                    "explanation": "此处指国徽的图案图样，与 design 并列，都属于国徽的构成要素。",
                },
            ],
        },
        {
            "paragraph": 2,
            "zh": "同年9月20日，毛泽东主席下令颁布国徽。",
            "en": (
                "On 20 September that year, Chairman Mao Zedong ordered the promulgation "
                "of the National Emblem."
            ),
            "explanation": (
                "「下令颁布」是两个动作，英语用 ordered the promulgation of 把第二个动作"
                "名词化，这是正式文本压缩句子的常用手段。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "promulgation",
                    "zh": "颁布",
                    "pos": "n.",
                    "meaning": "颁布，公布（动词 promulgate）",
                    "explanation": (
                        "promulgate 专用于法律法规、命令的正式公布，"
                        "名词形式 promulgation 常见于法律文本。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "ordered",
                    "zh": "下令",
                    "pos": "v.",
                    "meaning": "命令，下令",
                    "explanation": "order 后接名词时表「下令做某事」，比 asked 更符合上下级关系。",
                },
            ],
        },
        {
            "paragraph": 3,
            "zh": (
                "它由国旗、天安门、齿轮和谷穗的图案组成，象征着1919年五四运动以来"
                "中国人民的新民主主义革命和工人阶级在工农联盟基础上领导的人民民主专政下的"
                "新中国的诞生。"
            ),
            "en": (
                "Composed of patterns of the National Flag, the Tian'anmen Gate, a cogwheel "
                "and ears of grain, it symbolises the New-Democratic Revolution of the "
                "Chinese people since the 4 May Movement in 1919 and the birth of New China "
                "under the people's democratic dictatorship led by the working class on the "
                "basis of the worker-peasant alliance."
            ),
            "explanation": (
                "这句是全书最典型的「长定语」难点：中文把「工人阶级在工农联盟基础上领导的"
                "人民民主专政下的新中国」层层套叠，英语则拆成 be composed of 引导的分词短语"
                "＋ under / led by / on the basis of 三个介词结构，逐层往后挂。"
                "翻译时先把主干「它象征着……的诞生」立住，再补修饰成分。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "Composed of",
                    "zh": "组成",
                    "pos": "过去分词短语",
                    "meaning": "由……组成",
                    "explanation": (
                        "be composed of / consist of / be made up of 都表「由……组成」，"
                        "compose 用被动，consist 用主动且不用于被动语态，这是常考区别。"
                    ),
                    "example_en": "The panel is composed of five experts from different fields.",
                    "example_zh": "该专家组由五位不同领域的专家组成。",
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "a cogwheel and ears of grain",
                    "zh": "齿轮和谷穗",
                    "pos": "名词短语",
                    "meaning": "齿轮与谷穗（国徽图案的固定译法）",
                    "explanation": (
                        "「谷穗」不用 grain ears 以外的生造词，ears of grain 是固定搭配；"
                        "cogwheel 指齿轮，比 gear 更具体。"
                    ),
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "on the basis of",
                    "zh": "基础上",
                    "pos": "介词短语",
                    "meaning": "在……的基础上",
                    "explanation": "「在……基础上」固定译 on the basis of，也可用 based on，但前者更正式。",
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "the worker-peasant alliance",
                    "zh": "工农联盟",
                    "pos": "名词短语",
                    "meaning": "工农联盟（固定译法）",
                    "explanation": (
                        "「工农」合写为 worker-peasant，中间用连字符；"
                        "alliance 表「联盟」，不要译成 union。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "symbolises",
                    "zh": "象征着",
                    "pos": "v.",
                    "meaning": "象征，代表",
                    "explanation": "与第三句的 symbolises revolution 同一用法，注意英式拼写。",
                },
            ],
        },
        {
            "paragraph": 4,
            "zh": (
                "《义勇军进行曲》创作于1935年，由诗人田汉作词，作曲家聂耳作曲，"
                "纪念上世纪30年代在东北抗击日本侵略者的先烈。"
            ),
            "en": (
                "March of the Volunteers was written in 1935 with lyrics by the poet Tian Han "
                "and music by the composer Nie Er, honouring those who went to the front to "
                "fight the Japanese invaders in northeast China in the 1930s."
            ),
            "explanation": (
                "「由某人作词、某人作曲」用 with lyrics by … and music by … 的并列结构，"
                "比 was written by A and B 更清楚地区分了词与曲。"
                "「纪念先烈」用现在分词 honouring 作伴随状语，主语仍是前面的歌曲。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "March of the Volunteers",
                    "zh": "《义勇军进行曲》",
                    "pos": "n.",
                    "meaning": "《义勇军进行曲》（中华人民共和国国歌固定译名）",
                    "explanation": (
                        "国歌译名是固定专名，不能按字面译成 Volunteer Army March；"
                        "march 此处是名词「进行曲」。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "lyrics",
                    "zh": "作词",
                    "pos": "n.",
                    "meaning": "歌词（常用复数）",
                    "explanation": (
                        "lyrics 表示歌词时习惯用复数；作曲对应 music 或 compose the music，"
                        "「作词」不用 write words。"
                    ),
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "went to the front to fight the Japanese invaders",
                    "zh": "抗击日本侵略者",
                    "pos": "动词短语",
                    "meaning": "奔赴前线抗击日本侵略者",
                    "explanation": (
                        "「前线」是 the front，「抗击侵略者」用 fight the invaders；"
                        "invader 比 aggressor 更常用于战争语境的具体指称。"
                    ),
                },
            ],
        },
        {
            "paragraph": 4,
            "zh": (
                "1949年9月27日，中国人民政治协商会议第一届全体会议决定，"
                "《中华人民共和国国歌》为新中国临时国歌，1982年12月4日，"
                "全国人民代表大会正式通过《中华人民共和国国歌》。"
            ),
            "en": (
                "Designated upon its creation as the provisional National Anthem of New China "
                "on 27 September 1949, at the First Plenary Session of the CPPCC, the song was "
                "officially adopted as the National Anthem of the PRC on 4 December 1982 by "
                "the National People's Congress (NPC)."
            ),
            "explanation": (
                "原文是两个时间点、两次决定，英语把 1949 年的部分处理成过去分词短语"
                "前置作状语（Designated upon its creation as…），主干留给 1982 年的正式通过，"
                "这样时间线索更清晰，也避免句子出现两个并列谓语。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "provisional",
                    "zh": "临时",
                    "pos": "adj.",
                    "meaning": "临时的，暂定的",
                    "explanation": (
                        "provisional 强调「暂行、待正式确定」，"
                        "与 temporary（时间上短暂）不同，法律、政治文本多用前者。"
                    ),
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "officially adopted",
                    "zh": "正式通过",
                    "pos": "动词短语",
                    "meaning": "正式通过、正式采用",
                    "explanation": "officially 与 adopt 搭配，强调程序上的正式性，与 provisional 形成对照。",
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "the National People's Congress (NPC)",
                    "zh": "全国人民代表大会",
                    "pos": "n.",
                    "meaning": "全国人民代表大会（缩写 NPC）",
                    "explanation": (
                        "中国国家机关名称有固定译法：全国人民代表大会 the National People's "
                        "Congress，中国人民政治协商会议 the Chinese People's Political "
                        "Consultative Conference，缩写首次出现时用括号给出。"
                    ),
                },
            ],
        },
    ],
}


ARTICLE_CAPITAL_GEOGRAPHY = {
    "slug": "textbook-overview-capital-geography",
    "title": "首都北京与疆域地理",
    "subtitle": "《中国文化概况》概述章 · 第 2 节",
    "summary": (
        "首都的定位、陆地面积、四至范围、邻国与海域，是「中国概况」类翻译题的标准骨架。"
        "本节集中练习「位于……」「从……延伸到……」等方位表达，以及国名、海域名的规范译法。"
    ),
    "category": ArticleCategory.SOCIAL_DEVELOPMENT,
    "level": ArticleLevel.CET4_ADVANCED,
    "estimated_minutes": 10,
    "source_type": TEXTBOOK_SOURCE,
    "source_label": TEXTBOOK_LABEL,
    "sentences": [
        {
            "paragraph": 0,
            "zh": "北京成为中华人民共和国的首都，后来更名为北京。",
            "en": (
                "On 27 September 1949, the First Plenary Session of the CPPCC unanimously "
                "adopted a resolution making Beiping, renamed Beijing as of the day, "
                "capital of the PRC."
            ),
            "explanation": (
                "「决议将北平改名为北京，定为首都」在英语里用一个 making + 宾补结构就能承载："
                "making Beiping … capital of the PRC。中间的 renamed Beijing as of the day "
                "是插入成分，补充说明改名这一同时发生的动作。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "renamed Beijing",
                    "zh": "更名为北京",
                    "pos": "过去分词短语",
                    "meaning": "改名为北京",
                    "explanation": (
                        "rename A B 表示「把 A 改名为 B」，教材此处写作 renamed Beijing，"
                        "省略了宾语，是插入语的压缩写法。"
                    ),
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "capital of the PRC",
                    "zh": "中华人民共和国的首都",
                    "pos": "名词短语",
                    "meaning": "中华人民共和国首都",
                    "explanation": "capital of … 作宾补，说明北平被定为首都，中间不加 as。",
                },
            ],
        },
        {
            "paragraph": 0,
            "zh": (
                "北京市不仅是国家的政治中心，而且是经济、科学、文化和教育的中心。"
                "作为中国著名的古都之一，北京以众多名胜古迹和风景秀丽而闻名，如紫禁城，"
                "它是中国最大、保存最完好的古建筑集合。天坛是明清皇帝祭祀和举行庄严仪式的平台；"
                "颐和园，明十三陵，八达岭长城。"
            ),
            "en": (
                "Beijing is not only the nation's political centre, but also serves as its "
                "economic, scientific, cultural, and educational heart. As one of the famous "
                "ancient capital cities in China, Beijing is famous for its many places of "
                "historic interest and scenic beauty, like the Forbidden City, the largest and "
                "best-preserved collection of ancient buildings in China; the Temple of Heaven, "
                "a platform for the Ming and Qing emperors to perform sacrifices and solemn "
                "rites; the Summer Palace; the Ming Tombs; the Badaling section of the Great Wall."
            ),
            "explanation": (
                "「不仅是……而且是……」用 not only … but also …；后半句的列举是英语典型的"
                "「总—分」结构：先总说 famous for its many places of historic interest and "
                "scenic beauty，再用 like 引出五个例子，每个例子后面可以挂同位语补充说明。"
                "注意例子里只有前两个带说明，后三个直接并列，这就是英语列举的「详略自由」。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.SENTENCE_PATTERN,
                    "en": "not only the nation's political centre, but also",
                    "zh": "不仅是国家的政治中心，而且是",
                    "pos": "关联结构",
                    "meaning": "不仅是……而且是……",
                    "explanation": (
                        "not only 置于句首时主句要部分倒装，但本句 not only 在句中，"
                        "因此保持正常语序；but also 后的 serves as 与前面的 is 并列。"
                    ),
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "places of historic interest and scenic beauty",
                    "zh": "名胜古迹和风景秀丽",
                    "pos": "名词短语",
                    "meaning": "名胜古迹与风景胜地",
                    "explanation": (
                        "「名胜古迹」的固定译法是 places of historic interest and scenic beauty，"
                        "也可简作 scenic spots and historical sites。"
                    ),
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "best-preserved collection of ancient buildings",
                    "zh": "保存最完好的古建筑集合",
                    "pos": "名词短语",
                    "meaning": "保存最完好的古建筑群",
                    "explanation": "「保存最完好的」用最高级加过去分词 best-preserved，构词紧凑。",
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "perform sacrifices and solemn rites",
                    "zh": "祭祀和举行庄严仪式",
                    "pos": "动词短语",
                    "meaning": "举行祭祀与庄严仪式",
                    "explanation": (
                        "「祭祀」是 perform sacrifices，「仪式」是 rites；"
                        "perform 与 rites / ceremonies 搭配，不用 do。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "the Forbidden City",
                    "zh": "紫禁城",
                    "pos": "n.",
                    "meaning": "紫禁城（今故宫，英文固定译名）",
                    "explanation": "「紫禁城」的固定译名是 the Forbidden City，不可逐字译成 Purple Forbidden City。",
                },
            ],
        },
        {
            "paragraph": 1,
            "zh": (
                "中华人民共和国位于亚洲大陆东部，太平洋西岸，陆地面积约960万平方公里，"
                "是世界上第三大国，仅次于俄罗斯和加拿大。"
            ),
            "en": (
                "Located in the east of the Asian continent, on the western shore of the "
                "Pacific Ocean, the PRC has a land area of about 9.6 million square kilometres, "
                "and is the third largest country in the world, next only to Russia and Canada."
            ),
            "explanation": (
                "「位于……」用 Located in / on 引导的分词短语作状语，两个方位介词分别对应"
                "「东部」（in the east of）与「西岸」（on the western shore of）。"
                "「仅次于」用 next only to，比 second only to 更书面。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "on the western shore of the Pacific Ocean",
                    "zh": "太平洋西岸",
                    "pos": "介词短语",
                    "meaning": "在太平洋西岸",
                    "explanation": "「岸」用 shore，与海岸线搭配；「东/西/南/北岸」用 eastern / western 等形容词形式。",
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "a land area of about 9.6 million square kilometres",
                    "zh": "陆地面积约960万平方公里",
                    "pos": "名词短语",
                    "meaning": "约 960 万平方公里的陆地面积",
                    "explanation": (
                        "面积表达是 land area；数字 9.6 million 按英语三位分级，"
                        "不写成 960 万。"
                    ),
                },
                {
                    "type": AnnotationType.PHRASE,
                    "en": "next only to",
                    "zh": "仅次于",
                    "pos": "介词短语",
                    "meaning": "仅次于，仅次于……之后",
                    "explanation": "「仅次于」还可译 second only to，两者都常见，next only to 更简洁。",
                },
            ],
        },
        {
            "paragraph": 2,
            "zh": (
                "从北到南，中国的领土从漠河以北的黑龙江和终点一直延伸到南沙群岛最南端的曾母暗沙，"
                "从西到东这个国家从最西端的帕米尔高原延伸到黑龙江和乌苏里江的汇合处。"
            ),
            "en": (
                "From north to south, the territory of China stretches from the midpoint of the "
                "Heilongjiang River, north of the town of Mohe, to Zengmu'ansha at the "
                "southernmost tip of the Nansha Islands. From west to east, the country extends "
                "from its westernmost point on the Pamir Plateau to the confluence of the "
                "Heilongjiang River and Wusulijiang River."
            ),
            "explanation": (
                "两句都用 from … to … 框架，但动词换了：stretch 强调「绵延的长度」，"
                "extend 强调「向外延伸的幅度」，教材用词是有意区分的。"
                "地名「漠河」处理为 the town of Mohe，用同位语点明是城镇。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "stretches from",
                    "zh": "一直延伸到",
                    "pos": "v.",
                    "meaning": "绵延，延伸（强调长度）",
                    "explanation": (
                        "stretch 指空间或时间上的「延展」，多用于领土、道路、山脉等线性对象。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "extends from its westernmost point",
                    "zh": "从最西端的帕米尔高原延伸到",
                    "pos": "v.",
                    "meaning": "自……向外延伸",
                    "explanation": (
                        "extend 侧重「向外伸展、扩大范围」；与 stretch 相比，"
                        "extend 更强调方向与幅度的延展。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "the confluence of",
                    "zh": "汇合处",
                    "pos": "n.",
                    "meaning": "（河流的）汇流处，交汇处",
                    "explanation": "confluence 专指河流交汇处，也可引申为「汇聚」，是地理类文本的高分词。",
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "the southernmost tip",
                    "zh": "最南端",
                    "pos": "名词短语",
                    "meaning": "最南端",
                    "explanation": "「最……的」用 -most 后缀：southernmost / northernmost / easternmost / westernmost。",
                },
            ],
        },
        {
            "paragraph": 3,
            "zh": (
                "中国与朝鲜民主主义人民共和国，蒙古，俄罗斯，哈萨克斯坦，吉尔吉斯斯坦，"
                "塔吉克斯坦，阿富汗，巴基斯坦，印度，尼泊尔，不丹，缅甸，老挝，越南，韩国，"
                "日本，菲律宾，文莱，马来西亚和印度尼西亚接壤。"
            ),
            "en": (
                "China is bordered by the Democratic People's Republic of Korea, Mongolia, "
                "Russia, Kazakhstan, Kyrgyzstan, Tajikistan, Afghanistan, Pakistan, India, "
                "Nepal, Bhutan, Myanmar, Laos, Vietnam, the Republic of Korea, Japan, the "
                "Philippines, Brunei, Malaysia and Indonesia."
            ),
            "explanation": (
                "「与……接壤」用 be bordered by，主动形式 border 也可，但被动更常见于地理描述。"
                "国名难点在「朝鲜」与「韩国」：前者用全称 the Democratic People's Republic of "
                "Korea，后者用 the Republic of Korea，不能都写 Korea。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "is bordered by",
                    "zh": "接壤",
                    "pos": "v.",
                    "meaning": "与……接壤，以……为边界",
                    "explanation": "border 作动词，主动为 A borders B，被动为 A is bordered by B。",
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "the Democratic People's Republic of Korea",
                    "zh": "朝鲜民主主义人民共和国",
                    "pos": "n.",
                    "meaning": "朝鲜民主主义人民共和国",
                    "explanation": "国名全称译法固定，缩写为 DPRK；日常表述中简称朝鲜（North Korea）。",
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "the Republic of Korea",
                    "zh": "韩国",
                    "pos": "n.",
                    "meaning": "大韩民国（即韩国）",
                    "explanation": (
                        "与朝鲜区分：the Republic of Korea 指韩国，缩写 ROK；"
                        "国名前的定冠词 the 不可省略。"
                    ),
                },
            ],
        },
        {
            "paragraph": 4,
            "zh": (
                "中国大陆的东部和南部濒临渤海，黄海，东海和南海，总共有5400个岛屿散布在海面上，"
                "其中最大的是台湾岛。钓鱼岛和赤尾屿位于台湾岛的东北部，"
                "中国最南端的群岛被称为东沙，西沙，中沙，南沙和曾母暗沙。"
            ),
            "en": (
                "The Chinese mainland is flanked to the east and south by the Bohai Sea, "
                "Yellow Sea, East China Sea and South China Sea. A total of 5,400 islands "
                "scatter across the seas. The largest of these is the Taiwan Island. The Diaoyu "
                "Island and Chiwei Island are located to the northeast of the Taiwan Island. "
                "China's southernmost island groups are called the Dongsha, Xisha, Zhongsha, "
                "Nansha and Zengmu'ansha."
            ),
            "explanation": (
                "「濒临」用 be flanked by（两侧被……环绕），比 faces 更形象，"
                "注意 to the east and south 表示方位。海域名一律加 the 并逐词大写。"
                "「散布」用 scatter across，短句多、节奏快，是地理描述的典型句法。"
            ),
            "annotations": [
                {
                    "type": AnnotationType.PHRASE,
                    "en": "is flanked to the east and south by",
                    "zh": "东部和南部濒临",
                    "pos": "动词短语",
                    "meaning": "东、南两面濒临（flank 意为位于……两侧）",
                    "explanation": (
                        "flank 本义「位于……的侧面」，因此 is flanked by 表示「两侧分别是……」，"
                        "常用于描述地理、军事位置。"
                    ),
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "scatter across",
                    "zh": "散布在",
                    "pos": "v.",
                    "meaning": "散布于，分散在……之上",
                    "explanation": "scatter 强调「零散分布」，比 are distributed 更生动，适合岛屿、村落等。",
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "The Diaoyu Island and Chiwei Island",
                    "zh": "钓鱼岛和赤尾屿",
                    "pos": "n.",
                    "meaning": "钓鱼岛与赤尾屿（中国固有领土，译名固定）",
                    "explanation": "领土名称译法固定，钓鱼岛为 Diaoyu Island，赤尾屿为 Chiwei Island。",
                },
                {
                    "type": AnnotationType.VOCABULARY,
                    "en": "island groups",
                    "zh": "群岛",
                    "pos": "名词短语",
                    "meaning": "群岛",
                    "explanation": "「群岛」用 island groups 或 archipelago，后者更书面、更专指大型群岛。",
                },
            ],
        },
    ],
}


TEXTBOOK_ARTICLES = [
    ARTICLE_NATIONAL_SYMBOLS,
    ARTICLE_CAPITAL_GEOGRAPHY,
    *CHAPTER7_ARTICLES,
    *CH08_ARTICLES,
    *CH08_TEA_ARTICLES,
    *CH08_WINE_ARTICLES,
]
