# 命令行聊天 AI 实现计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 用 Python 标准库实现一个命令行中文聊天机器人，能简单对话、记住称呼、做四则运算与连续计算、判定小型常识库内的事实，不会就承认不知道。

**Architecture:** 分层结构。`main.py` 负责 I/O 循环，`chat/bot.py` 编排「归一化 → 记忆 → 路由 → 技能 → 回复」，`chat/router.py` 决定意图，`chat/skills/` 下每个能力一个独立模块，`chat/memory.py` 保存会话状态。任何技能返回 `None` 或抛异常都交给兜底技能。

**Tech Stack:** Python 3（仅标准库：`re`、`random`、`unittest`），无第三方依赖。

---

## 文件结构

| 文件 | 职责 |
|------|------|
| `main.py` | CLI 入口：欢迎语、读输入、退出、打印回复 |
| `chat/__init__.py` | 包标记（空） |
| `chat/bot.py` | Bot 编排层 |
| `chat/memory.py` | 会话记忆与名字提取 |
| `chat/router.py` | 意图识别 |
| `chat/responses.py` | 回复模板与随机选择 |
| `chat/skills/__init__.py` | 包标记（空） |
| `chat/skills/arithmetic.py` | 四则运算、连续计算 |
| `chat/skills/knowledge.py` | 小型常识库、是/否判定 |
| `chat/skills/chitchat.py` | 问候/感谢/告别 |
| `chat/skills/fallback.py` | 承认不知道 |
| `tests/__init__.py` | 测试包标记（空） |
| `tests/test_responses.py` | 回复模板测试 |
| `tests/test_memory.py` | 记忆测试 |
| `tests/test_arithmetic.py` | 算术测试 |
| `tests/test_knowledge.py` | 常识测试 |
| `tests/test_chitchat.py` | 闲聊测试 |
| `tests/test_router.py` | 路由测试 |
| `tests/test_bot.py` | 端到端测试 |
| `README.md` | 使用说明 |

测试运行命令（在项目根目录）：

```bash
python -m unittest discover -s tests -t . -v
```

单个测试模块运行命令示例：

```bash
python -m unittest tests.test_memory -v
```

---

## Task 1: 项目骨架与记忆模块

**Files:**
- Create: `chat/__init__.py`
- Create: `chat/skills/__init__.py`
- Create: `tests/__init__.py`
- Create: `chat/memory.py`
- Test: `tests/test_memory.py`

- [ ] **Step 1: 创建空包标记文件**

创建以下三个空文件（内容为空即可）：

`chat/__init__.py`
`chat/skills/__init__.py`
`tests/__init__.py`

- [ ] **Step 2: 写失败的测试**

Create `tests/test_memory.py`:

```python
import unittest

from chat.memory import Memory


class TestMemory(unittest.TestCase):
    def test_extract_name_from_intro(self):
        memory = Memory()
        self.assertEqual(memory.extract_name("我叫小明"), "小明")
        self.assertEqual(memory.user_name, "小明")

    def test_extract_name_with_punctuation(self):
        memory = Memory()
        self.assertEqual(memory.extract_name("我叫小明。"), "小明")

    def test_question_word_is_not_a_name(self):
        memory = Memory()
        self.assertIsNone(memory.extract_name("我是谁"))
        self.assertIsNone(memory.user_name)
        self.assertIsNone(memory.extract_name("我叫什么"))
        self.assertIsNone(memory.user_name)

    def test_remember_name_directly(self):
        memory = Memory()
        memory.remember_name("小红")
        self.assertEqual(memory.user_name, "小红")

    def test_history_is_capped(self):
        memory = Memory()
        for i in range(30):
            memory.add_user(f"m{i}")
        self.assertEqual(len(memory.history), Memory.MAX_HISTORY)
        self.assertEqual(memory.history[-1], ("user", "m29"))

    def test_history_keeps_roles(self):
        memory = Memory()
        memory.add_user("你好")
        memory.add_ai("你好呀")
        self.assertEqual(memory.history, [("user", "你好"), ("ai", "你好呀")])


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 3: 运行测试确认失败**

Run: `python -m unittest tests.test_memory -v`
Expected: FAIL，报错 `ModuleNotFoundError: No module named 'chat.memory'`

- [ ] **Step 4: 写最小实现**

Create `chat/memory.py`:

```python
import re


class Memory:
    MAX_HISTORY = 20
    _NAME_PATTERNS = (
        re.compile(r"我(?:的名字)?叫\s*(\S+)"),
        re.compile(r"我的名字是\s*(\S+)"),
        re.compile(r"我是\s*(\S+)"),
    )
    _QUESTION_WORDS = {"谁", "什么", "哪位", "哪儿", "哪里"}

    def __init__(self):
        self.user_name = None
        self.history = []
        self.last_number = None
        self.last_topic = None

    def remember_name(self, name):
        name = name.strip()
        if name:
            self.user_name = name

    def extract_name(self, text):
        for pattern in self._NAME_PATTERNS:
            match = pattern.search(text)
            if not match:
                continue
            candidate = match.group(1).strip().rstrip("。.!！?？，,")
            if candidate and candidate not in self._QUESTION_WORDS:
                self.remember_name(candidate)
                return candidate
        return None

    def add_user(self, text):
        self._add("user", text)

    def add_ai(self, text):
        self._add("ai", text)

    def _add(self, role, text):
        self.history.append((role, text))
        if len(self.history) > self.MAX_HISTORY:
            self.history = self.history[-self.MAX_HISTORY:]
```

- [ ] **Step 5: 运行测试确认通过**

Run: `python -m unittest tests.test_memory -v`
Expected: PASS（6 个测试全部 OK）

- [ ] **Step 6: 提交**

```bash
git add chat/__init__.py chat/skills/__init__.py tests/__init__.py chat/memory.py tests/test_memory.py
git commit -m "feat: 添加会话记忆模块"
```

---

## Task 2: 回复模板模块

**Files:**
- Create: `chat/responses.py`
- Test: `tests/test_responses.py`

- [ ] **Step 1: 写失败的测试**

Create `tests/test_responses.py`:

```python
import unittest

from chat import responses


class TestResponses(unittest.TestCase):
    def test_pick_returns_member_of_group(self):
        self.assertIn(responses.pick("greeting"), responses.RESPONSES["greeting"])

    def test_pick_formats_named_template(self):
        result = responses.pick("greeting_named", name="小明")
        self.assertIn("小明", result)

    def test_all_groups_are_non_empty(self):
        for group, items in responses.RESPONSES.items():
            self.assertTrue(items, f"{group} 不能为空")


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: 运行测试确认失败**

Run: `python -m unittest tests.test_responses -v`
Expected: FAIL，报错 `ModuleNotFoundError: No module named 'chat.responses'`

- [ ] **Step 3: 写最小实现**

Create `chat/responses.py`:

```python
import random

RESPONSES = {
    "greeting": [
        "你好呀！",
        "嗨，很高兴见到你！",
        "你好，我是小呆，来聊聊天吧。",
    ],
    "greeting_named": [
        "{name}，你好呀！",
        "又见面啦，{name}。",
        "嗨 {name}，今天想聊点什么？",
    ],
    "thanks": [
        "不客气～",
        "不用谢！",
        "能帮上忙就好。",
    ],
    "farewell": [
        "再见啦，下次再聊！",
        "拜拜，祝你今天开心！",
    ],
    "fallback": [
        "这个我还真不太懂…你能换个说法或多讲一点吗？",
        "嗯…这个问题我暂时想不明白，能提示我一下吗？",
        "我有点没听明白，可以说得再简单些吗？",
    ],
    "fallback_named": [
        "{name}，这个我还真不太懂…你能换个说法吗？",
        "{name}，我有点没听明白，能再提示我一下吗？",
    ],
    "arithmetic_hint": [
        "这个算式我算不出来，能写简单点吗？比如 3+5。",
        "我只会基础四则运算哦，试试 12*3 这样？",
    ],
}


def pick(group, **kwargs):
    template = random.choice(RESPONSES[group])
    return template.format(**kwargs) if kwargs else template
```

- [ ] **Step 4: 运行测试确认通过**

Run: `python -m unittest tests.test_responses -v`
Expected: PASS（3 个测试全部 OK）

- [ ] **Step 5: 提交**

```bash
git add chat/responses.py tests/test_responses.py
git commit -m "feat: 添加回复模板模块"
```

---

## Task 3: 算术技能

**Files:**
- Create: `chat/skills/arithmetic.py`
- Test: `tests/test_arithmetic.py`

- [ ] **Step 1: 写失败的测试**

Create `tests/test_arithmetic.py`:

```python
import unittest

from chat import responses
from chat.memory import Memory
from chat.skills import arithmetic


class TestArithmeticEvaluate(unittest.TestCase):
    def test_addition(self):
        self.assertEqual(arithmetic.evaluate("3+5"), 8)

    def test_precedence_and_parentheses(self):
        self.assertEqual(arithmetic.evaluate("2*(3+4)"), 14)

    def test_decimal(self):
        self.assertEqual(arithmetic.evaluate("10/4"), 2.5)

    def test_division_by_zero(self):
        with self.assertRaises(ZeroDivisionError):
            arithmetic.evaluate("1/0")

    def test_invalid_expression(self):
        with self.assertRaises(arithmetic.ArithmeticError):
            arithmetic.evaluate("abc")


class TestArithmeticHandle(unittest.TestCase):
    def test_simple_expression(self):
        memory = Memory()
        self.assertEqual(arithmetic.handle("3+5", memory), "3 + 5 = 8")
        self.assertEqual(memory.last_number, 8)

    def test_result_shown_as_integer(self):
        memory = Memory()
        self.assertEqual(arithmetic.handle("4/2", memory), "4 / 2 = 2")

    def test_continuation_add(self):
        memory = Memory()
        arithmetic.handle("3+5", memory)
        self.assertEqual(arithmetic.handle("再加2", memory), "8 + 2 = 10")
        self.assertEqual(memory.last_number, 10)

    def test_continuation_multiply(self):
        memory = Memory()
        arithmetic.handle("2+2", memory)
        self.assertEqual(arithmetic.handle("再乘以3", memory), "4 * 3 = 12")

    def test_continuation_without_previous(self):
        memory = Memory()
        result = arithmetic.handle("再加2", memory)
        self.assertIn(result, responses.RESPONSES["arithmetic_hint"])

    def test_division_by_zero_in_handle(self):
        memory = Memory()
        self.assertEqual(arithmetic.handle("1/0", memory), "0 不能做除数哦")

    def test_invalid_returns_hint(self):
        memory = Memory()
        self.assertIn(arithmetic.handle("你好啊", memory), responses.RESPONSES["arithmetic_hint"])


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: 运行测试确认失败**

Run: `python -m unittest tests.test_arithmetic -v`
Expected: FAIL，报错 `ModuleNotFoundError: No module named 'chat.skills.arithmetic'`

- [ ] **Step 3: 写最小实现**

Create `chat/skills/arithmetic.py`:

```python
import re

from .. import responses


class ArithmeticError(ValueError):
    pass


_TOKEN_RE = re.compile(r"\s*(\d+\.?\d*|\.\d+|[+\-*/()])")
_CONT_RE = re.compile(r"再\s*(乘以|除以|加|减|乘|除)\s*(-?\d+(?:\.\d+)?)")
_OP_MAP = {"加": "+", "减": "-", "乘": "*", "乘以": "*", "除": "/", "除以": "/"}
_STRIP_WORDS = (
    "请", "帮我", "计算", "算一下", "算算",
    "等于多少", "等于几", "是多少", "等于", "=", "?", "？",
)


def _tokenize(expr):
    tokens = []
    index = 0
    expr = expr.strip()
    while index < len(expr):
        match = _TOKEN_RE.match(expr, index)
        if not match:
            raise ArithmeticError(f"无法识别的字符：{expr[index]}")
        tokens.append(match.group(1))
        index = match.end()
    if not tokens:
        raise ArithmeticError("空表达式")
    return tokens


class _Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def advance(self):
        token = self.peek()
        self.pos += 1
        return token

    def parse(self):
        value = self._expr()
        if self.pos != len(self.tokens):
            raise ArithmeticError("表达式无法完整解析")
        return value

    def _expr(self):
        value = self._term()
        while self.peek() in ("+", "-"):
            op = self.advance()
            rhs = self._term()
            value = value + rhs if op == "+" else value - rhs
        return value

    def _term(self):
        value = self._factor()
        while self.peek() in ("*", "/"):
            op = self.advance()
            rhs = self._factor()
            if op == "*":
                value = value * rhs
            else:
                if rhs == 0:
                    raise ZeroDivisionError("0 不能做除数哦")
                value = value / rhs
        return value

    def _factor(self):
        token = self.peek()
        if token is None:
            raise ArithmeticError("表达式不完整")
        if token == "(":
            self.advance()
            value = self._expr()
            if self.peek() != ")":
                raise ArithmeticError("括号不匹配")
            self.advance()
            return value
        if token in ("+", "-"):
            self.advance()
            value = self._factor()
            return value if token == "+" else -value
        self.advance()
        try:
            return float(token)
        except ValueError:
            raise ArithmeticError(f"无法解析：{token}")


def format_number(value):
    if float(value).is_integer():
        return str(int(value))
    return f"{value:g}"


def evaluate(expr):
    expr = expr.replace("×", "*").replace("÷", "/")
    return _Parser(_tokenize(expr)).parse()


def _display(expr):
    display = expr
    for op in ("*", "/", "+", "-"):
        display = display.replace(op, f" {op} ")
    return re.sub(r"\s+", " ", display).strip()


def _compute(base, op, num, base_text, num_text, memory):
    if op == "+":
        value = base + num
    elif op == "-":
        value = base - num
    elif op == "*":
        value = base * num
    else:
        if num == 0:
            return "0 不能做除数哦"
        value = base / num
    memory.last_number = value
    return f"{base_text} {op} {num_text} = {format_number(value)}"


def _strip_words(text):
    for word in _STRIP_WORDS:
        text = text.replace(word, "")
    return text.strip()


def handle(text, memory):
    cont = _CONT_RE.search(text)
    if cont and memory.last_number is not None:
        op = _OP_MAP[cont.group(1)]
        num = float(cont.group(2))
        return _compute(
            memory.last_number,
            op,
            num,
            format_number(memory.last_number),
            format_number(num),
            memory,
        )

    expr = _strip_words(text)
    try:
        value = evaluate(expr)
    except ZeroDivisionError:
        return "0 不能做除数哦"
    except ArithmeticError:
        return responses.pick("arithmetic_hint")
    memory.last_number = value
    return f"{_display(expr)} = {format_number(value)}"
```

- [ ] **Step 4: 运行测试确认通过**

Run: `python -m unittest tests.test_arithmetic -v`
Expected: PASS（12 个测试全部 OK）

- [ ] **Step 5: 提交**

```bash
git add chat/skills/arithmetic.py tests/test_arithmetic.py
git commit -m "feat: 添加算术技能（含连续计算）"
```

---

## Task 4: 常识技能

**Files:**
- Create: `chat/skills/knowledge.py`
- Test: `tests/test_knowledge.py`

- [ ] **Step 1: 写失败的测试**

Create `tests/test_knowledge.py`:

```python
import unittest

from chat.skills import knowledge


class TestKnowledge(unittest.TestCase):
    def test_is_a_true(self):
        self.assertTrue(knowledge.is_a("猫", "动物"))

    def test_is_a_through_parent(self):
        self.assertTrue(knowledge.is_a("苹果", "植物"))

    def test_is_a_false(self):
        self.assertFalse(knowledge.is_a("苹果", "动物"))

    def test_is_a_unknown(self):
        self.assertIsNone(knowledge.is_a("火星", "动物"))

    def test_yes_question(self):
        self.assertEqual(knowledge.handle("猫是动物吗"), "是的，猫是动物")

    def test_no_question_gives_real_category(self):
        self.assertEqual(knowledge.handle("苹果是动物吗"), "不是，苹果是水果")

    def test_parent_category_question(self):
        self.assertEqual(knowledge.handle("苹果是植物吗"), "是的，苹果是植物")

    def test_what_is(self):
        self.assertIn("恒星", knowledge.handle("什么是太阳"))

    def test_unknown_entity_returns_none(self):
        self.assertIsNone(knowledge.handle("火星是动物吗"))
        self.assertIsNone(knowledge.handle("什么是火星"))


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: 运行测试确认失败**

Run: `python -m unittest tests.test_knowledge -v`
Expected: FAIL，报错 `ModuleNotFoundError: No module named 'chat.skills.knowledge'`

- [ ] **Step 3: 写最小实现**

Create `chat/skills/knowledge.py`:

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
    "太阳": {"category": "天体", "desc": "离我们最近的恒星，白天发光发热"},
    "月亮": {"category": "天体", "desc": "地球的卫星，晚上挂在天上"},
    "地球": {"category": "天体", "desc": "我们生活的星球"},
}

CATEGORY_PARENT = {
    "水果": "植物",
}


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
    result = is_a(entity, target)
    if result is None:
        return None
    if result:
        return f"是的，{entity}是{target}"
    return f"不是，{entity}是{FACTS[entity]['category']}"
```

- [ ] **Step 4: 运行测试确认通过**

Run: `python -m unittest tests.test_knowledge -v`
Expected: PASS（9 个测试全部 OK）

- [ ] **Step 5: 提交**

```bash
git add chat/skills/knowledge.py tests/test_knowledge.py
git commit -m "feat: 添加常识技能（含类别继承）"
```

---

## Task 5: 闲聊与兜底技能

**Files:**
- Create: `chat/skills/chitchat.py`
- Create: `chat/skills/fallback.py`
- Test: `tests/test_chitchat.py`

- [ ] **Step 1: 写失败的测试**

Create `tests/test_chitchat.py`:

```python
import unittest

from chat import responses
from chat.memory import Memory
from chat.skills import chitchat, fallback


class TestChitchat(unittest.TestCase):
    def test_greeting_without_name(self):
        memory = Memory()
        self.assertIn(chitchat.handle("你好", memory), responses.RESPONSES["greeting"])

    def test_greeting_with_name(self):
        memory = Memory()
        memory.remember_name("小明")
        self.assertIn("小明", chitchat.handle("你好", memory))

    def test_thanks(self):
        memory = Memory()
        self.assertIn(chitchat.handle("谢谢你", memory), responses.RESPONSES["thanks"])

    def test_farewell(self):
        memory = Memory()
        self.assertIn(chitchat.handle("拜拜", memory), responses.RESPONSES["farewell"])

    def test_unknown_returns_none(self):
        memory = Memory()
        self.assertIsNone(chitchat.handle("今天股市怎么样", memory))


class TestFallback(unittest.TestCase):
    def test_fallback_without_name(self):
        memory = Memory()
        self.assertIn(fallback.handle("随便说点什么", memory), responses.RESPONSES["fallback"])

    def test_fallback_with_name(self):
        memory = Memory()
        memory.remember_name("小明")
        self.assertIn("小明", fallback.handle("随便说点什么", memory))


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: 运行测试确认失败**

Run: `python -m unittest tests.test_chitchat -v`
Expected: FAIL，报错 `ModuleNotFoundError: No module named 'chat.skills.chitchat'`

- [ ] **Step 3: 写最小实现**

Create `chat/skills/chitchat.py`:

```python
from .. import responses


GREETING_WORDS = ("你好", "您好", "hi", "hello", "嗨", "早上好", "晚上好", "哈喽")
THANKS_WORDS = ("谢谢", "多谢", "感谢", "thanks")
FAREWELL_WORDS = ("再见", "拜拜", "bye", "晚安")


def handle(text, memory):
    lowered = text.lower()
    if any(word in lowered for word in GREETING_WORDS):
        if memory.user_name:
            return responses.pick("greeting_named", name=memory.user_name)
        return responses.pick("greeting")
    if any(word in lowered for word in THANKS_WORDS):
        return responses.pick("thanks")
    if any(word in lowered for word in FAREWELL_WORDS):
        return responses.pick("farewell")
    return None
```

Create `chat/skills/fallback.py`:

```python
from .. import responses


def handle(text, memory):
    if memory.user_name:
        return responses.pick("fallback_named", name=memory.user_name)
    return responses.pick("fallback")
```

- [ ] **Step 4: 运行测试确认通过**

Run: `python -m unittest tests.test_chitchat -v`
Expected: PASS（7 个测试全部 OK）

- [ ] **Step 5: 提交**

```bash
git add chat/skills/chitchat.py chat/skills/fallback.py tests/test_chitchat.py
git commit -m "feat: 添加闲聊与兜底技能"
```

---

## Task 6: 意图路由

**Files:**
- Create: `chat/router.py`
- Test: `tests/test_router.py`

- [ ] **Step 1: 写失败的测试**

Create `tests/test_router.py`:

```python
import unittest

from chat.memory import Memory
from chat.router import classify


class TestRouter(unittest.TestCase):
    def setUp(self):
        self.memory = Memory()

    def test_exit(self):
        self.assertEqual(classify("退出", self.memory), "exit")
        self.assertEqual(classify("再见", self.memory), "exit")

    def test_arithmetic_expression(self):
        self.assertEqual(classify("3+5", self.memory), "arithmetic")

    def test_arithmetic_continuation(self):
        self.assertEqual(classify("再加2", self.memory), "arithmetic")

    def test_knowledge_yes_no(self):
        self.assertEqual(classify("猫是动物吗", self.memory), "knowledge")

    def test_knowledge_what_is(self):
        self.assertEqual(classify("什么是太阳", self.memory), "knowledge")

    def test_name_intro(self):
        self.assertEqual(classify("我叫小明", self.memory), "name_intro")

    def test_name_question(self):
        self.assertEqual(classify("我叫什么", self.memory), "name_memory")
        self.assertEqual(classify("我是谁", self.memory), "name_memory")

    def test_chitchat(self):
        self.assertEqual(classify("你好", self.memory), "chitchat")
        self.assertEqual(classify("谢谢", self.memory), "chitchat")

    def test_fallback(self):
        self.assertEqual(classify("宇宙的终极答案是什么", self.memory), "fallback")


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: 运行测试确认失败**

Run: `python -m unittest tests.test_router -v`
Expected: FAIL，报错 `ModuleNotFoundError: No module named 'chat.router'`

- [ ] **Step 3: 写最小实现**

Create `chat/router.py`:

```python
import re


EXIT_WORDS = {"退出", "exit", "quit", "再见", "拜拜", "bye"}

_CONT_RE = re.compile(r"再\s*(?:乘以|除以|加|减|乘|除)\s*-?\d")
_DIGIT_RE = re.compile(r"\d")
_OPERATOR_RE = re.compile(r"[+\-*/×÷]")
_KNOWLEDGE_QUESTION_RE = re.compile(r"(?:是|属于).+(?:吗|嘛)[?？]?$")
_NAME_QUESTION_RE = re.compile(r"我叫什么|我的名字|我是谁|你叫什么|你是谁|记得我")
_NAME_INTRO_RE = re.compile(r"我(?:的名字)?叫\s*\S+|我的名字是\s*\S+|我是\s*\S+")
_CHITCHAT_WORDS = (
    "你好", "您好", "hi", "hello", "嗨", "早上好", "晚上好", "哈喽",
    "谢谢", "多谢", "感谢", "thanks", "拜拜", "bye", "晚安",
)


def _is_arithmetic(text):
    if _CONT_RE.search(text):
        return True
    if _DIGIT_RE.search(text) and _OPERATOR_RE.search(text):
        return True
    if ("计算" in text or "等于几" in text or "等于多少" in text) and _DIGIT_RE.search(text):
        return True
    return False


def _is_knowledge(text):
    if re.match(r"^(?:什么是|啥是)", text):
        return True
    if "是不是" in text:
        return True
    if _KNOWLEDGE_QUESTION_RE.search(text) and "吗" in text:
        return True
    if "属于" in text:
        return True
    return False


def _is_name_question(text):
    return bool(_NAME_QUESTION_RE.search(text))


def _is_name_intro(text):
    return bool(_NAME_INTRO_RE.search(text))


def _is_chitchat(text):
    lowered = text.lower()
    return any(word in lowered for word in _CHITCHAT_WORDS)


def classify(text, memory=None):
    text = text.strip()
    lowered = text.lower()
    if lowered in EXIT_WORDS:
        return "exit"
    if _is_arithmetic(text):
        return "arithmetic"
    if _is_knowledge(text):
        return "knowledge"
    if _is_name_question(text):
        return "name_memory"
    if _is_name_intro(text):
        return "name_intro"
    if _is_chitchat(text):
        return "chitchat"
    return "fallback"
```

- [ ] **Step 4: 运行测试确认通过**

Run: `python -m unittest tests.test_router -v`
Expected: PASS（9 个测试全部 OK）

- [ ] **Step 5: 提交**

```bash
git add chat/router.py tests/test_router.py
git commit -m "feat: 添加意图路由"
```

---

## Task 7: Bot 编排层

**Files:**
- Create: `chat/bot.py`
- Test: `tests/test_bot.py`

- [ ] **Step 1: 写失败的测试**

Create `tests/test_bot.py`:

```python
import unittest

from chat import responses
from chat.bot import Bot


class TestBot(unittest.TestCase):
    def test_empty_input(self):
        bot = Bot()
        self.assertEqual(bot.respond("   "), "")

    def test_name_intro_and_recall(self):
        bot = Bot()
        self.assertIn("小明", bot.respond("我叫小明"))
        self.assertIn("小明", bot.respond("我叫什么"))

    def test_arithmetic_flow(self):
        bot = Bot()
        self.assertEqual(bot.respond("3+5"), "3 + 5 = 8")
        self.assertEqual(bot.respond("再加2"), "8 + 2 = 10")

    def test_knowledge_flow(self):
        bot = Bot()
        self.assertEqual(bot.respond("猫是动物吗"), "是的，猫是动物")

    def test_unknown_entity_falls_back(self):
        bot = Bot()
        self.assertIn(bot.respond("火星是动物吗"), responses.RESPONSES["fallback"])

    def test_nonsense_falls_back(self):
        bot = Bot()
        self.assertIn(bot.respond("宇宙的终极答案是什么"), responses.RESPONSES["fallback"])

    def test_exit_farewell(self):
        bot = Bot()
        self.assertIn(bot.respond("再见"), responses.RESPONSES["farewell"])

    def test_history_records_turn(self):
        bot = Bot()
        bot.respond("你好")
        self.assertEqual(bot.memory.history[-2][0], "user")
        self.assertEqual(bot.memory.history[-1][0], "ai")


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: 运行测试确认失败**

Run: `python -m unittest tests.test_bot -v`
Expected: FAIL，报错 `ModuleNotFoundError: No module named 'chat.bot'`

- [ ] **Step 3: 写最小实现**

Create `chat/bot.py`:

```python
from . import responses
from .memory import Memory
from .router import classify
from .skills import arithmetic, chitchat, fallback, knowledge

_FULLWIDTH = str.maketrans(
    "０１２３４５６７８９＋－＊／（）？",
    "0123456789+-*/()?",
)


class Bot:
    def __init__(self, memory=None):
        self.memory = memory or Memory()

    def normalize(self, text):
        text = text.translate(_FULLWIDTH)
        text = text.replace("×", "*").replace("÷", "/").replace("—", "-")
        return text.strip()

    def respond(self, user_text):
        normalized = self.normalize(user_text)
        if not normalized:
            return ""
        normalized = normalized[:500]
        self.memory.add_user(normalized)
        self.memory.extract_name(normalized)
        intent = classify(normalized, self.memory)
        try:
            reply = self._dispatch(intent, normalized)
        except Exception:
            reply = None
        if not reply:
            reply = fallback.handle(normalized, self.memory)
        self.memory.add_ai(reply)
        return reply

    def _dispatch(self, intent, text):
        if intent == "arithmetic":
            return arithmetic.handle(text, self.memory)
        if intent == "knowledge":
            return knowledge.handle(text)
        if intent == "name_memory":
            return self._handle_name_question(text)
        if intent == "name_intro":
            return self._handle_name_intro()
        if intent == "chitchat":
            return chitchat.handle(text, self.memory)
        if intent == "exit":
            return responses.pick("farewell")
        return fallback.handle(text, self.memory)

    def _handle_name_question(self, text):
        if any(word in text for word in ("你叫什么", "你是谁", "你的名字")):
            return "我叫小呆，一个只会简单聊天的本地小机器人。"
        if self.memory.user_name:
            return f"你叫{self.memory.user_name}呀。"
        return "你还没告诉我你叫什么呢，可以说“我叫小明”。"

    def _handle_name_intro(self):
        if self.memory.user_name:
            return f"你好呀，{self.memory.user_name}，记住你啦！"
        return responses.pick("greeting")
```

- [ ] **Step 4: 运行测试确认通过**

Run: `python -m unittest tests.test_bot -v`
Expected: PASS（8 个测试全部 OK）

- [ ] **Step 5: 提交**

```bash
git add chat/bot.py tests/test_bot.py
git commit -m "feat: 添加 Bot 编排层"
```

---

## Task 8: 命令行入口与 README

**Files:**
- Create: `main.py`
- Create: `README.md`

- [ ] **Step 1: 写入口**

Create `main.py`:

```python
from chat.bot import Bot
from chat.router import EXIT_WORDS


def main():
    bot = Bot()
    print("小呆：你好，我是小呆，一个会简单聊天的小机器人。输入“退出”结束。")
    while True:
        try:
            raw = input("你> ")
        except (EOFError, KeyboardInterrupt):
            print("\n小呆：再见啦，下次再聊！")
            break
        text = raw.strip()
        if not text:
            continue
        if text.lower() in EXIT_WORDS:
            print("小呆：再见啦，下次再聊！")
            break
        reply = bot.respond(text)
        if reply:
            print(f"小呆：{reply}")


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: 写 README**

Create `README.md`:

```markdown
# 小呆 · 命令行聊天 AI

一个用 Python 标准库写的本地命令行聊天机器人。它不太聪明，但会简单思考：
会记住你的称呼、能做四则运算和连续计算、能判断一点小常识，不会的就老实承认。

## 运行

无需安装任何依赖：

```bash
python main.py
```

输入 `退出`（或 `exit`、`quit`、`再见`）即可结束，也可以用 Ctrl+C。

## 能力示例

```
你> 我叫小明
小呆：你好呀，小明，记住你啦！

你> 3+5
小呆：3 + 5 = 8

你> 再加2
小呆：8 + 2 = 10

你> 我叫什么
小呆：你叫小明呀。

你> 猫是动物吗
小呆：是的，猫是动物

你> 苹果是动物吗
小呆：不是，苹果是水果

你> 宇宙的终极答案是什么
小呆：这个我还真不太懂…你能换个说法或多讲一点吗？
```

## 测试

```bash
python -m unittest discover -s tests -t . -v
```

## 结构

- `main.py`：命令行入口
- `chat/bot.py`：编排 归一化 → 记忆 → 路由 → 技能 → 回复
- `chat/memory.py`：会话记忆与名字提取
- `chat/router.py`：意图识别
- `chat/responses.py`：回复模板
- `chat/skills/`：算术、常识、闲聊、兜底四个技能
```

- [ ] **Step 3: 手工冒烟测试**

Run:

```bash
printf '我叫小明\n3+5\n再加2\n我叫什么\n猫是动物吗\n苹果是动物吗\n火星是动物吗\n退出\n' | python main.py
```

Expected: 输出包含 `你好呀，小明`、`3 + 5 = 8`、`8 + 2 = 10`、`你叫小明呀`、`是的，猫是动物`、`不是，苹果是水果`，对“火星是动物吗”给出兜底回复，最后打印再见。

- [ ] **Step 4: 提交**

```bash
git add main.py README.md
git commit -m "feat: 添加命令行入口与说明文档"
```

---

## Task 9: 全量验证

**Files:**
- 无新增文件

- [ ] **Step 1: 运行全部单元测试**

Run: `python -m unittest discover -s tests -t . -v`
Expected: PASS，所有测试（约 54 个）全绿，无 FAIL、无 ERROR。

- [ ] **Step 2: 验证无第三方依赖**

Run: `grep -rn "^import \|^from " chat main.py`
Expected: 只出现 `re`、`random`、`unittest` 及本项目模块，不出现任何第三方包。

- [ ] **Step 3: 确认工作区干净**

Run: `git status`
Expected: `nothing to commit, working tree clean`（或仅有预期外的临时文件，需要清理）。

- [ ] **Step 4: 最终提交（如有遗漏文件）**

```bash
git add -A
git commit -m "chore: 完成命令行聊天 AI 初版"
```

---

## 自检结论

- 规格覆盖：记忆（Task 1）、回复模板（Task 2）、算术与连续计算（Task 3）、常识与继承（Task 4）、闲聊与兜底（Task 5）、路由（Task 6）、编排与错误兜底（Task 7）、CLI 与退出（Task 8）、测试与依赖验证（Task 9）均已覆盖。
- 类型/命名一致性：各模块统一使用 `handle(text, memory)`（knowledge 为 `handle(text)`）；`Bot.respond`、`Memory.extract_name`、`responses.pick` 在各任务中签名一致。
- 无占位符：所有实现步骤均给出完整可运行代码。
