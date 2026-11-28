import re

from ._data import load_json


def _data():
    return load_json("jiangsu_geo.json")


def _province():
    return _data()["province"]


def _cities():
    return _data()["cities"]


_REGION_WORDS = (
    ("苏南", "苏南"), ("南部", "苏南"), ("南边", "苏南"), ("偏南", "苏南"),
    ("苏中", "苏中"), ("中部", "苏中"), ("中间", "苏中"),
    ("苏北", "苏北"), ("北部", "苏北"), ("北边", "苏北"), ("偏北", "苏北"),
)
_COAST_RE = re.compile(r"靠海|沿海|海边|临海")
_RIVER_RE = re.compile(r"沿江|长江|靠江|临江")
_YES_NO_RE = re.compile(r"吗|嘛|是不是|属于")
_LIST_RE = re.compile(r"有哪些|哪些|几座|几个|多少个|多少座|多少")
_CITY_LIST_RE = re.compile(r"地级市|城市|市")
_NEIGHBOR_RE = re.compile(r"接壤|相邻|邻省|周边省份|和哪些省|邻接")
_NEGATED_COAST_RE = re.compile(r"不(?:靠海|沿海|临海)")
_NEGATED_RIVER_RE = re.compile(r"不(?:沿江|靠江|临江)")
_PROVINCE_OF_RE = re.compile(r"哪个省|属于哪个省|哪省|属于什么省")
_CAPITAL_RE = re.compile(r"省会")
_DESC_CUE_RE = re.compile(r"在哪里|在哪|位于|介绍|是什么|位置|是哪里|什么样")
_RELATIVE_RE = re.compile(r"在.+[东南西北]边")

# 城市名后面允许出现的字符：句末、空白、标点，或常见问句/语法用字。
_ALLOWED_AFTER = set(
    "，。！？；：、,.!?;:是 的 和 与 跟 在 靠 临 沿 属 位 有 哪 什 谁 几 多 吗 呢 啊 呀 到 省"
)
_ALLOWED_AFTER.discard(" ")


def _has_token(text, name):
    index = text.find(name)
    while index != -1:
        end = index + len(name)
        after = text[end] if end < len(text) else ""
        if after == "" or after.isspace() or after in _ALLOWED_AFTER:
            return True
        index = text.find(name, index + 1)
    return False


def _find_city(text):
    matches = []
    for city in _cities():
        names = [city["name"], *city.get("aliases", [])]
        best = 0
        for name in names:
            if name and _has_token(text, name):
                best = max(best, len(name))
        if best:
            matches.append((best, city))
    matches.sort(key=lambda item: item[0], reverse=True)
    return matches[0][1] if matches else None


def _find_region(text):
    for word, region in _REGION_WORDS:
        if word in text:
            return region
    return None


def _city_list(predicate):
    return "、".join(city["name"] for city in _cities() if predicate(city))


def _describe(city):
    return f"{city['name']}：{city['desc']}"


def _is_bare_city(text, city):
    names = {city["name"], *city.get("aliases", [])}
    return text.rstrip("。.!！?？ \t") in names


def is_bare_city_name(text):
    stripped = text.strip().rstrip("。.!！?？ \t")
    for city in _cities():
        names = {city["name"], *city.get("aliases", [])}
        if stripped in names:
            return True
    return False


def handle(text):
    text = text.strip()
    city = _find_city(text)

    if _CAPITAL_RE.search(text):
        if city:
            if city["name"] == _province()["capital"]:
                return f"是的，{city['name']}是江苏省会。"
            return f"不是，江苏省会是{_province()['capital']}。"
        return f"江苏省会是{_province()['capital']}。"

    if "江苏" in text and _NEIGHBOR_RE.search(text):
        return f"江苏与{'、'.join(_province()['neighbors'])}相邻，东临黄海。"

    if "江苏" in text and _LIST_RE.search(text) and (
        _NEGATED_COAST_RE.search(text) or _NEGATED_RIVER_RE.search(text)
    ):
        return None

    if "江苏" in text and _LIST_RE.search(text) and _COAST_RE.search(text) and _RIVER_RE.search(text):
        coast = _city_list(lambda item: item["coast"])
        river = _city_list(lambda item: item["river"])
        return f"江苏的沿海城市有：{coast}；沿江城市有：{river}。"

    if "江苏" in text and _LIST_RE.search(text) and _COAST_RE.search(text):
        return f"江苏的沿海城市有：{_city_list(lambda item: item['coast'])}。"

    if "江苏" in text and _LIST_RE.search(text) and _RIVER_RE.search(text):
        return f"江苏的沿江城市有：{_city_list(lambda item: item['river'])}。"

    if "江苏" in text and _LIST_RE.search(text) and _CITY_LIST_RE.search(text):
        return f"江苏共有 {len(_cities())} 个地级市：{_city_list(lambda item: True)}。"

    if "江苏" in text and _COAST_RE.search(text) and _YES_NO_RE.search(text):
        if _province()["coast"]:
            return "是的，江苏东临黄海。"
        return "不是，江苏不沿海。"

    if not city:
        return None

    if _RELATIVE_RE.search(text):
        return None

    if _PROVINCE_OF_RE.search(text):
        return f"{city['name']}属于江苏省。"

    region = _find_region(text.replace("江苏", ""))
    if region:
        if _YES_NO_RE.search(text):
            if city["region"] == region:
                return f"是的，{city['name']}属于{region}。"
            return f"不是，{city['name']}属于{city['region']}。"
        return f"{city['name']}属于{city['region']}。"

    if _COAST_RE.search(text):
        if _YES_NO_RE.search(text):
            reply = "沿海" if city["coast"] else "不沿海"
            return f"{'是的' if city['coast'] else '不是'}，{city['name']}{reply}。"
        return f"{city['name']}{'沿海' if city['coast'] else '不沿海'}。"

    if _RIVER_RE.search(text):
        if _YES_NO_RE.search(text):
            reply = "沿江" if city["river"] else "不沿江"
            return f"{'是的' if city['river'] else '不是'}，{city['name']}{reply}。"
        return f"{city['name']}{'沿江' if city['river'] else '不沿江'}。"

    if "江苏" in text and _YES_NO_RE.search(text):
        return f"是的，{city['name']}属于江苏省。"

    if _DESC_CUE_RE.search(text) or _is_bare_city(text, city):
        return _describe(city)
    return None
