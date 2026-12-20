import os
from autocorrect import Autocorrector
from inverted_index import InvertedIndex
from text_utils import stem, tokenize
from trie import Trie


class SearchEngine:
    def __init__(self, docs_dir):
        self.index = InvertedIndex()
        self.trie = Trie()
        names = sorted(
            n
            for n in os.listdir(docs_dir)
            if not n.startswith(".")
            and os.path.isfile(os.path.join(docs_dir, n))
            and (n.lower().endswith(".txt") or "." not in n)
        )
        if not names:
            raise FileNotFoundError(f"No documents found in {docs_dir!r}")
        for name in names:
            with open(os.path.join(docs_dir, name), encoding="utf-8", errors="replace") as f:
                self.index.add_document(name, f.read())
        for word, freq in self.index.vocab.items():
            self.trie.insert(word, freq)
        self.corrector = Autocorrector(self.index.vocab, self.index.known)

    def search(self, query, limit=10):
        return self.index.search(query, limit)

    def autocomplete(self, prefix, limit=5):
        return self.trie.complete(prefix.lower(), limit)

    def did_you_mean(self, query):
        return self.corrector.correct_query(query)

    def correct(self, word):
        return self.corrector.correct_word(word.lower())

    def related(self, results, query, limit=5):
        if not results:
            return []
        exclude = {stem(t) for t in tokenize(query)}
        return self.index.related_terms(results[0].doc.doc_id, exclude, limit)
