import re

from .. import responses


class ArithmeticError(ValueError):
    pass


_TOKEN_RE = re.compile(r"\s*(\d+\.?\d*|\.\d+|[+\-*/()])")
_CONT_RE = re.compile(r"再\s*(乘以|除以|加|减|乘|除)\s*(-?\d+(?:\.\d+)?)")
_OP_MAP = {"加": "+", "减": "-", "乘": "*", "乘以": "*", "除": "/", "除以": "/"}
_DIVIDE_BY_ZERO = "0 不能做除数哦"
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
                    raise ZeroDivisionError(_DIVIDE_BY_ZERO)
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
    value = float(value)
    if value.is_integer():
        return str(int(value))
    text = f"{value:.15f}".rstrip("0").rstrip(".")
    if text in ("", "-0"):
        text = "0"
    return text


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
            return _DIVIDE_BY_ZERO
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
        return _DIVIDE_BY_ZERO
    except ArithmeticError:
        return responses.pick("arithmetic_hint")
    memory.last_number = value
    return f"{_display(expr)} = {format_number(value)}"
