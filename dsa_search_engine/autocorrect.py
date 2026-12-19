from edit_distance import BKTree, levenshtein
from text_utils import tokenize

class Autocorrector:
    def __init__(self, vocab_freq, known_words):
        self.vocab = vocab_freq          # word -> frequency in the corpus
        self.known = known_words         # every word seen (incl. stop words)
        self.tree = BKTree(levenshtein)
        for w in sorted(vocab_freq):
            self.tree.add(w)

    @staticmethod
    def max_distance(word):
        n = len(word)
        if n <= 2:
            return 0
        return 1 if n <= 4 else 2

    def correct_word(self, word):
        if word in self.known or word.isdigit():
            return None
        limit = self.max_distance(word)
        best = None                       # (distance, -freq, word)
        for cand, d in self.tree.search(word, limit):
            key = (d, -self.vocab[cand], cand)
            if best is None or key < best:
                best = key
        return best[2] if best else None

    def correct_query(self, query):
        changed = False
        out = []
        for tok in tokenize(query):
            fixed = self.correct_word(tok)
            if fixed is not None:
                changed = True
                out.append(fixed)
            else:
                out.append(tok)
        return " ".join(out) if changed else None
