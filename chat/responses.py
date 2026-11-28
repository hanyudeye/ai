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
