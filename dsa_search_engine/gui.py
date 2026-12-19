import time
import tkinter as tk
from tkinter import ttk

from text_utils import stem, tokenize

BLUE = "#1a5fb4"


class SearchApp:
    MAX_SUGGESTIONS = 6
    RESULT_LIMIT = 30   # up to all 30 documents can be listed

    def __init__(self, root, engine):
        self.root, self.engine = root, engine
        self._suppress = False
        self._dropdown_visible = False

        root.title("All About Data Structures and Algorithms")
        root.geometry("860x660")
        root.minsize(620, 420)

        header = ttk.Frame(root, padding=(14, 12, 14, 2))
        header.pack(fill="x")
        ttk.Label(header, text="All About Data Structures and Algorithms", font=("TkDefaultFont", 18, "bold")).pack(anchor="w")
        ttk.Label(header, foreground="#666",
                  text=f"{len(engine.index.docs)} documents · {len(engine.index.vocab)} unique words indexed"
                  ).pack(anchor="w")

        bar = ttk.Frame(root, padding=(14, 8, 14, 0))
        bar.pack(fill="x")
        self.var = tk.StringVar()
        self.entry = ttk.Entry(bar, textvariable=self.var, font=("TkDefaultFont", 13))
        self.entry.pack(side="left", fill="x", expand=True, ipady=3)
        ttk.Button(bar, text="Search", command=self.do_search).pack(side="left", padx=(8, 0))

        self.dym = tk.Label(root, text="", anchor="w", padx=14, font=("TkDefaultFont", 11))
        self.dym.pack(fill="x", pady=(6, 0))
        self.status = ttk.Label(root, text="Type a Query and press Enter.", foreground="#666", padding=(14, 0))
        self.status.pack(fill="x")

        frame = ttk.Frame(root, padding=(14, 6, 14, 14))
        frame.pack(fill="both", expand=True)
        self.text = tk.Text(frame, wrap="word", state="disabled", relief="flat", padx=8, pady=8,
                            font=("TkDefaultFont", 11), cursor="arrow")
        scroll = ttk.Scrollbar(frame, command=self.text.yview)
        self.text.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.text.pack(side="left", fill="both", expand=True)
        self._configure_tags(self.text)

        self.listbox = tk.Listbox(root, activestyle="none", exportselection=False,
                                  font=("TkDefaultFont", 12), borderwidth=1, relief="solid")

        self.var.trace_add("write", self.on_change)
        self.entry.bind("<Return>", lambda e: self.do_search())
        self.entry.bind("<Down>", self.focus_dropdown)
        self.entry.bind("<Tab>", self.tab_complete)
        self.entry.bind("<Escape>", lambda e: self.hide_dropdown())
        self.listbox.bind("<Return>", self.accept_selected)
        self.listbox.bind("<ButtonRelease-1>", self.accept_selected)
        self.listbox.bind("<Escape>", self.back_to_entry)
        self.listbox.bind("<Up>", self.listbox_up)
        self.text.bind("<Button-1>", lambda e: self.hide_dropdown(), add="+")
        self.entry.focus_set()

    @staticmethod
    def _display_name(filename):
        """File name without the .txt extension."""
        return filename[:-4] if filename.lower().endswith(".txt") else filename

    @staticmethod
    def _configure_tags(widget):
        widget.tag_configure("title", font=("TkDefaultFont", 13, "bold"), foreground=BLUE)
        widget.tag_configure("meta", foreground="#777", font=("TkDefaultFont", 10))
        widget.tag_configure("body", lmargin1=18, lmargin2=18, spacing3=10)
        widget.tag_configure("hit", font=("TkDefaultFont", 11, "bold"), background="#fff2a8")
        # created last so it wins over "hit": centered, bold, larger document header
        widget.tag_configure("header", font=("TkDefaultFont", 18, "bold"), justify="center",
                             spacing1=4, spacing3=14)

    def _insert_highlighted(self, widget, text, stems, tags=()):
        i, n = 0, len(text)
        while i < n:
            word = text[i].isalnum()
            j = i
            while j < n and text[j].isalnum() == word:
                j += 1
            run = text[i:j]
            use = tags + ("hit",) if word and stem(run.lower()) in stems else tags
            widget.insert("end", run, use)
            i = j

    def on_change(self, *_):
        if self._suppress:
            return
        text = self.var.get()
        if not text or text.endswith(" "):
            self.hide_dropdown()
            return
        prefix = text.split(" ")[-1].lower()
        if not prefix.isalnum():
            self.hide_dropdown()
            return
        suggestions = [s for s in self.engine.autocomplete(prefix, self.MAX_SUGGESTIONS) if s != prefix]
        if not suggestions:
            self.hide_dropdown()
            return
        self.listbox.delete(0, "end")
        for s in suggestions:
            self.listbox.insert("end", s)
        self.root.update_idletasks()
        x = self.entry.winfo_rootx() - self.root.winfo_rootx()
        y = self.entry.winfo_rooty() - self.root.winfo_rooty() + self.entry.winfo_height()
        self.listbox.place(x=x, y=y, width=self.entry.winfo_width(), height=len(suggestions) * 24 + 6)
        self.listbox.lift()
        self._dropdown_visible = True

    def hide_dropdown(self):
        self.listbox.place_forget()
        self._dropdown_visible = False

    def focus_dropdown(self, _event=None):
        if self._dropdown_visible:
            self.listbox.selection_clear(0, "end")
            self.listbox.selection_set(0)
            self.listbox.activate(0)
            self.listbox.focus_set()
            return "break"

    def listbox_up(self, _event):
        sel = self.listbox.curselection()
        if sel and sel[0] == 0:
            self.back_to_entry()
            return "break"

    def back_to_entry(self, _event=None):
        self.hide_dropdown()
        self.entry.focus_set()
        self.entry.icursor("end")

    def tab_complete(self, _event):
        if self._dropdown_visible:
            self.apply_suggestion(self.listbox.get(0))
            return "break"

    def accept_selected(self, _event=None):
        sel = self.listbox.curselection()
        if sel:
            self.apply_suggestion(self.listbox.get(sel[0]))
        return "break"

    def apply_suggestion(self, word):
        parts = self.var.get().split(" ")
        parts[-1] = word
        self._suppress = True
        self.var.set(" ".join(parts) + " ")
        self._suppress = False
        self.hide_dropdown()
        self.entry.focus_set()
        self.entry.icursor("end")

    def do_search(self, query=None):
        if query is not None:
            self._suppress = True
            self.var.set(query)
            self._suppress = False
        query = self.var.get().strip()
        self.hide_dropdown()
        if not query:
            return
        t0 = time.perf_counter()
        results = self.engine.search(query, self.RESULT_LIMIT)
        fix = self.engine.did_you_mean(query)
        note = ""
        if not results and fix:
            results = self.engine.search(fix, self.RESULT_LIMIT)
            note = f'No results for "{query}". Showing results for "{fix}".'
            self.dym.config(text=note, fg="#555", cursor="")
            self.dym.unbind("<Button-1>")
        elif fix:
            self.dym.config(text=f"Did you mean:  {fix}  ?", fg=BLUE, cursor="hand2")
            self.dym.bind("<Button-1>", lambda e, f=fix: self.do_search(f))
        else:
            self.dym.config(text="", cursor="")
            self.dym.unbind("<Button-1>")
        ms = (time.perf_counter() - t0) * 1000
        self.status.config(text=f"{len(results)} result(s) in {ms:.1f} ms" if results
                           else f'No documents match "{query}".')
        self.render(results)

    def render(self, results):
        t = self.text
        t.config(state="normal")
        t.delete("1.0", "end")
        for i, r in enumerate(results, 1):
            link = f"link{i}"
            t.insert("end", f"{i}. {self._display_name(r.doc.filename)}", ("title", link))
            t.insert("end", f"   score {r.score:.2f}\n", "meta")
            self._insert_highlighted(t, r.snippet, r.stems, ("body",))
            t.insert("end", "\n", "body")
            t.tag_bind(link, "<Button-1>", lambda e, d=r.doc, s=r.stems: self.open_doc(d, s))
            t.tag_bind(link, "<Enter>", lambda e: t.config(cursor="hand2"))
            t.tag_bind(link, "<Leave>", lambda e: t.config(cursor="arrow"))
        t.config(state="disabled")
        t.yview_moveto(0)

    def open_doc(self, doc, stems):
        win = tk.Toplevel(self.root)
        win.title(self._display_name(doc.filename))
        win.geometry("700x420")
        box = tk.Text(win, wrap="word", padx=12, pady=12, font=("TkDefaultFont", 12))
        sb = ttk.Scrollbar(win, command=box.yview)
        box.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        box.pack(fill="both", expand=True)
        self._configure_tags(box)
        first, _, rest = doc.text.partition("\n")
        self._insert_highlighted(box, first.strip(), stems, ("header",))
        box.insert("end", "\n", "header")
        self._insert_highlighted(box, rest.lstrip("\n"), stems)
        box.config(state="disabled")
