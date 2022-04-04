instances = {}
def singleton(cls):
    def getinstance(*args, **kwargs):
        key = cls, args, tuple(kwargs.items())
        if key not in instances:
            instances[key] = cls(*args, **kwargs)
        return instances[key]
    return getinstance
