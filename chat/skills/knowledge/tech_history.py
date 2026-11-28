import re

from ._data import load_json


def _data():
    return load_json("tech_history.json")


def _events():
    return _data()["events"]


def _eras():
    return _data()["eras"]


_APPEARANCE_RE = re.compile(
    r"谁发明|谁发现|谁提出|谁改良|谁创立|是谁发明|是谁发现|发明者|发现者|提出者"
)
_YEAR_RE = re.compile(r"什么时候|哪一年|哪年|何时|什么年代|什么时间")
_WHAT_IS_RE = re.compile(r"^(?:什么是|啥是)\s*(.+?)[?？]?$")
_COMPARE_RE = re.compile(r"先有|哪个先|哪个早|谁更早|更早|早于|晚于|先后")
_TIMELINE_RE = re.compile(r"时间线|大事记|科技发展史|有哪些大事")
_INVENTOR_LOOKUP_RE = re.compile(r"发明了什么|发明了哪些|有什么发明|发明过什么|的发明")
_INVENTOR_COMPOUNDS = ("诺贝尔",)

# 事件/发明者名称后面允许出现的字符：句末、空白、标点，或常见问句/语法用字。
_ALLOWED_AFTER = set(
    "，。！？；：、,.!?;:是 的 和 与 跟 还 哪 什 谁 何 时 发 提 改 创 出 被 吗 呢 啊 呀 有 在 于 比 更 先 晚 早 到"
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


def _event_matches(text):
    matched = []
    for event in _events():
        names = [event["name"], *event.get("aliases", [])]
        if any(name and _has_token(text, name) for name in names):
            matched.append(event)
    return matched


def _find_event(text):
    matches = _event_matches(text)
    return matches[0] if matches else None


def _year_text(event):
    return f"约{event['year']}年" if event.get("approx") else f"{event['year']}年"


def _inventor_events(text):
    cleaned = text
    for compound in _INVENTOR_COMPOUNDS:
        cleaned = cleaned.replace(compound, "")
    hits = []
    for event in _events():
        inventor = event.get("inventor", "")
        if inventor and _has_token(cleaned, inventor):
            hits.append(event)
    return hits


def _era_reply(text):
    for era in _eras():
        if era["name"] in text:
            return f"{era['name']}：{era['period']}，{era['region']}。{era['desc']}"
    return None


def _timeline():
    lines = [
        f"{_year_text(event)} {event['name']}（{event['inventor']}）"
        for event in sorted(_events(), key=lambda item: item["year"])
    ]
    return "科技发展史大事记：\n" + "\n".join(lines)


def _describe(event):
    return f"{event['name']}：{_year_text(event)}，{event['inventor']}。{event['desc']}"


def _is_bare_event(text, event):
    names = {event["name"], *event.get("aliases", [])}
    return text.rstrip("。.!！?？ \t") in names


def bare_event_name(text):
    stripped = text.strip().rstrip("。.!！?？ \t")
    for event in _events():
        names = {event["name"], *event.get("aliases", [])}
        if stripped in names:
            return event
    return None


def is_bare_event(text):
    return bare_event_name(text) is not None


def handle(text):
    text = text.strip()
    event = _find_event(text)

    if event and _APPEARANCE_RE.search(text):
        return f"通常认为是{event['inventor']}（{event['name']}，{_year_text(event)}）。"
    if event and _YEAR_RE.search(text):
        return f"{event['name']}：{_year_text(event)}，{event['inventor']}。"

    if _INVENTOR_LOOKUP_RE.search(text):
        events = _inventor_events(text)
        if events:
            parts = "、".join(
                f"{event['name']}（{_year_text(event)}）" for event in events
            )
            return f"{events[0]['inventor']} 相关的科技成就有：{parts}。"

    if _COMPARE_RE.search(text):
        events = _event_matches(text)
        if len(events) >= 2:
            first, second = events[0], events[1]
            if first["year"] == second["year"]:
                return f"{first['name']}和{second['name']}都在{_year_text(first)}。"
            if first["year"] < second["year"]:
                early, late = first, second
            else:
                early, late = second, first
            return (
                f"{early['name']}（{_year_text(early)}）比"
                f"{late['name']}（{_year_text(late)}）早，{early['name']}更早。"
            )

    era_reply = _era_reply(text)
    if era_reply:
        return era_reply

    if _TIMELINE_RE.search(text):
        return _timeline()

    match = _WHAT_IS_RE.fullmatch(text)
    if match:
        entity_event = _find_event(match.group(1).strip())
        if entity_event:
            return entity_event["desc"]
        return None

    if event and ("是什么" in text or "介绍" in text or "讲讲" in text):
        return _describe(event)
    if event and _is_bare_event(text, event):
        return _describe(event)
    return None
