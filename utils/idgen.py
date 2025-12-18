from itertools import count


def id_generator(start: int = 1):
    """Simple incremental id generator closure.

    Note: stateful generator is module-local but will be used via factory in code to avoid globals.
    """
    c = count(start)

    def gen():
        return next(c)

    return gen
