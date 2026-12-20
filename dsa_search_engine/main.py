import argparse
import os
import sys
from engine import SearchEngine

here = os.path.dirname(os.path.abspath(__file__))


def main():
    ap = argparse.ArgumentParser(description="Interactive search engine")
    ap.add_argument(
        "docs",
        nargs="?",
        default=os.path.join(here, "dataset", "docs"),
        help="folder with .txt documents (default: dataset/docs)",
    )
    ap.add_argument("--query", help="run one query in the terminal instead of opening the GUI")
    args = ap.parse_args()

    if not os.path.isdir(args.docs):
        sys.exit(
            f"Folder not found: {args.docs}\nPut the shared dataset in dataset/docs/ or pass its path."
        )
    engine = SearchEngine(args.docs)

    if args.query:
        fix = engine.did_you_mean(args.query)
        if fix:
            print(f'Did you mean: "{fix}"?')
        results = engine.search(args.query) or (engine.search(fix) if fix else [])
        for i, r in enumerate(results, 1):
            name = (
                r.doc.filename[:-4] if r.doc.filename.lower().endswith(".txt") else r.doc.filename
            )
            print(f"{i:>2}. {name}  (score {r.score:.2f})\n    {r.snippet}")
        if not results:
            print("No results.")
        else:
            print("Related:", ", ".join(engine.related(results, args.query)))
        return

    import tkinter as tk
    from gui import SearchApp

    root = tk.Tk()
    SearchApp(root, engine)
    root.mainloop()


if __name__ == "__main__":
    main()
