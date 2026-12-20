# DSA Final Project – Interactive Search Engine

A desktop search engine (Python + Tkinter) over the shared `dataset/docs/` collection
(30 documents). Everything is implemented from scratch: no search, spell-check or
NLP libraries. Only the Python standard library is used (`os`, `math`, `time`,
`argparse`, `tkinter`).

## Features
- **Live autocomplete** – suggestions appear under the search bar as you type the current word.
- **Autocorrect** – misspelled words trigger a clickable **"Did you mean: …?"** prompt
  (if a query has no results, the corrected query is searched automatically).
- **Homepage** with popular searches and topic shortcuts, and **related searches** under results.
- **Ranked results** for single-word and multi-word queries, with highlighted snippets.
  Click a result title to read the full document right inside the same window (centered bold header, "Back to results" button).

## How to run
1. Install Python 3.8+ (Tkinter ships with the standard Windows/macOS installers;
   on Debian/Ubuntu run `sudo apt install python3-tk`).
2. Put the shared dataset in `dataset/docs/` (so the files are `dataset/docs/doc01_....txt` …).
3. Start the app:
   ```
   python main.py
   ```
   Optional: `python main.py path/to/docs` or terminal mode: `python main.py --query "cache memory"`.

GUI keys: type to see suggestions · **↓** move into the list · **Enter**/click choose one ·
**Tab** takes the first suggestion · **Esc** closes the list · **Enter** in the bar searches.

## Run the tests
```
python run_tests.py
```
Checks the engine against `dataset/STANDARD_TEST_CASES.md` (5 search queries, 4 autocomplete
prefixes, 7 typos) and prints PASS/FAIL for each.

## Data structures and algorithms
| Feature | Data structure / algorithm | File |
|---|---|---|
| Indexing | Inverted index (hash table: term → doc → positions) | `inverted_index.py` |
| Ranking | TF-IDF + title boost + phrase bonus + coverage factor | `inverted_index.py` |
| Top-k results | Binary min-heap (size-k) | `heap.py` |
| Autocomplete | Trie, completions ranked by word frequency | `trie.py` |
| Autocorrect | Levenshtein edit distance (dynamic programming) + BK-tree | `edit_distance.py`, `autocorrect.py` |
| Tokenizing | Hand-written tokenizer, stop words, light plural stemmer | `text_utils.py` |

## Project layout
```
main.py            entry point (GUI or --query)
gui.py             Tkinter interface (purple gradient header, homepage, result cards, favicon)
assets/            logo files, favicon.ico and icon_*.png
engine.py          loads docs, connects index + trie + autocorrect
inverted_index.py  inverted index and ranking
trie.py            autocomplete
edit_distance.py   Levenshtein + BK-tree
autocorrect.py     "Did you mean?" logic
heap.py            min-heap and top-k
text_utils.py      tokenizer, stop words, stemmer
run_tests.py       standard test cases
dataset/docs/      the shared dataset (do not modify)
```
