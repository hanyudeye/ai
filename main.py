from chat.bot import Bot
from chat.router import is_exit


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
        if is_exit(text):
            print("小呆：再见啦，下次再聊！")
            break
        reply = bot.respond(text)
        if reply:
            print(f"小呆：{reply}")


if __name__ == "__main__":
    main()
