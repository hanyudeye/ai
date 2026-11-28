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
_RIVER_RE = re.compile(r"沿江|长江")
_YES_NO_RE = re.compile(r"吗|嘛|是不是|属于")
_LIST_RE = re.compile(r"有哪些|哪些|几座|几个|多少个|多少座|多少")
_CITY_LIST_RE = re.compile(r"地级市|城市|市")
_NEIGHBOR_RE = re.compile(r"接壤|相邻|邻省|周边省份|和哪些省|邻接")
_PROVINCE_OF_RE = re.compile(r"哪个省|属于哪个省|哪省|属于什么省")
_CAPITAL_RE = re.compile(r"省会")


def _find_city(text):
    matches = []
    for city in _cities():
        names = [city["name"], *city.get("aliases", [])]
        for name in names:
            if name and name in text:
                matches.append((len(name), city))
                break
    matches.sort(key=lambda item: item[0], reverse=True)
    return matches[0][1] if matches else None


def _find_region(text):
    for word, region in _REGION_WORDS:
        if word in text:
            return region
    return None


def _city_list(predicate):
    return "、".join(city["name"] for city in _cities() if predicate(city))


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

    if "江苏" in text and _LIST_RE.search(text) and _COAST_RE.search(text):
        return f"江苏的沿海城市有：{_city_list(lambda item: item['coast'])}。"

    if "江苏" in text and _LIST_RE.search(text) and _RIVER_RE.search(text):
        return f"江苏的沿江城市有：{_city_list(lambda item: item['river'])}。"

    if "江苏" in text and _LIST_RE.search(text) and _CITY_LIST_RE.search(text):
        return f"江苏共有 {len(_cities())} 个地级市：{_city_list(lambda item: True)}。"

    if not city:
        return None

    if _PROVINCE_OF_RE.search(text):
        return f"{city['name']}属于江苏省。"

    region = _find_region(text)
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

    return f"{city['name']}：{city['desc']}"
