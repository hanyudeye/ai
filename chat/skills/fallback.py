from .. import responses


def handle(text, memory):
    if memory.user_name:
        return responses.pick("fallback_named", name=memory.user_name)
    return responses.pick("fallback")
