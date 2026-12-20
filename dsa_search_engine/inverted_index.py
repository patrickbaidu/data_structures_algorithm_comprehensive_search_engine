import math
from heap import top_k
from text_utils import stopwords, stem, tokenize

title_boost = 1.5
phrase_boost = 2.0
coverage_power = 2


class Document:
    def __init__(self, doc_id, filename, text):
        self.doc_id = doc_id
        self.filename = filename
        self.text = text
        self.title_stems = set()


class Result:
    def __init__(self, doc, score, snippet, stems):
        self.doc, self.score, self.snippet, self.stems = doc, score, snippet, stems


def _title_stems(filename, text):
    name = filename.rsplit(".", 1)[0]
    parts = name.split("_")
    if parts and parts[0].startswith("doc") and parts[0][3:].isdigit():
        parts = parts[1:]
    first_line = text.split("\n", 1)[0]
    words = tokenize(" ".join(parts)) + tokenize(first_line)
    return {stem(w) for w in words if w not in stopwords}


class InvertedIndex:
    def __init__(self):
        self.docs = []
        self.postings = {}
        self.vocab = {}
        self.known = set()
        self.surface = {}

    def add_document(self, filename, text):
        doc = Document(len(self.docs), filename, text)
        doc.title_stems = _title_stems(filename, text)
        self.docs.append(doc)
        for pos, tok in enumerate(tokenize(text)):
            self.known.add(tok)
            if tok in stopwords or len(tok) < 2:
                continue
            self.vocab[tok] = self.vocab.get(tok, 0) + 1
            root_form = stem(tok)
            current = self.surface.get(root_form)
            if current is None or self.vocab[tok] > self.vocab[current]:
                self.surface[root_form] = tok
            by_doc = self.postings.setdefault(root_form, {})
            by_doc.setdefault(doc.doc_id, []).append(pos)
        return doc

    def search(self, query, limit=10):
        terms = []
        for i, tok in enumerate(tokenize(query)):
            if tok not in stopwords and len(tok) >= 2:
                terms.append((i, stem(tok)))
        if not terms:
            return []
        unique = []
        for _, s in terms:
            if s not in unique:
                unique.append(s)

        n_docs = len(self.docs)
        scores, matched, idf = {}, {}, {}
        for s in unique:
            plist = self.postings.get(s)
            if not plist:
                continue
            idf[s] = math.log(1 + n_docs / len(plist))
            for d, positions in plist.items():
                w = (1 + math.log(len(positions))) * idf[s]
                if s in self.docs[d].title_stems:
                    w += title_boost * idf[s]
                scores[d] = scores.get(d, 0.0) + w
                matched[d] = matched.get(d, 0) + 1

        for (i1, s1), (i2, s2) in zip(terms, terms[1:]):
            if i2 != i1 + 1 or s1 == s2 or s1 not in idf or s2 not in idf:
                continue
            p2 = self.postings[s2]
            for d, pos1 in self.postings[s1].items():
                if d in p2:
                    after = set(p2[d])
                    c = sum(1 for p in pos1 if p + 1 in after)
                    if c:
                        scores[d] += phrase_boost * (1 + math.log(c)) * (idf[s1] + idf[s2]) / 2

        total = len(unique)
        for d in scores:
            scores[d] *= (matched[d] / total) ** coverage_power

        def better(a, b):
            return a[1] > b[1] or (a[1] == b[1] and a[0] < b[0])

        best = top_k(list(scores.items()), limit, better)
        stems = set(unique)
        return [
            Result(self.docs[d], sc, self._snippet(self.docs[d], stems), stems) for d, sc in best
        ]

    def related_terms(self, doc_id, exclude, limit=5):
        n_docs = len(self.docs)
        candidates = []
        for root_form, by_doc in self.postings.items():
            if root_form in exclude or doc_id not in by_doc or len(root_form) < 4:
                continue
            weight = len(by_doc[doc_id]) * math.log(1 + n_docs / len(by_doc))
            candidates.append((root_form, weight))

        def better(a, b):
            return a[1] > b[1] or (a[1] == b[1] and a[0] < b[0])

        return [self.surface[r] for r, _ in top_k(candidates, limit, better)]

    @staticmethod
    def _snippet(doc, stems):
        text = doc.text.replace("\n", " ")
        low = text.lower()
        body_start = doc.text.find("\n") + 1 if "\n" in doc.text else 0
        first = -1
        for s in stems:
            i = low.find(s, body_start)
            if i != -1 and (first == -1 or i < first):
                first = i
        if first == -1:
            for s in stems:
                i = low.find(s)
                if i != -1 and (first == -1 or i < first):
                    first = i
        if first == -1:
            first = body_start
        start = max(0, first - 60)
        end = min(len(text), first + 160)
        while start > 0 and text[start - 1] != " ":
            start -= 1
        while end < len(text) and text[end] != " ":
            end += 1
        return (
            ("… " if start > 0 else "")
            + text[start:end].strip()
            + (" …" if end < len(text) else "")
        )
