# 科技史与江苏地理知识扩展实现计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 给现有「小呆」CLI 聊天机器人增加「世界科技发展史」和「江苏行政区地理位置」两个知识领域，支持事实问答、列表/时间线、位置/关系判断、比较/属性查询。

**Architecture:** 把单文件 `chat/skills/knowledge.py` 升级为 `chat/skills/knowledge/` 包，保留原有基础事实库为 `basic.py`，新增 `tech_history.py` 与 `jiangsu_geo.py`；`__init__.py` 做统一入口，依次询问三个子库。数据放项目根 `data/` 下的两个 JSON 文件，由 `_data.py` 带缓存加载。路由扩展知识类问句识别，Bot 无需改动调度方式。

**Tech Stack:** Python 3（仅标准库：`re`、`json`、`functools`、`pathlib`、`unittest`），无第三方依赖。

**执行约定：** 本机没有 `python` 命令，统一用 `python3`。若在隔离 worktree 中执行，所有命令在工作区根目录运行。测试命令统一为 `python3 -m unittest discover -s tests -t . -v`。

---

## 文件结构

| 文件 | 职责 |
|------|------|
| `chat/skills/knowledge/__init__.py` | 统一入口 `handle(text)`，重新导出 basic 的 API |
| `chat/skills/knowledge/basic.py` | 原有小事实库（从 `knowledge.py` 原样迁入） |
| `chat/skills/knowledge/_data.py` | JSON 加载（带缓存） |
| `chat/skills/knowledge/tech_history.py` | 科技史问答 |
| `chat/skills/knowledge/jiangsu_geo.py` | 江苏地理问答 |
| `data/tech_history.json` | 科技史数据（18 事件 + 3 时代） |
| `data/jiangsu_geo.json` | 江苏地理数据（省会 + 13 市） |
| `tests/test_data_files.py` | 数据完整性测试 |
| `tests/test_tech_history.py` | 科技史问答测试 |
| `tests/test_jiangsu_geo.py` | 江苏地理问答测试 |
| `tests/test_router.py` | 增加新问法分类测试（修改） |
| `tests/test_bot.py` | 增加端到端测试（修改） |
| `README.md` | 补充能力示例（修改） |

---

## Task 1: 将 knowledge 单文件升级为包（保留兼容）

**Files:**
- Create: `chat/skills/knowledge/basic.py`
- Create: `chat/skills/knowledge/__init__.py`
- Delete: `chat/skills/knowledge.py`

- [ ] **Step 1: 创建包目录与原样迁移的基础模块**

创建目录 `chat/skills/knowledge/`，并在其中新建 `basic.py`，内容为当前 `chat/skills/knowledge.py` 的完整内容：

```python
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
```

- [ ] **Step 2: 创建包入口，先只代理 basic**

Create `chat/skills/knowledge/__init__.py`:

```python
from .basic import (
    CATEGORY_PARENT,
    FACTS,
    KNOWN_CATEGORIES,
    category_chain,
    is_a,
)
from .basic import handle as _basic_handle


def handle(text):
    return _basic_handle(text)
```

- [ ] **Step 3: 删除旧单文件并清理缓存**

```bash
rm chat/skills/knowledge.py
rm -rf chat/skills/__pycache__ chat/skills/knowledge/__pycache__
```

- [ ] **Step 4: 运行原有测试确认兼容**

Run: `python3 -m unittest tests.test_knowledge -v`
Expected: PASS（9 个测试全部 OK）

Run: `python3 -m unittest discover -s tests -t . -v`
Expected: PASS（现有 114 个测试全部通过）

- [ ] **Step 5: 提交**

```bash
git add chat/skills/knowledge
git add -u chat/skills
git commit -m "refactor: 将知识技能拆分为包"
```

---

## Task 2: 数据文件与加载器

**Files:**
- Create: `data/tech_history.json`
- Create: `data/jiangsu_geo.json`
- Create: `chat/skills/knowledge/_data.py`
- Test: `tests/test_data_files.py`

- [ ] **Step 1: 写失败的数据完整性测试**

Create `tests/test_data_files.py`:

```python
import unittest

from chat.skills.knowledge._data import load_json


class TestDataFiles(unittest.TestCase):
    def test_tech_history_data(self):
        data = load_json("tech_history.json")
        self.assertEqual(len(data["events"]), 18)
        self.assertEqual(len(data["eras"]), 3)
        for event in data["events"]:
            for key in ("name", "inventor", "year", "desc"):
                self.assertIn(key, event)
            self.assertIsInstance(event["year"], int)

    def test_jiangsu_geo_data(self):
        data = load_json("jiangsu_geo.json")
        self.assertEqual(len(data["cities"]), 13)
        names = {city["name"] for city in data["cities"]}
        self.assertEqual(len(names), 13)
        self.assertEqual(data["province"]["capital"], "南京")
        for city in data["cities"]:
            self.assertIn(city["region"], {"苏南", "苏中", "苏北"})
            self.assertIsInstance(city["river"], bool)
            self.assertIsInstance(city["coast"], bool)


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: 运行测试确认失败**

Run: `python3 -m unittest tests.test_data_files -v`
Expected: FAIL，报错 `ModuleNotFoundError: No module named 'chat.skills.knowledge._data'`

- [ ] **Step 3: 创建数据文件**

Create `data/tech_history.json`:

```json
{
  "events": [
    {"name": "造纸术", "aliases": ["纸"], "inventor": "蔡伦", "year": 105, "approx": false, "era": "古代", "region": "中国", "desc": "东汉蔡伦改进造纸术，使纸张更便宜、更易普及。"},
    {"name": "活字印刷术", "aliases": ["印刷术", "活字印刷"], "inventor": "毕昇", "year": 1040, "approx": true, "era": "古代", "region": "中国", "desc": "北宋毕昇发明活字印刷术。"},
    {"name": "火药", "aliases": [], "inventor": "中国古代炼丹家", "year": 850, "approx": true, "era": "古代", "region": "中国", "desc": "唐代炼丹过程中发明了火药。"},
    {"name": "指南针", "aliases": ["司南"], "inventor": "中国古代", "year": 1000, "approx": true, "era": "古代", "region": "中国", "desc": "战国时期出现司南，宋代把指南针用于航海。"},
    {"name": "万有引力定律", "aliases": ["万有引力"], "inventor": "牛顿", "year": 1687, "approx": false, "era": "近代", "region": "英国", "desc": "牛顿在《自然哲学的数学原理》中提出万有引力定律。"},
    {"name": "蒸汽机", "aliases": [], "inventor": "瓦特", "year": 1769, "approx": false, "era": "第一次工业革命", "region": "英国", "desc": "瓦特改良蒸汽机，推动工业革命。"},
    {"name": "进化论", "aliases": ["生物进化论"], "inventor": "达尔文", "year": 1859, "approx": false, "era": "近代", "region": "英国", "desc": "达尔文在《物种起源》中提出进化论。"},
    {"name": "电话", "aliases": [], "inventor": "贝尔", "year": 1876, "approx": false, "era": "第二次工业革命", "region": "美国", "desc": "贝尔发明电话。"},
    {"name": "电灯", "aliases": ["白炽灯", "灯泡"], "inventor": "爱迪生", "year": 1879, "approx": false, "era": "第二次工业革命", "region": "美国", "desc": "爱迪生改良出可长时间使用的实用白炽灯。"},
    {"name": "汽车", "aliases": [], "inventor": "卡尔·本茨", "year": 1886, "approx": false, "era": "第二次工业革命", "region": "德国", "desc": "本茨制造出第一辆实用的内燃机汽车。"},
    {"name": "无线电", "aliases": ["无线电报"], "inventor": "马可尼", "year": 1895, "approx": false, "era": "第二次工业革命", "region": "意大利", "desc": "马可尼实现无线电报通信。"},
    {"name": "飞机", "aliases": [], "inventor": "莱特兄弟", "year": 1903, "approx": false, "era": "第二次工业革命", "region": "美国", "desc": "莱特兄弟完成首次有动力、持续、可控的飞行。"},
    {"name": "相对论", "aliases": [], "inventor": "爱因斯坦", "year": 1905, "approx": false, "era": "现代", "region": "德国", "desc": "爱因斯坦提出狭义相对论，1915年又提出广义相对论。"},
    {"name": "青霉素", "aliases": ["盘尼西林"], "inventor": "弗莱明", "year": 1928, "approx": false, "era": "现代", "region": "英国", "desc": "弗莱明发现青霉素。"},
    {"name": "电子计算机", "aliases": ["计算机", "ENIAC"], "inventor": "莫奇利和埃克特", "year": 1946, "approx": false, "era": "第三次科技革命", "region": "美国", "desc": "ENIAC 是第一台通用电子计算机。"},
    {"name": "DNA双螺旋结构", "aliases": ["DNA", "DNA双螺旋"], "inventor": "沃森和克里克", "year": 1953, "approx": false, "era": "现代", "region": "英国", "desc": "沃森和克里克提出 DNA 双螺旋结构模型。"},
    {"name": "互联网", "aliases": ["因特网"], "inventor": "ARPANET 项目", "year": 1969, "approx": false, "era": "第三次科技革命", "region": "美国", "desc": "ARPANET 建成，被视为互联网的起点。"},
    {"name": "阿波罗登月", "aliases": ["登月", "阿波罗11号"], "inventor": "阿波罗11号", "year": 1969, "approx": false, "era": "第三次科技革命", "region": "美国", "desc": "阿波罗11号首次把人类送上月球。"}
  ],
  "eras": [
    {"name": "第一次工业革命", "period": "18世纪60年代起", "region": "英国", "desc": "以蒸汽机为标志，机器生产逐步取代手工劳动。"},
    {"name": "第二次工业革命", "period": "19世纪70年代起", "region": "欧美", "desc": "以电力和内燃机为标志。"},
    {"name": "第三次科技革命", "period": "20世纪四五十年代起", "region": "美国等", "desc": "以原子能、电子计算机、航天和生物技术为标志。"}
  ]
}
```

Create `data/jiangsu_geo.json`:

```json
{
  "province": {
    "name": "江苏省",
    "capital": "南京",
    "neighbors": ["山东", "安徽", "浙江", "上海"],
    "coast": true,
    "desc": "位于中国东部沿海、长江下游，东临黄海，与山东、安徽、浙江、上海相邻。"
  },
  "cities": [
    {"name": "南京", "aliases": ["南京市"], "region": "苏南", "river": true, "coast": false, "desc": "江苏省会，位于江苏西南部、长江下游。"},
    {"name": "无锡", "aliases": ["无锡市"], "region": "苏南", "river": true, "coast": false, "desc": "位于江苏南部、太湖北岸。"},
    {"name": "徐州", "aliases": ["徐州市"], "region": "苏北", "river": false, "coast": false, "desc": "位于江苏西北部，是苏北重要城市。"},
    {"name": "常州", "aliases": ["常州市"], "region": "苏南", "river": true, "coast": false, "desc": "位于江苏南部、长江下游南岸。"},
    {"name": "苏州", "aliases": ["苏州市"], "region": "苏南", "river": true, "coast": false, "desc": "位于江苏东南部，东邻上海。"},
    {"name": "南通", "aliases": ["南通市"], "region": "苏中", "river": true, "coast": true, "desc": "位于长江入海口北岸，东临黄海。"},
    {"name": "连云港", "aliases": ["连云港市"], "region": "苏北", "river": false, "coast": true, "desc": "位于江苏东北部，东临黄海。"},
    {"name": "淮安", "aliases": ["淮安市"], "region": "苏北", "river": false, "coast": false, "desc": "位于江苏中北部，淮河下游。"},
    {"name": "盐城", "aliases": ["盐城市"], "region": "苏北", "river": false, "coast": true, "desc": "位于江苏东部沿海，东临黄海。"},
    {"name": "扬州", "aliases": ["扬州市"], "region": "苏中", "river": true, "coast": false, "desc": "位于江苏中部，长江下游北岸。"},
    {"name": "镇江", "aliases": ["镇江市"], "region": "苏南", "river": true, "coast": false, "desc": "位于江苏南部，长江下游南岸。"},
    {"name": "泰州", "aliases": ["泰州市"], "region": "苏中", "river": true, "coast": false, "desc": "位于江苏中部，长江下游北岸。"},
    {"name": "宿迁", "aliases": ["宿迁市"], "region": "苏北", "river": false, "coast": false, "desc": "位于江苏北部。"}
  ]
}
```

- [ ] **Step 4: 写数据加载器**

Create `chat/skills/knowledge/_data.py`:

```python
import json
from functools import lru_cache
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[3] / "data"


@lru_cache(maxsize=None)
def load_json(filename):
    path = DATA_DIR / filename
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)
```

- [ ] **Step 5: 运行测试确认通过**

Run: `python3 -m unittest tests.test_data_files -v`
Expected: PASS（2 个测试全部 OK）

Run: `python3 -m unittest discover -s tests -t . -v`
Expected: PASS（无回归）

- [ ] **Step 6: 提交**

```bash
git add data chat/skills/knowledge/_data.py tests/test_data_files.py
git commit -m "feat: 添加科技史与江苏地理数据"
```

---

## Task 3: 科技史模块

**Files:**
- Create: `chat/skills/knowledge/tech_history.py`
- Create: `tests/test_tech_history.py`
- Modify: `chat/skills/knowledge/__init__.py`

- [ ] **Step 1: 写失败的测试**

Create `tests/test_tech_history.py`:

```python
import unittest

from chat.skills.knowledge import tech_history


class TestTechHistory(unittest.TestCase):
    def test_who_invented_light_bulb(self):
        self.assertIn("爱迪生", tech_history.handle("谁发明了电灯"))

    def test_when_light_bulb(self):
        reply = tech_history.handle("电灯是什么时候发明的")
        self.assertIn("1879", reply)

    def test_inventor_lookup(self):
        self.assertIn("电灯", tech_history.handle("爱迪生发明了什么"))

    def test_compare_order(self):
        reply = tech_history.handle("先有电话还是先有电灯")
        self.assertIn("电话", reply)
        self.assertIn("早", reply)

    def test_era(self):
        self.assertIn("蒸汽机", tech_history.handle("第一次工业革命是什么"))

    def test_timeline(self):
        reply = tech_history.handle("科技发展史时间线")
        self.assertIn("1879", reply)
        self.assertIn("1946", reply)

    def test_what_is(self):
        self.assertIn("白炽灯", tech_history.handle("什么是电灯"))

    def test_bare_event(self):
        self.assertIn("1879", tech_history.handle("电灯"))

    def test_unknown_returns_none(self):
        self.assertIsNone(tech_history.handle("谁发明了时光机"))
        self.assertIsNone(tech_history.handle("火星在哪里"))


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: 运行测试确认失败**

Run: `python3 -m unittest tests.test_tech_history -v`
Expected: FAIL，报错 `ModuleNotFoundError: No module named 'chat.skills.knowledge.tech_history'`

- [ ] **Step 3: 写科技史模块**

Create `chat/skills/knowledge/tech_history.py`:

```python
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
_TIMELINE_RE = re.compile(r"时间线|大事记|科技史|科技发展史|有哪些大事|发展历程")
_INVENTOR_LOOKUP_RE = re.compile(r"发明了什么|发明了哪些|有什么发明|发明过什么|的发明")


def _event_matches(text):
    matched = []
    for event in _events():
        names = [event["name"], *event.get("aliases", [])]
        if any(name and name in text for name in names):
            matched.append(event)
    return matched


def _find_event(text):
    matches = _event_matches(text)
    return matches[0] if matches else None


def _year_text(event):
    return f"约{event['year']}年" if event.get("approx") else f"{event['year']}年"


def _inventor_events(text):
    hits = []
    for event in _events():
        inventor = event.get("inventor", "")
        base = inventor.split("（")[0]
        if inventor and (inventor in text or (base and base in text)):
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


def handle(text):
    text = text.strip()

    era_reply = _era_reply(text)
    if era_reply and ("什么" in text or "介绍" in text or "哪" in text or "年代" in text):
        return era_reply

    if _INVENTOR_LOOKUP_RE.search(text):
        events = _inventor_events(text)
        if events:
            parts = "、".join(
                f"{event['name']}（{_year_text(event)}）" for event in events
            )
            return f"{events[0]['inventor']} 相关的科技成就有：{parts}。"

    match = _WHAT_IS_RE.fullmatch(text)
    if match:
        event = _find_event(match.group(1).strip())
        if event:
            return event["desc"]
        return None

    if _TIMELINE_RE.search(text):
        return _timeline()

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

    event = _find_event(text)
    if not event:
        return None

    if _APPEARANCE_RE.search(text):
        return f"通常认为是{event['inventor']}（{event['name']}，{_year_text(event)}）。"
    if _YEAR_RE.search(text):
        return f"{event['name']}：{_year_text(event)}，{event['inventor']}。"

    return f"{event['name']}：{_year_text(event)}，{event['inventor']}。{event['desc']}"
```

- [ ] **Step 4: 把科技史接入统一入口**

Modify `chat/skills/knowledge/__init__.py` to:

```python
from . import tech_history
from .basic import (
    CATEGORY_PARENT,
    FACTS,
    KNOWN_CATEGORIES,
    category_chain,
    is_a,
)
from .basic import handle as _basic_handle


def handle(text):
    for skill in (_basic_handle, tech_history.handle):
        reply = skill(text)
        if reply:
            return reply
    return None
```

- [ ] **Step 5: 运行测试确认通过**

Run: `python3 -m unittest tests.test_tech_history -v`
Expected: PASS（9 个测试全部 OK）

Run: `python3 -m unittest discover -s tests -t . -v`
Expected: PASS（含 data/knowledge 测试，无回归）

- [ ] **Step 6: 提交**

```bash
git add chat/skills/knowledge/tech_history.py chat/skills/knowledge/__init__.py tests/test_tech_history.py
git commit -m "feat: 添加科技史问答模块"
```

---

## Task 4: 江苏地理模块

**Files:**
- Create: `chat/skills/knowledge/jiangsu_geo.py`
- Create: `tests/test_jiangsu_geo.py`
- Modify: `chat/skills/knowledge/__init__.py`

- [ ] **Step 1: 写失败的测试**

Create `tests/test_jiangsu_geo.py`:

```python
import unittest

from chat.skills.knowledge import jiangsu_geo


class TestJiangsuGeo(unittest.TestCase):
    def test_capital(self):
        self.assertIn("南京", jiangsu_geo.handle("江苏省会在哪"))

    def test_city_count_and_list(self):
        reply = jiangsu_geo.handle("江苏有哪些地级市")
        for name in ["南京", "苏州", "徐州", "连云港", "宿迁"]:
            self.assertIn(name, reply)
        self.assertIn("13", reply)

    def test_neighbors(self):
        reply = jiangsu_geo.handle("江苏和哪些省接壤")
        for name in ["山东", "安徽", "浙江", "上海"]:
            self.assertIn(name, reply)

    def test_city_where(self):
        self.assertIn("南京", jiangsu_geo.handle("南京在哪里"))

    def test_province_of_city(self):
        self.assertIn("江苏", jiangsu_geo.handle("苏州是哪个省的"))

    def test_region_yes(self):
        self.assertIn("苏南", jiangsu_geo.handle("苏州在苏南吗"))

    def test_region_no_corrects(self):
        reply = jiangsu_geo.handle("徐州在苏南吗")
        self.assertIn("不是", reply)
        self.assertIn("苏北", reply)

    def test_coast_yes(self):
        self.assertIn("沿海", jiangsu_geo.handle("连云港靠海吗"))

    def test_coast_no(self):
        self.assertIn("不沿海", jiangsu_geo.handle("南京靠海吗"))

    def test_river_yes(self):
        self.assertIn("沿江", jiangsu_geo.handle("南京沿江吗"))

    def test_coastal_city_list(self):
        reply = jiangsu_geo.handle("江苏有哪些沿海城市")
        for name in ["连云港", "盐城", "南通"]:
            self.assertIn(name, reply)

    def test_unknown_returns_none(self):
        self.assertIsNone(jiangsu_geo.handle("火星在哪里"))
        self.assertIsNone(jiangsu_geo.handle("时光机在江苏哪里"))


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: 运行测试确认失败**

Run: `python3 -m unittest tests.test_jiangsu_geo -v`
Expected: FAIL，报错 `ModuleNotFoundError: No module named 'chat.skills.knowledge.jiangsu_geo'`

- [ ] **Step 3: 写江苏地理模块**

Create `chat/skills/knowledge/jiangsu_geo.py`:

```python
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

    return city["desc"]
```

- [ ] **Step 4: 把江苏地理接入统一入口**

Modify `chat/skills/knowledge/__init__.py` to:

```python
from . import jiangsu_geo, tech_history
from .basic import (
    CATEGORY_PARENT,
    FACTS,
    KNOWN_CATEGORIES,
    category_chain,
    is_a,
)
from .basic import handle as _basic_handle


def handle(text):
    for skill in (_basic_handle, tech_history.handle, jiangsu_geo.handle):
        reply = skill(text)
        if reply:
            return reply
    return None
```

- [ ] **Step 5: 运行测试确认通过**

Run: `python3 -m unittest tests.test_jiangsu_geo -v`
Expected: PASS（12 个测试全部 OK）

Run: `python3 -m unittest discover -s tests -t . -v`
Expected: PASS（无回归）

- [ ] **Step 6: 提交**

```bash
git add chat/skills/knowledge/jiangsu_geo.py chat/skills/knowledge/__init__.py tests/test_jiangsu_geo.py
git commit -m "feat: 添加江苏地理问答模块"
```

---

## Task 5: 路由扩展与端到端集成

**Files:**
- Modify: `chat/router.py`
- Modify: `tests/test_router.py`
- Modify: `tests/test_bot.py`

- [ ] **Step 1: 写失败的路由与端到端测试**

在 `tests/test_router.py` 的 `TestRouter` 类中追加方法：

```python
    def test_new_knowledge_questions(self):
        cases = [
            "谁发明了电灯",
            "电灯什么时候发明的",
            "南京在哪里",
            "江苏有哪些地级市",
            "苏州在苏南吗",
            "连云港靠海吗",
            "江苏和哪些省接壤",
            "先有电话还是先有电灯",
        ]
        for text in cases:
            self.assertEqual(classify(text, self.memory), "knowledge", text)
```

在 `tests/test_bot.py` 的 `TestBot` 类中追加方法：

```python
    def test_tech_history_flow(self):
        bot = Bot()
        self.assertIn("爱迪生", bot.respond("谁发明了电灯"))
        self.assertIn("1879", bot.respond("电灯是什么时候发明的"))

    def test_jiangsu_geo_flow(self):
        bot = Bot()
        self.assertIn("南京", bot.respond("江苏省会在哪"))
        reply = bot.respond("江苏有哪些地级市")
        self.assertIn("南京", reply)
        self.assertIn("苏州", reply)
        self.assertIn("苏南", bot.respond("苏州在苏南吗"))

    def test_unknown_knowledge_falls_back(self):
        bot = Bot()
        self.assertIn(bot.respond("谁发明了时光机"), responses.RESPONSES["fallback"])
```

- [ ] **Step 2: 运行测试确认失败**

Run: `python3 -m unittest tests.test_router -v`
Expected: FAIL，新问法中有若干被判为 `fallback`

Run: `python3 -m unittest tests.test_bot -v`
Expected: FAIL，新知识问题返回兜底而非知识答案

- [ ] **Step 3: 扩展路由的知识识别**

Modify `chat/router.py`：

1. 将 `_KNOWLEDGE_QUESTION_RE` 改为：

```python
_KNOWLEDGE_QUESTION_RE = re.compile(r"(?:是|属于|在).+(?:吗|嘛)[?？]?$")
```

2. 在 `_CHITCHAT_WORDS` 之后新增：

```python
_KNOWLEDGE_KEYWORDS = (
    "发明", "发现", "提出", "改良", "创立", "首次",
    "什么时候", "哪一年", "哪年", "何时", "年代",
    "时间线", "大事记", "科技史", "科技发展", "工业革命",
    "在哪里", "在哪", "位于", "位置", "哪个省", "哪个市",
    "哪些", "几座", "几个", "多少个", "省会",
    "接壤", "相邻", "邻省", "沿海", "靠海", "海边", "临海", "沿江",
    "苏南", "苏中", "苏北", "地理", "江苏", "地级市",
    "先有", "哪个先", "哪个早", "谁更早", "更早", "先后", "早于", "晚于",
)
```

3. 将 `_is_knowledge` 改为：

```python
def _is_knowledge(text):
    if re.match(r"^(?:什么是|啥是)", text):
        return True
    if "是不是" in text:
        return True
    if _KNOWLEDGE_QUESTION_RE.search(text):
        return True
    if "属于" in text:
        return True
    return any(keyword in text for keyword in _KNOWLEDGE_KEYWORDS)
```

- [ ] **Step 4: 运行测试确认通过**

Run: `python3 -m unittest tests.test_router -v`
Expected: PASS（全部 OK）

Run: `python3 -m unittest tests.test_bot -v`
Expected: PASS（全部 OK）

Run: `python3 -m unittest discover -s tests -t . -v`
Expected: PASS（无回归）

- [ ] **Step 5: 提交**

```bash
git add chat/router.py tests/test_router.py tests/test_bot.py
git commit -m "feat: 扩展知识类问句路由并集成端到端测试"
```

---

## Task 6: README 与命令行冒烟测试

**Files:**
- Modify: `README.md`

- [ ] **Step 1: 更新 README 能力示例**

在 `README.md` 的「能力示例」代码块中，补充以下示例（放在现有示例之后、退出说明之前）：

```
你> 谁发明了电灯
小呆：通常认为是爱迪生（电灯，1879年）。

你> 电灯是什么时候发明的
小呆：电灯：1879年，爱迪生。

你> 先有电话还是先有电灯
小呆：电话（1876年）比电灯（1879年）早，电话更早。

你> 江苏省会在哪
小呆：江苏省会是南京。

你> 江苏有哪些地级市
小呆：江苏共有 13 个地级市：南京、无锡、徐州、常州、苏州、南通、连云港、淮安、盐城、扬州、镇江、泰州、宿迁。

你> 苏州在苏南吗
小呆：是的，苏州属于苏南。

你> 连云港靠海吗
小呆：是的，连云港沿海。
```

并在 README 末尾的能力说明中补一句：新增「世界科技发展史」和「江苏行政区地理位置」两个本地知识领域，数据位于 `data/` 目录。

- [ ] **Step 2: 命令行冒烟测试**

Run:

```bash
printf '谁发明了电灯\n电灯是什么时候发明的\n江苏省会在哪\n江苏有哪些地级市\n苏州在苏南吗\n连云港靠海吗\n谁发明了时光机\n退出\n' | python3 main.py
```

Expected: 输出包含「爱迪生」「1879」「南京」「13 个地级市」「是的，苏州属于苏南」「是的，连云港沿海」；对「谁发明了时光机」给出兜底回复；最后告别并正常退出（exit code 0）。

- [ ] **Step 3: 运行全量测试**

Run: `python3 -m unittest discover -s tests -t . -v`
Expected: PASS（无回归）

- [ ] **Step 4: 提交**

```bash
git add README.md
git commit -m "docs: 补充科技史与江苏地理能力示例"
```

---

## Task 7: 全量验证

**Files:** 无新增文件。

- [ ] **Step 1: 运行全部单元测试**

Run: `python3 -m unittest discover -s tests -t . -v`
Expected: PASS，全部测试通过，无 FAIL、无 ERROR。

- [ ] **Step 2: 验证无第三方依赖、无 eval**

Run: `grep -rnE "^(import|from) " chat main.py`
Expected: 只出现 `re`、`json`、`functools`、`pathlib`、`unittest` 及本项目模块，不出现第三方包。

Run: `grep -rnE "\beval\(|\bexec\(" chat main.py`
Expected: 无输出（退出码非 0 也可，表示没找到）。

- [ ] **Step 3: 验证数据文件**

Run:

```bash
python3 -c "from chat.skills.knowledge._data import load_json; t=load_json('tech_history.json'); j=load_json('jiangsu_geo.json'); print(len(t['events']), len(t['eras']), len(j['cities']))"
```

Expected: `18 3 13`

- [ ] **Step 4: 确认工作区干净**

Run: `git status --short`
Expected: 无输出（working tree clean），或仅有临时 `__pycache__` 之类被忽略文件。

- [ ] **Step 5: 最终提交（如有遗漏文件）**

```bash
git add -A
git commit -m "chore: 完成科技史与江苏地理知识扩展"
```

若上一步显示工作区已干净，则跳过本步。

---

## 自检结论

- **规格覆盖**：数据文件与加载（Task 2）、基础库迁移/兼容（Task 1）、科技史问答（Task 3）、江苏地理问答（Task 4）、路由识别（Task 5）、Bot 端到端与 README（Task 5/6）、数据与依赖验证（Task 7）均覆盖。
- **接口一致性**：三个子模块统一 `handle(text) -> str | None`；`load_json(filename)` 与懒加载助手 `_events()/_eras()/_cities()/_province()` 在测试与实现中命名一致。
- **无占位符**：所有步骤均给出完整代码或确切命令与预期输出。
- **TDD/频繁提交**：每个任务先写/确认失败，再实现，再验证，再提交。
