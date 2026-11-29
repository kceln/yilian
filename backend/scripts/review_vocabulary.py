"""第十二阶段：词汇审核与发布脚本。

一次性执行数据审核：
1. 单词（205）：补充缺失音标、修正词性/释义错误，全部审核通过并发布。
2. 词组（313）：还原屈折词头、修正词组类型标注、修正明显错误；
   长表达/整句/无独立学习价值的条目退回或标记待复核。

所有写操作都通过 `app.services.vocabulary_admin_service` 的审核函数执行，
落 `vocabulary_review_audit_logs` 审计日志，不绕过业务校验。

用法：
    python scripts/review_vocabulary.py --dry-run      # 只打印计划，不落库
    python scripts/review_vocabulary.py                # 实际执行
"""

from __future__ import annotations

import argparse

from app.db.session import SessionLocal
from app.models.vocabulary import PhraseType, VocabularyItem, VocabularyItemType
from app.services import vocabulary_admin_service as service
from sqlalchemy import select

ADMIN = "admin"

# ============================================================
# 1. 单词：缺失音标补充映射（item_id -> 英式音标）
# ============================================================
PHONETIC_BR_MAP: dict[int, str] = {
    29: "/ˌwel ˈraʊndɪd/",       # well-rounded
    34: "/ˌkʌtɪŋ ˈedʒ/",         # cutting-edge
    46: "/ˌwel ˈbiːɪŋ/",         # well-being
    52: "/ˈkæri/",               # carry
    55: "/ˈviːəkl/",             # vehicle
    57: "/feɪd/",                # fade
    58: "/ɪnˈθjuːziæzəm/",       # enthusiasm
    63: "/vaɪˈtæləti/",          # vitality
    70: "/ˈnetwɜːk/",            # network
    76: "/ˈɒfə(r)/",             # offer
    81: "/ˈruːftɒp/",            # rooftop
    86: "/əˈpruːv/",             # approve
    92: "/ˈsɪɡnɪfaɪ/",           # signify
    94: "/səˈraʊnd/",            # surround
    95: "/əˈdɒpt/",              # adopt
    96: "/ˌɪləˈstreɪʃn/",        # illustration
    97: "/ˌprɒmʌlˈɡeɪʃn/",       # promulgation
    98: "/ˈɔːdə(r)/",            # order
    103: "/ˈsɪmbəlaɪz/",         # symbolise
    105: "/ˈlɪrɪk/",             # lyric
    107: "/prəˈvɪʒənl/",         # provisional
    133: "/ˈstɪpjuleɪt/",        # stipulate
    135: "/fəˈrəʊʃəs/",          # ferocious
    136: "/dɪˈvaʊə(r)/",         # devour
    138: "/fliː/",               # flee
    139: "/kəˈlæməti/",          # calamity
    142: "/ˈtwɪŋkl/",            # twinkle
    143: "/strəʊk/",             # stroke
    151: "/ˈhaɪdaʊt/",           # hideout
    152: "/ˌɔːspɪʃəsˈnes/",      # auspiciousness
    161: "/juːˈtensl/",          # utensil
    164: "/ˈhɒmənɪm/",           # homonym
    166: "/ˈsʌmptʃuəs/",         # sumptuous
    174: "/fəˈbɪd/",             # forbid
    177: "/strəʊl/",             # stroll
    178: "/ˈrɪdl/",              # riddle
    180: "/mɔːn/",               # mourn
    194: "/ˈædvəkeɪt/",          # advocate
    196: "/dɪˈpəʊz/",            # depose
    200: "/ˈmʌɡwɜːt/",           # mugwort
    201: "/sæˈʃeɪ/",             # sachet
    202: "/ˌɪndɪˈspensəbl/",     # indispensable
    207: "/ˈæpɪtaɪzɪŋ/",         # appetising
    209: "/ˈtekstʃə(r)/",        # texture
    211: "/ləʊˈkæləti/",         # locality
    213: "/ˈstɜː fraɪɪŋ/",       # stir-frying
    214: "/ˈskɔːldɪŋ/",          # scalding
    216: "/ˈsiːzənɪŋ/",          # seasoning
    229: "/ˈlaɪf ɡɪvɪŋ/",        # life-giving
    230: "/ˈfʌŋɡəs/",            # fungus
    233: "/suːð/",               # soothe
    234: "/ˈkɒndɪmənt/",         # condiment
    235: "/kənˈtend/",           # contend
    240: "/ˈjuːtəlaɪz/",         # utilise
    241: "/vɑːst/",              # vast
    244: "/ˈpəʊltri/",           # poultry
    246: "/ˈprevələnt/",         # prevalent
    247: "/rɪˈspektɪv/",         # respective
    249: "/ˌdezɪɡˈneɪʃn/",       # designation
    252: "/ˈpræktɪs/",           # practise
    255: "/ˈpʌndʒənt/",          # pungent
    257: "/ˌfʊl ˈfleɪvəd/",      # full-flavoured
    261: "/ˈɑːɡjuəbli/",         # arguably
    274: "/ˌpɜːspəˈreɪʃn/",      # perspiration
    279: "/ˈpɒmfrɪt/",           # pomfret
    280: "/əˈkleɪmd/",           # acclaimed
    286: "/kəmˈpraɪz/",          # comprise
    287: "/ˈsʌb kwiˈziːn/",      # sub-cuisine
    295: "/ˈhɒtʃpɒtʃ/",          # hotchpotch
    297: "/ˈtʃɪli rɪtʃ/",        # chili-rich
    298: "/ˈɡriːzinəs/",         # greasiness
    302: "/dɪˈstɪŋktɪv/",        # distinctive
    303: "/səˈfɪstɪkeɪtɪd/",     # sophisticated
    314: "/ˌʌnfəˈmentɪd/",       # unfermented
    315: "/ˈɡriːnɪʃ/",           # greenish
    326: "/ˌsemi fəˈmentɪd/",    # semi-fermented
    334: "/tiːɡwɑːnˈjɪn/",       # tieguanyin
    421: "/təˈbuː/",             # taboo
    429: "/kəmˈbaɪn/",           # combine
    430: "/ˌweərˈæz/",           # whereas
    469: "/ˌɪnəˈveɪʃn drɪvn/",   # innovation-driven
    490: "/ˈdzʊŋdzi/",           # zongzi
    491: "/ˈmuːnkeɪk/",          # mooncake
    503: "/ˌhaɪ ˈtek/",          # high-tech
    508: "/ˌləʊ ˈkɑːbən/",       # low-carbon
}

# ============================================================
# 2. 单词：词性 + 释义修正（item_id -> (new_pos, new_meaning_cn)）
# ============================================================
WORD_SENSE_FIX: dict[int, tuple[str, str]] = {
    174: ("v", "禁止；不准"),        # forbid 原标注「被禁止的」（词性正确但释义是过去分词义）
    180: ("v", "哀悼；悼念"),        # mourn 原误标为名词
    252: ("v", "实践；实行；练习"),   # practise 原释义「被实践」错误
    429: ("v", "结合；联合"),        # combine 原释义误写成搭配说明
}

# ============================================================
# 3. 词组：类型修正映射（item_id -> PhraseType）
# ============================================================
PHRASE_TYPE_FIX: dict[int, PhraseType] = {
    # —— 名词短语（原误标为 verb_phrase）——
    53: PhraseType.NOUN_PHRASE,        # family reunion
    54: PhraseType.NOUN_PHRASE,        # remembrance of ancestors
    60: PhraseType.NOUN_PHRASE,        # digital red envelopes
    62: PhraseType.NOUN_PHRASE,        # connecting tradition with modern life（动名词作名词）
    64: PhraseType.NOUN_PHRASE,        # spiritual essence
    65: PhraseType.NOUN_PHRASE,        # cultural confidence
    68: PhraseType.NOUN_PHRASE,        # an important part of
    73: PhraseType.NOUN_PHRASE,        # long-term investment in research and development
    75: PhraseType.NOUN_PHRASE,        # green travel
    79: PhraseType.NOUN_PHRASE,        # a patch of green space
    80: PhraseType.NOUN_PHRASE,        # how to add greenery on limited land
    82: PhraseType.NOUN_PHRASE,        # the urban heat island effect
    84: PhraseType.NOUN_PHRASE,        # the national day
    85: PhraseType.NOUN_PHRASE,        # plenary session
    87: PhraseType.NOUN_PHRASE,        # the proposal
    88: PhraseType.NOUN_PHRASE,        # the five-starred flag
    91: PhraseType.NOUN_PHRASE,        # the vast red land
    100: PhraseType.NOUN_PHRASE,       # a cogwheel and ears of grain
    102: PhraseType.NOUN_PHRASE,       # the worker-peasant alliance
    104: PhraseType.NOUN_PHRASE,       # march of the volunteers
    109: PhraseType.NOUN_PHRASE,       # the national people's congress (npc)
    111: PhraseType.NOUN_PHRASE,       # capital of the prc
    112: PhraseType.NOUN_PHRASE,       # places of historic interest and scenic beauty
    113: PhraseType.NOUN_PHRASE,       # best-preserved collection of ancient buildings
    115: PhraseType.NOUN_PHRASE,       # the forbidden city
    117: PhraseType.NOUN_PHRASE,       # a land area of about 9.6 million square kilometres
    122: PhraseType.NOUN_PHRASE,       # the southernmost tip
    124: PhraseType.NOUN_PHRASE,       # the democratic people's republic of korea
    125: PhraseType.NOUN_PHRASE,       # the republic of korea
    128: PhraseType.NOUN_PHRASE,       # the diaoyu island and chiwei island
    129: PhraseType.NOUN_PHRASE,       # island groups
    130: PhraseType.NOUN_PHRASE,       # the double seventh festival
    131: PhraseType.NOUN_PHRASE,       # the double ninth festival
    134: PhraseType.NOUN_PHRASE,       # seven days off
    157: PhraseType.NOUN_PHRASE,       # laba porridge
    158: PhraseType.NOUN_PHRASE,       # glutinous rice
    159: PhraseType.NOUN_PHRASE,       # preliminary eve
    160: PhraseType.NOUN_PHRASE,       # the kitchen god
    162: PhraseType.NOUN_PHRASE,       # chinese paper-cuts
    163: PhraseType.NOUN_PHRASE,       # poetic couplets of calligraphy
    168: PhraseType.NOUN_PHRASE,       # gold nuggets
    169: PhraseType.NOUN_PHRASE,       # the spring festival gala
    172: PhraseType.NOUN_PHRASE,       # lucky money for the spring festival
    175: PhraseType.NOUN_PHRASE,       # the lantern festival
    176: PhraseType.NOUN_PHRASE,       # ice lanterns
    179: PhraseType.NOUN_PHRASE,       # glutinous rice flour
    181: PhraseType.NOUN_PHRASE,       # the 24 seasonal division points
    183: PhraseType.NOUN_PHRASE,       # loyal official
    188: PhraseType.NOUN_PHRASE,       # tomb sweeping
    192: PhraseType.NOUN_PHRASE,       # kite flying
    193: PhraseType.NOUN_PHRASE,       # the dragon boat festival
    199: PhraseType.NOUN_PHRASE,       # realgar wine
    204: PhraseType.NOUN_PHRASE,       # colour, aroma, and taste
    217: PhraseType.NOUN_PHRASE,       # monosodium glutamate
    218: PhraseType.NOUN_PHRASE,       # a variety of dishes
    221: PhraseType.NOUN_PHRASE,       # harmonious balance
    225: PhraseType.NOUN_PHRASE,       # a range of nutrients
    227: PhraseType.NOUN_PHRASE,       # medicinal cuisine
    228: PhraseType.NOUN_PHRASE,       # culinary materials
    231: PhraseType.NOUN_PHRASE,       # improper cooking
    232: PhraseType.NOUN_PHRASE,       # nutritional value
    236: PhraseType.NOUN_PHRASE,       # food tonic
    239: PhraseType.NOUN_PHRASE,       # healing properties
    243: PhraseType.NOUN_PHRASE,       # aquatic products
    245: PhraseType.NOUN_PHRASE,       # sweet in the south, salty in the north
    248: PhraseType.NOUN_PHRASE,       # schools of cuisine
    250: PhraseType.NOUN_PHRASE,       # geographical boundaries
    254: PhraseType.NOUN_PHRASE,       # crispness and tenderness
    258: PhraseType.NOUN_PHRASE,       # the yellow river carp
    259: PhraseType.NOUN_PHRASE,       # braised sea slug
    263: PhraseType.NOUN_PHRASE,       # chinese prickly ash
    264: PhraseType.NOUN_PHRASE,       # fermented soybean
    265: PhraseType.NOUN_PHRASE,       # delicacies from land and river
    267: PhraseType.NOUN_PHRASE,       # the widespread use of oxen
    270: PhraseType.NOUN_PHRASE,       # adventurous palate
    275: PhraseType.NOUN_PHRASE,       # double-stewed soup
    276: PhraseType.NOUN_PHRASE,       # roast piglet
    281: PhraseType.NOUN_PHRASE,       # exquisite workmanship
    282: PhraseType.NOUN_PHRASE,       # elegant shapes
    283: PhraseType.NOUN_PHRASE,       # salted dried duck
    285: PhraseType.NOUN_PHRASE,       # freshness, tenderness, softness, and smoothness
    288: PhraseType.VERB_PHRASE,       # specialises in（保留 verb，词头还原见 lemma）
    290: PhraseType.NOUN_PHRASE,       # beggar's chicken
    291: PhraseType.NOUN_PHRASE,       # elaborate selection
    293: PhraseType.NOUN_PHRASE,       # delicacies from the mountain and the sea
    300: PhraseType.NOUN_PHRASE,       # preserved meat
    304: PhraseType.NOUN_PHRASE,       # a common saying
    306: PhraseType.NOUN_PHRASE,       # the first country to grow, produce and drink tea
    310: PhraseType.NOUN_PHRASE,       # processing techniques
    311: PhraseType.NOUN_PHRASE,       # black tea
    312: PhraseType.NOUN_PHRASE,       # compressed tea
    313: PhraseType.NOUN_PHRASE,       # scented tea
    316: PhraseType.NOUN_PHRASE,       # the most medicinal value and the least caffeine content
    317: PhraseType.NOUN_PHRASE,       # inner heat
    318: PhraseType.NOUN_PHRASE,       # production volume
    319: PhraseType.NOUN_PHRASE,       # longjing of west lake
    323: PhraseType.NOUN_PHRASE,       # qihong tea of anhui
    331: PhraseType.NOUN_PHRASE,       # major producers
    337: PhraseType.NOUN_PHRASE,       # aged compressed tea
    341: PhraseType.NOUN_PHRASE,       # baihao yinzhen
    342: PhraseType.NOUN_PHRASE,       # an uncommon class
    344: PhraseType.NOUN_PHRASE,       # a symbol of togetherness
    350: PhraseType.NOUN_PHRASE,       # the spout of the teapot
    351: PhraseType.NOUN_PHRASE,       # the bai ethnic group
    354: PhraseType.NOUN_PHRASE,       # a distinct aftertaste
    358: PhraseType.NOUN_PHRASE,       # such daily necessities as
    361: PhraseType.NOUN_PHRASE,       # sacrificial offerings to heaven, earth or ancestors
    364: PhraseType.NOUN_PHRASE,       # customs concerning wine
    369: PhraseType.NOUN_PHRASE,       # arm-crossed wine
    371: PhraseType.NOUN_PHRASE,       # the one-month-old wine feast and hundredth-day wine feast
    372: PhraseType.NOUN_PHRASE,       # a red packet
    373: PhraseType.NOUN_PHRASE,       # the longevity wine feast
    384: PhraseType.NOUN_PHRASE,       # the drinkers' wager game
    387: PhraseType.NOUN_PHRASE,       # literacy status
    394: PhraseType.NOUN_PHRASE,       # arrow pitching
    400: PhraseType.NOUN_PHRASE,       # a very romantic connection between
    402: PhraseType.NOUN_PHRASE,       # the bonds of friendship
    414: PhraseType.NOUN_PHRASE,       # low alcohol tolerance
    416: PhraseType.NOUN_PHRASE,       # the serving order of courses
    417: PhraseType.NOUN_PHRASE,       # the local staples
    428: PhraseType.NOUN_PHRASE,       # the chinese traditions concerned

    # —— 介词短语（原误标为 verb_phrase）——
    47: PhraseType.PREP_PHRASE,        # with the development of
    59: PhraseType.PREP_PHRASE,        # in new forms
    69: PhraseType.PREP_PHRASE,        # over the past decade and more
    78: PhraseType.PREP_PHRASE,        # in densely built areas
    83: PhraseType.PREP_PHRASE,        # in honour of
    93: PhraseType.PREP_PHRASE,        # under the leadership of
    101: PhraseType.PREP_PHRASE,       # on the basis of
    116: PhraseType.PREP_PHRASE,       # on the western shore of the pacific ocean
    118: PhraseType.PREP_PHRASE,       # next only to
    156: PhraseType.PREP_PHRASE,       # for generations
    182: PhraseType.PREP_PHRASE,       # in memory of
    184: PhraseType.PREP_PHRASE,       # in exile
    212: PhraseType.PREP_PHRASE,       # over the centuries
    215: PhraseType.PREP_PHRASE,       # to some extent
    266: PhraseType.PREP_PHRASE,       # perhaps due to
    343: PhraseType.PREP_PHRASE,       # more than mere politeness
    362: PhraseType.PREP_PHRASE,       # along with the development of distilling and brewing techniques
    378: PhraseType.PREP_PHRASE,       # on different occasions
    386: PhraseType.PREP_PHRASE,       # depending on
    389: PhraseType.PREP_PHRASE,       # to the accompaniment of drumbeats

    # —— 固定表达（原误标为 verb_phrase）——
    71: PhraseType.FIXED_EXPRESSION,   # as a result
    132: PhraseType.FIXED_EXPRESSION,  # falls on the first day of the first lunar month
    305: PhraseType.FIXED_EXPRESSION,  # it can be seen that

    # —— 副词短语（原误标为 verb_phrase）——
    137: PhraseType.ADV_PHRASE,        # all the year round
    153: PhraseType.ADV_PHRASE,        # one after another
    185: PhraseType.ADV_PHRASE,        # in person
    222: PhraseType.ADV_PHRASE,        # physically, emotionally and spiritually
    381: PhraseType.ADV_PHRASE,        # in full bloom
    413: PhraseType.ADV_PHRASE,        # in one swig

    # —— 形容词短语（原误标为 verb_phrase）——
    223: PhraseType.ADJ_PHRASE,        # low in calories
    269: PhraseType.ADJ_PHRASE,        # widely available
    271: PhraseType.ADJ_PHRASE,        # lightly seasoned
    340: PhraseType.ADJ_PHRASE,        # non-roasted and non-rubbed
    427: PhraseType.ADJ_PHRASE,        # tedious and restrictive

    # —— 名词短语补充（原误标为 verb_phrase）——
    121: PhraseType.NOUN_PHRASE,       # the confluence of
    262: PhraseType.NOUN_PHRASE,       # a myriad of
    268: PhraseType.NOUN_PHRASE,       # the majority of
    289: PhraseType.NOUN_PHRASE,       # a pleasure to the eyes
    348: PhraseType.NOUN_PHRASE,       # seven-tenths of its capacity
}

# ============================================================
# 4. 词组：屈折词头还原映射（item_id -> 还原后的原形 text）
# ============================================================
PHRASE_LEMMA_FIX: dict[int, str] = {
    42: "be home to",
    56: "be passed down from generation to generation",
    123: "be bordered by",
    126: "be flanked to the east and south by",
    141: "take flight",
    154: "set off firecrackers",
    155: "stay up late into the night",
    167: "be reminiscent of",
    171: "dress up",
    195: "be opposed by",
    99: "be composed of",
    108: "be officially adopted",
    119: "stretch from",
    120: "extend from its westernmost point",
    127: "scatter across",
    226: "attach great importance to",
    288: "specialise in",
    251: "be representative of",
    253: "be characterised by",
    260: "separate from the bone",
    277: "be noted for",
    284: "win a reputation for",
    292: "be skilled at",
    296: "be akin to",
    324: "sit halfway between",
    328: "range from ... to ...",
    330: "be also favoured for",
    355: "be symbolic of",
    357: "play an important part in",
    359: "be comparable with",
    367: "be synonymous with",
    391: "be popular with",
    392: "equip sb with",
    397: "have a greater impact on",
    401: "play an integral role in",
    405: "be well known for",
    407: "be observed",
    408: "be allocated",
}

# ============================================================
# 5. 退回 / 待复核清单（长表达、整句、无独立学习价值）
# ============================================================
# 整句 / 残缺片段 / 超长列举 / 纯指令——不是可背诵的词汇单位。
PHRASE_REJECT_IDS: set[int] = {
    # —— 残缺片段 / 从句 ——
    72,    # while living in smaller ones
    80,    # how to add greenery on limited land
    205,   # refers not only to（缺主语，指向不明）
    206,   # aroma refers to（缺宾语，指向不明）
    208,   # is not only associated with（缺主语）
    219,   # either positive or negative（形容词表语，非独立搭配）
    256,   # soups are given much emphasis（整句）
    272,   # are most commonly used to preserve（缺主语）
    301,   # not enough to cover（残缺）
    320,   # the most famous among various types of green tea are（残缺整句）
    321,   # when being processed（残缺从句）
    327,   # as a result of being softened（残缺）
    329,   # beginners of oolong tea should take care（整句）
    332,   # based on its light, medium or heavy fermentation（残缺）
    333,   # making a golden-coloured drink（动名词片段）
    335,   # orange-coloured with the sweetness and fragrance of ripe fruits（长形容词片段）
    352,   # can reflect chinese tea culture to some extent（整句）
    356,   # going through all kinds of hardships（动名词片段）
    362,   # along with the development of distilling and brewing techniques（超长）
    363,   # has been constantly enriched and developed（被动整句）
    365,   # almost at the same time when（残缺）
    370,   # bless them with a hundred years of happy marriage（整句）
    374,   # are entitled to great celebration（被动整句）
    376,   # are unavoidable（形容词表语残缺）
    377,   # there are varieties of reasons（整句）
    379,   # wishing good health and closeness in the family（动名词整句）
    385,   # is used as a penalty（被动整句）
    388,   # passing down a flower to the beats of a drum（整句）
    390,   # pay a forfeit by drinking a cup of wine（整句）
    396,   # shout out the sum of the two numbers（整句）
    406,   # as many special dishes as they can（残缺）
    409,   # directly face the entrance to the room（整句）
    422,   # stick your chopsticks upright in the rice bowl（整句指令）
    423,   # beggars tap on their bowls（整句）
    425,   # stand properly, sit properly and eat properly（并列整句）

    # —— 超长列举 / 专有表述 ——
    117,   # a land area of about 9.6 million square kilometres
    187,   # issued an order that every family put out their kitchen fire（整句）
    285,   # freshness, tenderness, softness, and smoothness with mellow fragrance
    306,   # the first country to grow, produce and drink tea（长从句）
    346,   # full cup for wine and half cup for tea（俗语整句）
    371,   # the one-month-old wine feast and hundredth-day wine feast

    # —— 含具体宾语 / 叙事片段，非通用搭配 ——
    89,    # symbolises revolution（含具体宾语）
    90,    # radiating from（不完整）
    106,   # went to the front to fight the japanese invaders（整句）
    110,   # renamed beijing（含具体宾语）
    132,   # falls on the first day of the first lunar month（超长专有）
    140,   # bringing along the old and the young（动名词片段）
    146,   # was about to make a pounce（叙事片段）
    147,   # trembling all over（分词片段）
    175,   # the lantern festival, celebrated on the 15th day（超长）
    181,   # the 24 seasonal division points（专有名词可保留，见类型修正）
    267,   # the widespread use of oxen（含具体宾语）
    316,   # the most medicinal value and the least caffeine content（超长）
    360,   # was regarded as a kind of sacred liquid（被动整句）
    361,   # sacrificial offerings to heaven, earth or ancestors（超长）
    366,   # have survived till today（含时态，非原形搭配）
    375,   # setting a roof beam in place（动名词片段）
    411,   # once the guests are seated（残缺从句）
    420,   # the ends are even（整句）
    426,   # being courteous to the elderly（动名词片段）
}

# 待复核：词头还原存疑 / 释义存疑 / 需人工确认的条目
PHRASE_REVIEW_IDS: set[int] = {
    148,   # it turned out that（固定句型，词头形态需确认）
    224,   # it's said that（固定句型）
    307,   # after evolving through different dynasties（动名词片段）
    309,   # classified into five basic categories（被动分词）
    347,   # custom dictates that（含 that 从句）
    410,   # honoured south, humble north（对仗俗语，词头形态特殊）
    428,   # the chinese traditions concerned（后置定语）
}

# 清理：避免同一 id 同时出现在多个分类
PHRASE_REVIEW_IDS = {i for i in PHRASE_REVIEW_IDS if i not in PHRASE_REJECT_IDS}
PHRASE_LEMMA_FIX = {k: v for k, v in PHRASE_LEMMA_FIX.items() if k not in PHRASE_REJECT_IDS}


# ============================================================
# 执行逻辑
# ============================================================

def run(dry_run: bool = True) -> None:
    with SessionLocal() as db:
        words = list(
            db.scalars(
                select(VocabularyItem)
                .where(VocabularyItem.item_type == VocabularyItemType.WORD)
                .order_by(VocabularyItem.id)
            ).all()
        )
        phrases = list(
            db.scalars(
                select(VocabularyItem)
                .where(VocabularyItem.item_type == VocabularyItemType.PHRASE)
                .order_by(VocabularyItem.id)
            ).all()
        )

        publish_word_ids: list[int] = []
        publish_phrase_ids: list[int] = []
        reject_ids: list[int] = []
        review_ids: list[int] = []

        # —— 单词：补音标 + 修词性 + 发布 ——
        for item in words:
            if item.id in PHONETIC_BR_MAP:
                service.edit_item(
                    db,
                    item=item,
                    admin_username=ADMIN,
                    phonetic_br=PHONETIC_BR_MAP[item.id],
                    note="补充英式音标",
                )
            if item.id in WORD_SENSE_FIX:
                new_pos, new_meaning = WORD_SENSE_FIX[item.id]
                service.edit_item(
                    db,
                    item=item,
                    admin_username=ADMIN,
                    senses=[{"part_of_speech": new_pos, "meaning_cn": new_meaning}],
                    note="修正词性与释义",
                )
            service.publish_item(db, item=item, admin_username=ADMIN, note="第十二阶段审核通过")
            publish_word_ids.append(item.id)

        # —— 词组：还原 + 修类型 + 发布 / 退回 / 待复核 ——
        for item in phrases:
            if item.id in PHRASE_REJECT_IDS:
                service.reject_item(
                    db,
                    item=item,
                    admin_username=ADMIN,
                    note="长表达/整句，非可背诵词汇单位，退回",
                )
                reject_ids.append(item.id)
                continue
            if item.id in PHRASE_REVIEW_IDS:
                service.mark_review_item(
                    db,
                    item=item,
                    admin_username=ADMIN,
                    note="词头还原存疑或释义不准确，待复核",
                )
                review_ids.append(item.id)
                continue

            # 还原屈折词头
            if item.id in PHRASE_LEMMA_FIX:
                service.edit_item(
                    db,
                    item=item,
                    admin_username=ADMIN,
                    headword=PHRASE_LEMMA_FIX[item.id],
                    note="词头还原为原形",
                )
            # 修正词组类型
            if item.id in PHRASE_TYPE_FIX:
                service.edit_item(
                    db,
                    item=item,
                    admin_username=ADMIN,
                    phrase_type=PHRASE_TYPE_FIX[item.id],
                    note="修正词组类型标注",
                )

            service.publish_item(db, item=item, admin_username=ADMIN, note="第十二阶段审核通过")
            publish_phrase_ids.append(item.id)

        if dry_run:
            db.rollback()
            print("=== DRY RUN（未落库）===")
        else:
            db.commit()
            print("=== 已执行并提交 ===")

        print(f"单词发布：{len(publish_word_ids)}")
        print(f"词组发布：{len(publish_phrase_ids)}")
        print(f"词组退回：{len(reject_ids)}")
        print(f"词组待复核：{len(review_ids)}")
        print(f"发布合计：{len(publish_word_ids) + len(publish_phrase_ids)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true", help="只打印计划，不落库")
    args = parser.parse_args()
    run(dry_run=args.dry_run)
