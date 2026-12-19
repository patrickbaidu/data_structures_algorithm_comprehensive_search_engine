def levenshtein(a, b):
    if a == b:
        return 0
    if len(a) < len(b):
        a, b = b, a
    if not b:
        return len(a)
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1,                 
                           cur[j - 1] + 1,              
                           prev[j - 1] + (ca != cb)))   
        prev = cur
    return prev[-1]


class BKTree:
    def __init__(self, dist=levenshtein):
        self.dist = dist
        self.root = None            # node = [word, {distance: child_node}]

    def add(self, word):
        if self.root is None:
            self.root = [word, {}]
            return
        node = self.root
        while True:
            d = self.dist(word, node[0])
            if d == 0:
                return
            child = node[1].get(d)
            if child is None:
                node[1][d] = [word, {}]
                return
            node = child

    def search(self, word, max_dist):
        out = []
        if self.root is None:
            return out
        stack = [self.root]
        while stack:
            node = stack.pop()
            d = self.dist(word, node[0])
            if d <= max_dist:
                out.append((node[0], d))
            for k, child in node[1].items():
                if d - max_dist <= k <= d + max_dist:
                    stack.append(child)
        return out
