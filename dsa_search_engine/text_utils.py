stopwords = frozenset("""a an are as at be by can for from has have if in into is it its of on
    such that the their then there these this to use used using when which
    while with without so than also each every both do does more most other
    where what who how""".split())


def tokenize(text):
    tokens = []
    current = []
    for ch in text.lower():
        if ch.isalnum() and ch.isascii():
            current.append(ch)
        elif current:
            tokens.append("".join(current))
            current = []
    if current:
        tokens.append("".join(current))
    return tokens


def stem(word):
    if len(word) > 4 and word.endswith("ies"):
        return word[:-3] + "y"
    if len(word) > 4 and word.endswith("xes"):
        return word[:-2]
    if len(word) > 3 and word.endswith("s") and not word.endswith(("ss", "us", "is")):
        return word[:-1]
    return word
