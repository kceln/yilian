"""首批 50 个原创教学词汇数据（阶段八）。

来源统一为「译练 CET 原创教学词汇」（original / verified / authorized），
`created_via = manual`。所有条目导入后 `review_status = draft`、`is_published = false`，
等用户逐词审核通过后再上架。

真实性约束（严格遵守）：
- 绝不标「历年真题高频」，绝不虚构出现次数；真题次数恒为 0。
- 音标没有可靠来源的一律留空（phonetic_br / phonetic_us 为 None），页面显示「暂无」。
- 释义、词性、例句均由人工编写，面向四六级汉译英场景（中文概念 → 英文表达）。

类型说明：模型里 `VocabularyItemType` 只有 word / phrase 两值；
「固定搭配 collocation」用 item_type=phrase + phrase_type=fixed_expression 表达，
审核清单中以「固定搭配」展示。
"""

from __future__ import annotations

# 每条词汇的结构：
# {
#   "type": "word" | "phrase" | "collocation",
#   "headword": "英文展示形式",
#   "phonetic_br": "英式音标或 None",
#   "phonetic_us": "美式音标或 None",
#   "senses": [{"pos": "n|v|adj|adv|prep|...", "meaning": "中文释义", "usage": "可选用法说明"}],
#   "phrase_type": "仅 phrase/collocation：verb_phrase|noun_phrase|prep_phrase|adj_phrase|adv_phrase|fixed_expression",
#   "examples": [{"en": "...", "zh": "..."}],
#   "collocations": ["常见搭配英文", ...],  # 仅作审核参考，是否建词组条目另行决定
#   "topics": ["traditional_culture", ...],
#   "exam_types": ["cet4"] 或 ["cet4", "cet6"],
#   "difficulty": "basic|intermediate|advanced",
# }

VOCABULARY_ITEMS: list[dict] = [
    # ============ 传统文化 ============
    {
        "type": "word",
        "headword": "heritage",
        "phonetic_br": "/ˈherɪtɪdʒ/",
        "phonetic_us": "/ˈherɪtɪdʒ/",
        "senses": [{"pos": "n", "meaning": "遗产；传统"}],
        "examples": [
            {"en": "Cultural heritage should be protected and passed on to future generations.", "zh": "文化遗产应当受到保护并传承给后代。"}
        ],
        "collocations": ["cultural heritage", "world heritage"],
        "topics": ["traditional_culture", "history"],
        "exam_types": ["cet4", "cet6"],
        "difficulty": "basic",
    },
    {
        "type": "word",
        "headword": "inherit",
        "phonetic_br": "/ɪnˈherɪt/",
        "phonetic_us": "/ɪnˈherɪt/",
        "senses": [{"pos": "v", "meaning": "继承；传承"}],
        "examples": [
            {"en": "The younger generation should inherit and carry forward traditional culture.", "zh": "年轻一代应当继承和发扬传统文化。"}
        ],
        "collocations": ["inherit a tradition"],
        "topics": ["traditional_culture"],
        "exam_types": ["cet4", "cet6"],
        "difficulty": "intermediate",
    },
    {
        "type": "word",
        "headword": "intangible",
        "phonetic_br": "/ɪnˈtændʒəbl/",
        "phonetic_us": "/ɪnˈtændʒəbl/",
        "senses": [{"pos": "adj", "meaning": "无形的；非物质的"}],
        "examples": [
            {"en": "Intangible cultural heritage includes folk arts and traditional crafts.", "zh": "非物质文化遗产包括民间艺术和传统工艺。"}
        ],
        "collocations": ["intangible cultural heritage"],
        "topics": ["traditional_culture"],
        "exam_types": ["cet6"],
        "difficulty": "advanced",
    },
    {
        "type": "phrase",
        "headword": "carry forward",
        "phonetic_br": None,
        "phonetic_us": None,
        "senses": [{"pos": None, "meaning": "发扬；弘扬"}],
        "phrase_type": "verb_phrase",
        "examples": [
            {"en": "We should carry forward the fine traditions of the Chinese nation.", "zh": "我们应当弘扬中华民族的优良传统。"}
        ],
        "collocations": ["carry forward the tradition"],
        "topics": ["traditional_culture"],
        "exam_types": ["cet4", "cet6"],
        "difficulty": "intermediate",
    },
    {
        "type": "word",
        "headword": "craftsmanship",
        "phonetic_br": "/ˈkrɑːftsmənʃɪp/",
        "phonetic_us": "/ˈkræftsmənʃɪp/",
        "senses": [{"pos": "n", "meaning": "工艺；技艺"}],
        "examples": [
            {"en": "The craftsmanship of traditional porcelain is highly admired.", "zh": "传统瓷器的工艺备受推崇。"}
        ],
        "collocations": ["exquisite craftsmanship"],
        "topics": ["traditional_culture"],
        "exam_types": ["cet6"],
        "difficulty": "advanced",
    },

    # ============ 节日 ============
    {
        "type": "word",
        "headword": "lunar",
        "phonetic_br": "/ˈluːnə(r)/",
        "phonetic_us": "/ˈluːnər/",
        "senses": [{"pos": "adj", "meaning": "农历的；月亮的"}],
        "examples": [
            {"en": "The Spring Festival falls on the first day of the lunar calendar.", "zh": "春节落在农历正月初一。"}
        ],
        "collocations": ["lunar calendar", "lunar new year"],
        "topics": ["traditional_festivals"],
        "exam_types": ["cet4", "cet6"],
        "difficulty": "basic",
    },
    {
        "type": "word",
        "headword": "reunion",
        "phonetic_br": "/ˌriːˈjuːniən/",
        "phonetic_us": "/ˌriːˈjuːniən/",
        "senses": [{"pos": "n", "meaning": "团聚；重聚"}],
        "examples": [
            {"en": "The Mid-Autumn Festival is a time for family reunion.", "zh": "中秋节是家人团聚的时节。"}
        ],
        "collocations": ["family reunion"],
        "topics": ["traditional_festivals"],
        "exam_types": ["cet4", "cet6"],
        "difficulty": "intermediate",
    },
    {
        "type": "word",
        "headword": "festive",
        "phonetic_br": "/ˈfestɪv/",
        "phonetic_us": "/ˈfestɪv/",
        "senses": [{"pos": "adj", "meaning": "节日的；喜庆的"}],
        "examples": [
            {"en": "The whole city is decorated in a festive atmosphere during the Spring Festival.", "zh": "春节期间全城都装点出喜庆的气氛。"}
        ],
        "collocations": ["festive atmosphere"],
        "topics": ["traditional_festivals"],
        "exam_types": ["cet4", "cet6"],
        "difficulty": "intermediate",
    },
    {
        "type": "phrase",
        "headword": "set off",
        "phonetic_br": None,
        "phonetic_us": None,
        "senses": [{"pos": None, "meaning": "燃放（鞭炮、烟花）"}],
        "phrase_type": "verb_phrase",
        "examples": [
            {"en": "People set off firecrackers to celebrate the arrival of the new year.", "zh": "人们燃放鞭炮庆祝新年的到来。"}
        ],
        "collocations": ["set off fireworks", "set off firecrackers"],
        "topics": ["traditional_festivals"],
        "exam_types": ["cet4", "cet6"],
        "difficulty": "intermediate",
    },
    {
        "type": "word",
        "headword": "custom",
        "phonetic_br": "/ˈkʌstəm/",
        "phonetic_us": "/ˈkʌstəm/",
        "senses": [{"pos": "n", "meaning": "风俗；习俗"}],
        "examples": [
            {"en": "Eating dumplings is a custom in northern China during the Spring Festival.", "zh": "春节吃饺子是中国北方的一种习俗。"}
        ],
        "collocations": ["local custom", "traditional custom"],
        "topics": ["traditional_festivals", "traditional_culture"],
        "exam_types": ["cet4"],
        "difficulty": "basic",
    },

    # ============ 饮食 ============
    {
        "type": "word",
        "headword": "cuisine",
        "phonetic_br": "/kwɪˈziːn/",
        "phonetic_us": "/kwɪˈziːn/",
        "senses": [{"pos": "n", "meaning": "菜肴；菜系"}],
        "examples": [
            {"en": "Sichuan cuisine is famous for its spicy flavor.", "zh": "川菜以麻辣风味闻名。"}
        ],
        "collocations": ["local cuisine", "Chinese cuisine"],
        "topics": ["food_culture"],
        "exam_types": ["cet4", "cet6"],
        "difficulty": "intermediate",
    },
    {
        "type": "word",
        "headword": "ingredient",
        "phonetic_br": "/ɪnˈɡriːdiənt/",
        "phonetic_us": "/ɪnˈɡriːdiənt/",
        "senses": [{"pos": "n", "meaning": "原料；配料"}],
        "examples": [
            {"en": "Rice, vinegar and pork are the main ingredients of this dish.", "zh": "米饭、醋和猪肉是这道菜的主要原料。"}
        ],
        "collocations": ["fresh ingredients", "main ingredient"],
        "topics": ["food_culture"],
        "exam_types": ["cet4", "cet6"],
        "difficulty": "basic",
    },
    {
        "type": "word",
        "headword": "flavor",
        "phonetic_br": "/ˈfleɪvə(r)/",
        "phonetic_us": "/ˈfleɪvər/",
        "senses": [{"pos": "n", "meaning": "风味；味道"}],
        "examples": [
            {"en": "Each region of China has its own distinctive flavors.", "zh": "中国每个地区都有自己独特的风味。"}
        ],
        "collocations": ["local flavor", "distinctive flavor"],
        "topics": ["food_culture"],
        "exam_types": ["cet4"],
        "difficulty": "basic",
    },
    {
        "type": "phrase",
        "headword": "be rich in",
        "phonetic_br": None,
        "phonetic_us": None,
        "senses": [{"pos": None, "meaning": "富含；盛产"}],
        "phrase_type": "adj_phrase",
        "examples": [
            {"en": "The southern regions are rich in rice and tea.", "zh": "南方地区盛产大米和茶叶。", "target": "rich in"}
        ],
        "collocations": ["be rich in resources"],
        "topics": ["food_culture", "economy"],
        "exam_types": ["cet4", "cet6"],
        "difficulty": "intermediate",
    },
    {
        "type": "word",
        "headword": "nutritious",
        "phonetic_br": "/njuˈtrɪʃəs/",
        "phonetic_us": "/nuˈtrɪʃəs/",
        "senses": [{"pos": "adj", "meaning": "有营养的"}],
        "examples": [
            {"en": "Chinese people believe that a bowl of porridge is a nutritious breakfast.", "zh": "中国人认为一碗粥是有营养的早餐。"}
        ],
        "collocations": ["nutritious food"],
        "topics": ["food_culture"],
        "exam_types": ["cet4", "cet6"],
        "difficulty": "intermediate",
    },

    # ============ 建筑 ============
    {
        "type": "word",
        "headword": "architecture",
        "phonetic_br": "/ˈɑːkɪtektʃə(r)/",
        "phonetic_us": "/ˈɑːrkɪtektʃər/",
        "senses": [{"pos": "n", "meaning": "建筑；建筑学"}],
        "examples": [
            {"en": "Ancient Chinese architecture is famous for its wooden structures.", "zh": "中国古代建筑以木结构闻名。"}
        ],
        "collocations": ["ancient architecture", "traditional architecture"],
        "topics": ["architecture"],
        "exam_types": ["cet4", "cet6"],
        "difficulty": "basic",
    },
    {
        "type": "word",
        "headword": "symmetrical",
        "phonetic_br": "/sɪˈmetrɪkl/",
        "phonetic_us": "/sɪˈmetrɪkl/",
        "senses": [{"pos": "adj", "meaning": "对称的"}],
        "examples": [
            {"en": "Many traditional Chinese buildings have a symmetrical layout.", "zh": "许多中国传统建筑采用对称的布局。"}
        ],
        "collocations": ["symmetrical layout"],
        "topics": ["architecture"],
        "exam_types": ["cet6"],
        "difficulty": "advanced",
    },
    {
        "type": "collocation",
        "headword": "date back to",
        "phonetic_br": None,
        "phonetic_us": None,
        "senses": [{"pos": None, "meaning": "追溯到；始建于"}],
        "phrase_type": "fixed_expression",
        "examples": [
            {"en": "The Great Wall dates back to more than two thousand years ago.", "zh": "长城的历史可以追溯到两千多年前。", "target": "dates back to"}
        ],
        "collocations": ["date back to the Tang Dynasty"],
        "topics": ["architecture", "history"],
        "exam_types": ["cet4", "cet6"],
        "difficulty": "intermediate",
    },
    {
        "type": "word",
        "headword": "landmark",
        "phonetic_br": "/ˈlændmɑːk/",
        "phonetic_us": "/ˈlændmɑːrk/",
        "senses": [{"pos": "n", "meaning": "地标；标志性建筑"}],
        "examples": [
            {"en": "The Forbidden City is a famous landmark of Beijing.", "zh": "故宫是北京的著名地标。"}
        ],
        "collocations": ["a famous landmark"],
        "topics": ["architecture", "history"],
        "exam_types": ["cet4", "cet6"],
        "difficulty": "intermediate",
    },
    {
        "type": "word",
        "headword": "preserve",
        "phonetic_br": "/prɪˈzɜːv/",
        "phonetic_us": "/prɪˈzɜːrv/",
        "senses": [{"pos": "v", "meaning": "保护；保存"}],
        "examples": [
            {"en": "Measures have been taken to preserve the ancient city walls.", "zh": "已经采取措施保护古城墙。"}
        ],
        "collocations": ["preserve cultural relics"],
        "topics": ["architecture", "traditional_culture"],
        "exam_types": ["cet4", "cet6"],
        "difficulty": "basic",
    },

    # ============ 历史 ============
    {
        "type": "word",
        "headword": "dynasty",
        "phonetic_br": "/ˈdɪnəsti/",
        "phonetic_us": "/ˈdaɪnəsti/",
        "senses": [{"pos": "n", "meaning": "朝代；王朝"}],
        "examples": [
            {"en": "The Tang Dynasty is regarded as a golden age of Chinese poetry.", "zh": "唐朝被视为中国诗歌的黄金时代。"}
        ],
        "collocations": ["the Tang Dynasty"],
        "topics": ["history"],
        "exam_types": ["cet4", "cet6"],
        "difficulty": "basic",
    },
    {
        "type": "word",
        "headword": "civilization",
        "phonetic_br": "/ˌsɪvəlaɪˈzeɪʃn/",
        "phonetic_us": "/ˌsɪvələˈzeɪʃn/",
        "senses": [{"pos": "n", "meaning": "文明"}],
        "examples": [
            {"en": "China has a civilization of more than five thousand years.", "zh": "中国拥有五千多年的文明。"}
        ],
        "collocations": ["ancient civilization", "five thousand years of civilization"],
        "topics": ["history"],
        "exam_types": ["cet4", "cet6"],
        "difficulty": "intermediate",
    },
    {
        "type": "phrase",
        "headword": "have a history of",
        "phonetic_br": None,
        "phonetic_us": None,
        "senses": [{"pos": None, "meaning": "有……的历史"}],
        "phrase_type": "verb_phrase",
        "examples": [
            {"en": "The city has a history of over two thousand years.", "zh": "这座城市有两千多年的历史。", "target": "has a history of"}
        ],
        "collocations": ["have a long history of"],
        "topics": ["history"],
        "exam_types": ["cet4", "cet6"],
        "difficulty": "basic",
    },
    {
        "type": "word",
        "headword": "ancient",
        "phonetic_br": "/ˈeɪnʃənt/",
        "phonetic_us": "/ˈeɪnʃənt/",
        "senses": [{"pos": "adj", "meaning": "古代的；古老的"}],
        "examples": [
            {"en": "The Silk Road was an ancient trade route connecting China and the West.", "zh": "丝绸之路是连接中国与西方的古代贸易通道。"}
        ],
        "collocations": ["ancient times", "ancient China"],
        "topics": ["history"],
        "exam_types": ["cet4"],
        "difficulty": "basic",
    },
    {
        "type": "word",
        "headword": "relic",
        "phonetic_br": "/ˈrelɪk/",
        "phonetic_us": "/ˈrelɪk/",
        "senses": [{"pos": "n", "meaning": "遗迹；文物"}],
        "examples": [
            {"en": "Many historical relics have been unearthed in this region.", "zh": "这一地区出土了许多历史文物。"}
        ],
        "collocations": ["historical relic", "cultural relic"],
        "topics": ["history"],
        "exam_types": ["cet6"],
        "difficulty": "advanced",
    },

    # ============ 教育 ============
    {
        "type": "word",
        "headword": "cultivate",
        "phonetic_br": "/ˈkʌltɪveɪt/",
        "phonetic_us": "/ˈkʌltɪveɪt/",
        "senses": [{"pos": "v", "meaning": "培养；陶冶"}],
        "examples": [
            {"en": "Education aims to cultivate students' independent thinking.", "zh": "教育旨在培养学生的独立思考能力。"}
        ],
        "collocations": ["cultivate the ability"],
        "topics": ["education"],
        "exam_types": ["cet4", "cet6"],
        "difficulty": "intermediate",
    },
    {
        "type": "word",
        "headword": "comprehensive",
        "phonetic_br": "/ˌkɒmprɪˈhensɪv/",
        "phonetic_us": "/ˌkɑːmprɪˈhensɪv/",
        "senses": [{"pos": "adj", "meaning": "全面的；综合的"}],
        "examples": [
            {"en": "The country has promoted quality-oriented education for comprehensive development.", "zh": "国家推行素质教育以促进全面发展。"}
        ],
        "collocations": ["comprehensive development", "comprehensive quality"],
        "topics": ["education"],
        "exam_types": ["cet4", "cet6"],
        "difficulty": "intermediate",
    },
    {
        "type": "collocation",
        "headword": "lay a solid foundation",
        "phonetic_br": None,
        "phonetic_us": None,
        "senses": [{"pos": None, "meaning": "打下坚实的基础"}],
        "phrase_type": "fixed_expression",
        "examples": [
            {"en": "Basic education lays a solid foundation for lifelong learning.", "zh": "基础教育为终身学习打下坚实的基础。", "target": "lays a solid foundation"}
        ],
        "collocations": ["lay a solid foundation for"],
        "topics": ["education"],
        "exam_types": ["cet4", "cet6"],
        "difficulty": "intermediate",
    },
    {
        "type": "word",
        "headword": "well-rounded",
        "phonetic_br": None,
        "phonetic_us": None,
        "senses": [{"pos": "adj", "meaning": "全面发展的；多才多艺的"}],
        "examples": [
            {"en": "Extracurricular activities help students become well-rounded individuals.", "zh": "课外活动帮助学生成为全面发展的人。"}
        ],
        "collocations": ["well-rounded education"],
        "topics": ["education"],
        "exam_types": ["cet6"],
        "difficulty": "advanced",
    },
    {
        "type": "word",
        "headword": "enroll",
        "phonetic_br": "/ɪnˈrəʊl/",
        "phonetic_us": "/ɪnˈroʊl/",
        "senses": [{"pos": "v", "meaning": "招收；注册入学"}],
        "examples": [
            {"en": "More and more students enroll in vocational schools each year.", "zh": "每年有越来越多的学生进入职业学校学习。"}
        ],
        "collocations": ["enroll in a school"],
        "topics": ["education"],
        "exam_types": ["cet4", "cet6"],
        "difficulty": "intermediate",
    },

    # ============ 科技 ============
    {
        "type": "word",
        "headword": "innovation",
        "phonetic_br": "/ˌɪnəˈveɪʃn/",
        "phonetic_us": "/ˌɪnəˈveɪʃn/",
        "senses": [{"pos": "n", "meaning": "创新；革新"}],
        "examples": [
            {"en": "Technological innovation has driven rapid economic growth.", "zh": "技术创新推动了经济的快速增长。"}
        ],
        "collocations": ["technological innovation", "innovation-driven"],
        "topics": ["science_technology", "economy"],
        "exam_types": ["cet4", "cet6"],
        "difficulty": "basic",
    },
    {
        "type": "word",
        "headword": "breakthrough",
        "phonetic_br": "/ˈbreɪkθruː/",
        "phonetic_us": "/ˈbreɪkθruː/",
        "senses": [{"pos": "n", "meaning": "突破；重大进展"}],
        "examples": [
            {"en": "China has made major breakthroughs in space exploration.", "zh": "中国在太空探索方面取得了重大突破。"}
        ],
        "collocations": ["make a breakthrough"],
        "topics": ["science_technology"],
        "exam_types": ["cet4", "cet6"],
        "difficulty": "intermediate",
    },
    {
        "type": "collocation",
        "headword": "play a key role in",
        "phonetic_br": None,
        "phonetic_us": None,
        "senses": [{"pos": None, "meaning": "在……中起关键作用"}],
        "phrase_type": "fixed_expression",
        "examples": [
            {"en": "Artificial intelligence plays a key role in modern industry.", "zh": "人工智能在现代工业中起着关键作用。", "target": "plays a key role in"}
        ],
        "collocations": ["play a key role in development"],
        "topics": ["science_technology", "economy"],
        "exam_types": ["cet4", "cet6"],
        "difficulty": "basic",
    },
    {
        "type": "word",
        "headword": "cutting-edge",
        "phonetic_br": None,
        "phonetic_us": None,
        "senses": [{"pos": "adj", "meaning": "前沿的；尖端的"}],
        "examples": [
            {"en": "The country is investing heavily in cutting-edge technologies.", "zh": "该国正在大力投资尖端技术。"}
        ],
        "collocations": ["cutting-edge technology"],
        "topics": ["science_technology"],
        "exam_types": ["cet6"],
        "difficulty": "advanced",
    },
    {
        "type": "word",
        "headword": "digital",
        "phonetic_br": "/ˈdɪdʒɪtl/",
        "phonetic_us": "/ˈdɪdʒɪtl/",
        "senses": [{"pos": "adj", "meaning": "数字的；数码的"}],
        "examples": [
            {"en": "Digital technology is changing the way people live and work.", "zh": "数字技术正在改变人们的生活和工作方式。"}
        ],
        "collocations": ["digital economy", "digital technology"],
        "topics": ["science_technology", "economy"],
        "exam_types": ["cet4", "cet6"],
        "difficulty": "basic",
    },

    # ============ 经济 ============
    {
        "type": "word",
        "headword": "prosperity",
        "phonetic_br": "/prɒˈsperəti/",
        "phonetic_us": "/prɑːˈsperəti/",
        "senses": [{"pos": "n", "meaning": "繁荣；兴旺"}],
        "examples": [
            {"en": "Reform and opening-up have brought prosperity to the country.", "zh": "改革开放给国家带来了繁荣。"}
        ],
        "collocations": ["economic prosperity", "common prosperity"],
        "topics": ["economy"],
        "exam_types": ["cet4", "cet6"],
        "difficulty": "intermediate",
    },
    {
        "type": "word",
        "headword": "thrive",
        "phonetic_br": "/θraɪv/",
        "phonetic_us": "/θraɪv/",
        "senses": [{"pos": "v", "meaning": "兴旺；繁荣发展"}],
        "examples": [
            {"en": "Small businesses thrive in a favorable business environment.", "zh": "在良好的营商环境下，小企业蓬勃发展。"}
        ],
        "collocations": ["thrive in", "thrive and develop"],
        "topics": ["economy"],
        "exam_types": ["cet4", "cet6"],
        "difficulty": "intermediate",
    },
    {
        "type": "phrase",
        "headword": "contribute to",
        "phonetic_br": None,
        "phonetic_us": None,
        "senses": [{"pos": None, "meaning": "有助于；为……作贡献"}],
        "phrase_type": "verb_phrase",
        "examples": [
            {"en": "Tourism contributes greatly to the local economy.", "zh": "旅游业极大地促进了当地经济。", "target": "contributes"}
        ],
        "collocations": ["contribute to growth"],
        "topics": ["economy"],
        "exam_types": ["cet4", "cet6"],
        "difficulty": "basic",
    },
    {
        "type": "word",
        "headword": "livelihood",
        "phonetic_br": "/ˈlaɪvlihʊd/",
        "phonetic_us": "/ˈlaɪvlihʊd/",
        "senses": [{"pos": "n", "meaning": "生计；民生"}],
        "examples": [
            {"en": "Improving people's livelihood is a major goal of development.", "zh": "改善民生是发展的重大目标。"}
        ],
        "collocations": ["people's livelihood"],
        "topics": ["social_life"],
        "exam_types": ["cet6"],
        "difficulty": "advanced",
    },
    {
        "type": "word",
        "headword": "flourish",
        "phonetic_br": "/ˈflʌrɪʃ/",
        "phonetic_us": "/ˈflɜːrɪʃ/",
        "senses": [{"pos": "v", "meaning": "繁荣；兴盛"}],
        "examples": [
            {"en": "Traditional culture flourishes again with growing national confidence.", "zh": "随着民族自信心的增强，传统文化再次兴盛。"}
        ],
        "collocations": ["flourish again"],
        "topics": ["economy", "traditional_culture"],
        "exam_types": ["cet6"],
        "difficulty": "advanced",
    },

    # ============ 生态 ============
    {
        "type": "word",
        "headword": "sustainable",
        "phonetic_br": "/səˈsteɪnəbl/",
        "phonetic_us": "/səˈsteɪnəbl/",
        "senses": [{"pos": "adj", "meaning": "可持续的"}],
        "examples": [
            {"en": "Sustainable development balances economic growth and environmental protection.", "zh": "可持续发展平衡了经济增长与环境保护。"}
        ],
        "collocations": ["sustainable development"],
        "topics": ["ecology_environment"],
        "exam_types": ["cet4", "cet6"],
        "difficulty": "basic",
    },
    {
        "type": "word",
        "headword": "ecology",
        "phonetic_br": "/iˈkɒlədʒi/",
        "phonetic_us": "/iˈkɑːlədʒi/",
        "senses": [{"pos": "n", "meaning": "生态；生态学"}],
        "examples": [
            {"en": "Protecting the ecology is essential for future generations.", "zh": "保护生态对子孙后代至关重要。"}
        ],
        "collocations": ["ecological environment", "ecological balance"],
        "topics": ["ecology_environment"],
        "exam_types": ["cet4", "cet6"],
        "difficulty": "basic",
    },
    {
        "type": "collocation",
        "headword": "be home to",
        "phonetic_br": None,
        "phonetic_us": None,
        "senses": [{"pos": None, "meaning": "是……的栖息地；拥有"}],
        "phrase_type": "fixed_expression",
        "examples": [
            {"en": "The region is home to a wide variety of rare animals.", "zh": "该地区是多种珍稀动物的栖息地。", "target": "is home to"}
        ],
        "collocations": ["be home to many species"],
        "topics": ["ecology_environment"],
        "exam_types": ["cet4", "cet6"],
        "difficulty": "intermediate",
    },
    {
        "type": "word",
        "headword": "renewable",
        "phonetic_br": "/rɪˈnjuːəbl/",
        "phonetic_us": "/rɪˈnuːəbl/",
        "senses": [{"pos": "adj", "meaning": "可再生的"}],
        "examples": [
            {"en": "The government encourages the use of renewable energy.", "zh": "政府鼓励使用可再生能源。"}
        ],
        "collocations": ["renewable energy"],
        "topics": ["ecology_environment", "science_technology"],
        "exam_types": ["cet4", "cet6"],
        "difficulty": "intermediate",
    },
    {
        "type": "word",
        "headword": "green",
        "phonetic_br": "/ɡriːn/",
        "phonetic_us": "/ɡriːn/",
        "senses": [{"pos": "adj", "meaning": "环保的；绿色的"}],
        "examples": [
            {"en": "Green development has become a national strategy.", "zh": "绿色发展已成为国家战略。"}
        ],
        "collocations": ["green development", "green energy"],
        "topics": ["ecology_environment"],
        "exam_types": ["cet4"],
        "difficulty": "basic",
    },

    # ============ 社会 ============
    {
        "type": "word",
        "headword": "harmony",
        "phonetic_br": "/ˈhɑːməni/",
        "phonetic_us": "/ˈhɑːrməni/",
        "senses": [{"pos": "n", "meaning": "和谐；融洽"}],
        "examples": [
            {"en": "Building a harmonious society is a shared goal.", "zh": "建设和谐社会是共同的目标。", "target": "harmonious"}
        ],
        "collocations": ["harmonious society", "in harmony with"],
        "topics": ["social_life", "traditional_culture"],
        "exam_types": ["cet4", "cet6"],
        "difficulty": "intermediate",
    },
    {
        "type": "word",
        "headword": "well-being",
        "phonetic_br": None,
        "phonetic_us": None,
        "senses": [{"pos": "n", "meaning": "福祉；幸福安康"}],
        "examples": [
            {"en": "The policy is designed to improve people's well-being.", "zh": "这项政策旨在改善人民的福祉。"}
        ],
        "collocations": ["people's well-being"],
        "topics": ["social_life"],
        "exam_types": ["cet6"],
        "difficulty": "advanced",
    },
    {
        "type": "phrase",
        "headword": "with the development of",
        "phonetic_br": None,
        "phonetic_us": None,
        "senses": [{"pos": None, "meaning": "随着……的发展"}],
        "phrase_type": "prep_phrase",
        "examples": [
            {"en": "With the development of the economy, people's living standards have risen greatly.", "zh": "随着经济的发展，人们的生活水平大幅提高。"}
        ],
        "collocations": ["with the development of society"],
        "topics": ["economy"],
        "exam_types": ["cet4", "cet6"],
        "difficulty": "basic",
    },
    {
        "type": "word",
        "headword": "urbanization",
        "phonetic_br": "/ˌɜːbənaɪˈzeɪʃn/",
        "phonetic_us": "/ˌɜːrbənəˈzeɪʃn/",
        "senses": [{"pos": "n", "meaning": "城市化；城镇化"}],
        "examples": [
            {"en": "Urbanization has transformed the lives of millions of rural residents.", "zh": "城镇化改变了数以百万计农村居民的生活。"}
        ],
        "collocations": ["rapid urbanization"],
        "topics": ["social_life"],
        "exam_types": ["cet6"],
        "difficulty": "advanced",
    },
    {
        "type": "word",
        "headword": "diverse",
        "phonetic_br": "/daɪˈvɜːs/",
        "phonetic_us": "/daɪˈvɜːrs/",
        "senses": [{"pos": "adj", "meaning": "多样的；多元的"}],
        "examples": [
            {"en": "China is a country with diverse ethnic groups and cultures.", "zh": "中国是一个拥有多民族和多元文化的国家。"}
        ],
        "collocations": ["diverse cultures", "diverse ethnic groups"],
        "topics": ["social_life", "traditional_culture"],
        "exam_types": ["cet4", "cet6"],
        "difficulty": "intermediate",
    },
]
