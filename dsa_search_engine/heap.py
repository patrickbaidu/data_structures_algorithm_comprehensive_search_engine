"""Binary min-heap and a top-k helper (used for ranking and autocomplete)."""


class MinHeap:
    """Array-backed binary heap. `less(a, b)` is True if a belongs nearer the root."""

    def __init__(self, less):
        self._a = []
        self._less = less

    def __len__(self):
        return len(self._a)

    def peek(self):
        return self._a[0]

    def push(self, item):
        a = self._a
        a.append(item)
        i = len(a) - 1
        while i > 0:                       # sift up
            parent = (i - 1) // 2
            if self._less(a[i], a[parent]):
                a[i], a[parent] = a[parent], a[i]
                i = parent
            else:
                break

    def pop(self):
        a = self._a
        top = a[0]
        last = a.pop()
        if a:
            a[0] = last
            i, n = 0, len(a)
            while True:                    # sift down
                left, right, smallest = 2 * i + 1, 2 * i + 2, i
                if left < n and self._less(a[left], a[smallest]):
                    smallest = left
                if right < n and self._less(a[right], a[smallest]):
                    smallest = right
                if smallest == i:
                    break
                a[i], a[smallest] = a[smallest], a[i]
                i = smallest
        return top


def top_k(items, k, better):
    """Best `k` items, best first. `better(a, b)` is True if a outranks b.

    Keeps a size-k heap whose root is the *worst* kept item, so choosing the
    top k of n items costs O(n log k) instead of sorting everything.
    """
    heap = MinHeap(lambda a, b: better(b, a))
    for item in items:
        if len(heap) < k:
            heap.push(item)
        elif better(item, heap.peek()):
            heap.pop()
            heap.push(item)
    result = []
    while len(heap):
        result.append(heap.pop())
    result.reverse()
    return result
