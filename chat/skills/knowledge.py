import re


FACTS = {
    "猫": {"category": "动物", "desc": "一种常见的哺乳动物，会抓老鼠，喜欢喵喵叫"},
    "狗": {"category": "动物", "desc": "人类的好朋友，忠诚又活泼"},
    "鸟": {"category": "动物", "desc": "有翅膀、通常会飞的动物"},
    "鱼": {"category": "动物", "desc": "生活在水里的动物"},
    "苹果": {"category": "水果", "desc": "一种常见的水果，红红甜甜的"},
    "香蕉": {"category": "水果", "desc": "黄色的水果，弯弯的"},
    "西瓜": {"category": "水果", "desc": "夏天吃的大水果，里面红红的"},
    "太阳": {"category": "恒星", "desc": "离我们最近的恒星，白天发光发热"},
    "月亮": {"category": "天体", "desc": "地球的卫星，晚上挂在天上"},
    "地球": {"category": "天体", "desc": "我们生活的星球"},
}

CATEGORY_PARENT = {
    "水果": "植物",
    "恒星": "天体",
}

KNOWN_CATEGORIES = (
    {fact["category"] for fact in FACTS.values()}
    | set(CATEGORY_PARENT)
    | set(CATEGORY_PARENT.values())
)


def category_chain(category):
    chain = []
    while category:
        chain.append(category)
        category = CATEGORY_PARENT.get(category)
    return chain


def is_a(entity, target):
    fact = FACTS.get(entity)
    if not fact:
        return None
    return target in category_chain(fact["category"])


def handle(text):
    text = text.strip()

    match = re.fullmatch(r"(?:什么是|啥是)\s*(.+?)[?？]?", text)
    if match:
        entity = match.group(1).strip()
        fact = FACTS.get(entity)
        if fact:
            return f"{entity}：{fact['desc']}"
        return None

    match = re.fullmatch(r"(.+?)是不是(.+?)[?？]?", text)
    if not match:
        match = re.fullmatch(r"(.+?)(?:是|属于)(.+?)(?:吗|嘛)[?？]?", text)
    if not match:
        return None

    entity = match.group(1).strip()
    target = match.group(2).strip()
    target = re.sub(r"[呢啊吗呀嘛吧]+$", "", target).strip()
    if target not in KNOWN_CATEGORIES:
        return None
    result = is_a(entity, target)
    if result is None:
        return None
    if result:
        return f"是的，{entity}是{target}"
    return f"不是，{entity}是{FACTS[entity]['category']}"
