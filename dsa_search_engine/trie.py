from heap import top_k

class TrieNode:
    __slots__ = ("children", "freq")

    def __init__(self):
        self.children = {}
        self.freq = 0          

class Trie:
    def __init__(self):
        self.root = TrieNode()
        self.size = 0

    def insert(self, word, freq=1):
        node = self.root
        for ch in word:
            nxt = node.children.get(ch)
            if nxt is None:
                nxt = node.children[ch] = TrieNode()
            node = nxt
        if node.freq == 0:
            self.size += 1
        node.freq += freq

    def _find(self, prefix):
        node = self.root
        for ch in prefix:
            node = node.children.get(ch)
            if node is None:
                return None
        return node

    def contains(self, word):
        node = self._find(word)
        return node is not None and node.freq > 0

    def complete(self, prefix, limit=5):
        node = self._find(prefix)
        if node is None:
            return []
        found = []
        stack = [(node, prefix)]
        while stack:
            current, word = stack.pop()
            if current.freq > 0:
                found.append((word, current.freq))
            for ch, child in current.children.items():
                stack.append((child, word + ch))

        def better(a, b):
            return a[1] > b[1] or (a[1] == b[1] and a[0] < b[0])

        return [w for w, _ in top_k(found, limit, better)]
