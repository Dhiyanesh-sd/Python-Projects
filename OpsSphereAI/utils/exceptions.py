class BusinessError(Exception):
    pass

def check(ok, message):
    if not ok:
        raise BusinessError(message)
