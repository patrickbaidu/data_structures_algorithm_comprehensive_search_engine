import os
import time
import tkinter as tk
from tkinter import font as tkfont
from tkinter import ttk

from text_utils import stem

accent_color = "#ec4899"
accent_dark_color = "#be185d"
accent_soft_color = "#fce7f3"
soft_pink_color = "#f9a8d4"
background_color = "#fff5f9"
card_color = "#ffffff"
border_color = "#fbcfe8"
ink_color = "#500724"
text_color = "#5b3a4a"
muted_color = "#9d6b82"
hit_background_color = "#fce7f3"
pill_color = "#fdf2f8"

gradient_stops = ((244, 114, 182), (236, 72, 153), (190, 24, 93))
assets_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")

popular_searches = [
    "dijkstra",
    "binary search",
    "cache memory",
    "inverted index",
    "microcontroller",
    "deadlock",
]

topics = [
    ("Data Structures", "Hash tables, trees, heaps, tries", "hash table"),
    ("Sorting & Searching", "Efficient ways to find and order data", "binary search"),
    ("Graph Algorithms", "Shortest paths and traversal", "dijkstra"),
    ("Autocorrect", "Edit distance and typo tolerance", "edit distance"),
    ("Computer Architecture", "CPU pipelines and memory hierarchy", "cache memory"),
    ("Embedded Systems", "Microcontrollers, FPGAs and RTOS", "microcontroller"),
    ("Operating Systems", "Scheduling, paging and concurrency", "deadlock"),
    ("Networking & Security", "Protocols, firewalls and crypto", "firewall"),
]


def blend(c1, c2, t):
    return tuple(round(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))


def gradient_color(t):
    if t < 0.5:
        r, g, b = blend(gradient_stops[0], gradient_stops[1], t * 2)
    else:
        r, g, b = blend(gradient_stops[1], gradient_stops[2], (t - 0.5) * 2)
    return f"#{r:02x}{g:02x}{b:02x}"


class SearchApp:
    MAX_SUGGESTIONS = 6
    RESULT_LIMIT = 30
    HOME_HEIGHT = 380
    COMPACT_HEIGHT = 108

    def __init__(self, root, engine):
        self.root = root
        self.engine = engine
        self.mode = "home"
        self._suppress = False
        self._dropdown_visible = False

        root.title("DSA Search Engine")
        root.geometry("980x780")
        root.minsize(680, 520)
        root.configure(bg=background_color)

        self._make_fonts()
        self._load_images()
        self._make_style()
        self._build_header()
        self.home_frame = tk.Frame(root, bg=background_color)
        self.results_frame = tk.Frame(root, bg=background_color)
        self.doc_frame = tk.Frame(root, bg=background_color)
        self._build_home()
        self._build_results()
        self._build_document()
        self._build_dropdown()
        self._bind_events()
        self.show_home()

    def _make_fonts(self):
        fam = tkfont.nametofont("TkDefaultFont").actual("family")
        self.family = fam
        self.f_hero = tkfont.Font(family=fam, size=30, weight="bold")
        self.f_tagline = tkfont.Font(family=fam, size=12)
        self.f_title = tkfont.Font(family=fam, size=20, weight="bold")
        self.f_sub = tkfont.Font(family=fam, size=10)
        self.f_section = tkfont.Font(family=fam, size=13, weight="bold")
        self.f_card_title = tkfont.Font(family=fam, size=13, weight="bold")
        self.f_body = tkfont.Font(family=fam, size=11)
        self.f_bold = tkfont.Font(family=fam, size=11, weight="bold")
        self.f_small = tkfont.Font(family=fam, size=9)
        self.f_small_bold = tkfont.Font(family=fam, size=9, weight="bold")
        self.f_rank = tkfont.Font(family=fam, size=12, weight="bold")
        self.f_list = tkfont.Font(family=fam, size=12)
        self.f_link = tkfont.Font(family=fam, size=11, underline=True)
        self.f_doc_header = tkfont.Font(family=fam, size=22, weight="bold")
        self.f_doc_body = tkfont.Font(family=fam, size=12)

    def _load_images(self):
        self.logo_home = None
        self.logo_small = None
        self.icons = []
        try:
            self.logo_home = tk.PhotoImage(file=os.path.join(assets_dir, "logo_home.png"))
            self.logo_small = tk.PhotoImage(file=os.path.join(assets_dir, "logo_header.png"))
            for size in (256, 64, 32, 16):
                self.icons.append(tk.PhotoImage(file=os.path.join(assets_dir, f"icon_{size}.png")))
            self.root.iconphoto(True, *self.icons)
        except tk.TclError:
            pass
        if os.name == "nt":
            try:
                self.root.iconbitmap(os.path.join(assets_dir, "favicon.ico"))
            except tk.TclError:
                pass

    def _make_style(self):
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure(
            "Search.TEntry",
            fieldbackground=card_color,
            background=card_color,
            foreground=ink_color,
            insertcolor=ink_color,
            borderwidth=0,
            bordercolor=card_color,
            lightcolor=card_color,
            darkcolor=card_color,
            padding=(10, 8),
        )
        style.configure(
            "Accent.TButton",
            background=accent_color,
            foreground="white",
            borderwidth=0,
            focusthickness=0,
            focuscolor=accent_color,
            padding=(22, 10),
            font=(self.family, 11, "bold"),
        )
        style.map(
            "Accent.TButton",
            background=[("pressed", accent_dark_color), ("active", accent_dark_color)],
            foreground=[("disabled", "#ffffff")],
        )
        style.configure(
            "Vertical.TScrollbar",
            background="#f5b5d4",
            troughcolor=background_color,
            bordercolor=background_color,
            arrowcolor=background_color,
            lightcolor="#f5b5d4",
            darkcolor="#f5b5d4",
        )

    def _build_header(self):
        self.header = tk.Canvas(
            self.root, height=self.HOME_HEIGHT, highlightthickness=0, borderwidth=0, bg=accent_color
        )
        self.header.pack(fill="x")

        self.search_card = tk.Frame(
            self.header,
            bg=card_color,
            highlightbackground=card_color,
            highlightcolor=card_color,
            highlightthickness=2,
        )
        row = tk.Frame(self.search_card, bg=card_color)
        row.pack(fill="x", padx=4, pady=4)
        self.var = tk.StringVar()
        self.entry = ttk.Entry(
            row, textvariable=self.var, font=(self.family, 14), style="Search.TEntry"
        )
        self.entry.pack(side="left", fill="x", expand=True)
        ttk.Button(
            row, text="Search", style="Accent.TButton", cursor="hand2", command=self.do_search
        ).pack(side="left", padx=(8, 0))
        self.search_id = self.header.create_window(0, 0, window=self.search_card, anchor="center")

        self.header.tag_bind("homelink", "<Button-1>", lambda e: self.show_home())
        self.header.tag_bind("homelink", "<Enter>", lambda e: self.header.config(cursor="hand2"))
        self.header.tag_bind("homelink", "<Leave>", lambda e: self.header.config(cursor=""))
        self.header.bind("<Configure>", lambda e: self._layout_header())

    def _draw_gradient(self, width, height):
        steps = max(1, width // 4)
        for i in range(steps):
            x0 = int(i * width / steps)
            x1 = int((i + 1) * width / steps) + 1
            self.header.create_rectangle(
                x0, 0, x1, height, outline="", fill=gradient_color(i / steps), tags=("deco",)
            )

    def _layout_header(self):
        c = self.header
        width = c.winfo_width()
        if width < 50:
            return
        height = int(c.cget("height"))
        c.delete("deco")
        self._draw_gradient(width, height)
        doc_count = len(self.engine.index.docs)
        if self.mode == "home":
            if self.logo_home is not None:
                c.create_image(width // 2, 96, image=self.logo_home, tags=("deco", "homelink"))
            c.create_text(
                width // 2,
                200,
                text="DSA Search Engine",
                font=self.f_hero,
                fill="white",
                tags=("deco", "homelink"),
            )
            c.create_text(
                width // 2,
                240,
                font=self.f_tagline,
                fill="#fce7f3",
                tags=("deco",),
                text=f"Search {doc_count} documents on data structures, algorithms and computer engineering",
            )
            c.coords(self.search_id, width // 2, 304)
            c.itemconfigure(self.search_id, anchor="center", width=min(680, width - 80))
        else:
            x = 26
            if self.logo_small is not None:
                c.create_image(
                    x, height // 2, image=self.logo_small, anchor="w", tags=("deco", "homelink")
                )
                x += self.logo_small.width() + 14
            c.create_text(
                x,
                height // 2 - 12,
                text="DSA Search Engine",
                font=self.f_title,
                fill="white",
                anchor="w",
                tags=("deco", "homelink"),
            )
            c.create_text(
                x,
                height // 2 + 14,
                font=self.f_sub,
                fill="#fce7f3",
                anchor="w",
                tags=("deco",),
                text=f"Searching {doc_count} documents",
            )
            left = x + self.f_title.measure("DSA Search Engine") + 36
            card_width = max(280, min(560, width - 26 - left))
            c.coords(self.search_id, width - 26, height // 2)
            c.itemconfigure(self.search_id, anchor="e", width=card_width)

    def _build_home(self):
        inner = tk.Frame(self.home_frame, bg=background_color)
        inner.pack(fill="both", expand=True, padx=40, pady=(24, 16))

        tk.Label(
            inner, text="Popular searches", font=self.f_section, fg=ink_color, bg=background_color
        ).pack(anchor="w")
        chips = tk.Frame(inner, bg=background_color)
        chips.pack(anchor="w", pady=(8, 22))
        for query in popular_searches:
            self._chip(chips, query, lambda q=query: self.do_search(q)).pack(
                side="left", padx=(0, 8)
            )

        tk.Label(
            inner, text="Explore topics", font=self.f_section, fg=ink_color, bg=background_color
        ).pack(anchor="w")
        grid = tk.Frame(inner, bg=background_color)
        grid.pack(fill="x", pady=(8, 0))
        for col in range(4):
            grid.columnconfigure(col, weight=1, uniform="topic")
        for i, (name, description, query) in enumerate(topics):
            self._topic_card(grid, name, description, query).grid(
                row=i // 4, column=i % 4, sticky="nsew", padx=5, pady=5
            )

    def _chip(self, parent, text, command):
        chip = tk.Label(
            parent,
            text=text,
            font=self.f_body,
            fg=accent_dark_color,
            bg=card_color,
            padx=14,
            pady=6,
            highlightbackground=border_color,
            highlightthickness=1,
            cursor="hand2",
        )
        chip.bind("<Enter>", lambda e: chip.config(bg=accent_soft_color))
        chip.bind("<Leave>", lambda e: chip.config(bg=card_color))
        chip.bind("<Button-1>", lambda e: command())
        return chip

    def _topic_card(self, parent, name, description, query):
        card = tk.Frame(
            parent,
            bg=card_color,
            highlightbackground=border_color,
            highlightthickness=1,
            cursor="hand2",
        )
        tk.Frame(card, bg=accent_color, height=4).pack(fill="x")
        body = tk.Frame(card, bg=card_color, cursor="hand2")
        body.pack(fill="both", expand=True, padx=12, pady=10)
        tk.Label(
            body,
            text=name,
            font=self.f_bold,
            fg=ink_color,
            bg=card_color,
            anchor="w",
            justify="left",
            wraplength=150,
            cursor="hand2",
        ).pack(anchor="w")
        tk.Label(
            body,
            text=description,
            font=self.f_small,
            fg=muted_color,
            bg=card_color,
            anchor="w",
            justify="left",
            wraplength=150,
            cursor="hand2",
        ).pack(anchor="w", pady=(3, 8))
        tk.Label(
            body,
            text=f"Try: {query}",
            font=self.f_small_bold,
            fg=accent_color,
            bg=card_color,
            anchor="w",
            cursor="hand2",
        ).pack(anchor="w", side="bottom")

        def activate(_event=None):
            self.do_search(query)

        def enter(_event=None):
            card.config(highlightbackground=accent_color)

        def leave(_event=None):
            card.config(highlightbackground=border_color)

        self._bind_tree(card, "<Button-1>", activate)
        self._bind_tree(card, "<Enter>", enter)
        self._bind_tree(card, "<Leave>", leave)
        return card

    def _bind_tree(self, widget, sequence, callback):
        widget.bind(sequence, callback, add="+")
        for child in widget.winfo_children():
            self._bind_tree(child, sequence, callback)

    def _build_results(self):
        f = self.results_frame
        self.dym = tk.Label(f, text="", anchor="w", padx=26, bg=background_color, font=self.f_body)
        self.dym.pack(fill="x", pady=(14, 0))
        self.status = tk.Label(
            f, text="", anchor="w", padx=26, bg=background_color, fg=muted_color, font=self.f_small
        )
        self.status.pack(fill="x", pady=(2, 0))
        self.related = tk.Frame(f, bg=background_color)

        self.area = tk.Frame(f, bg=background_color)
        self.area.pack(fill="both", expand=True, padx=(26, 12), pady=(8, 16))
        self.canvas = tk.Canvas(self.area, bg=background_color, highlightthickness=0, borderwidth=0)
        scrollbar = ttk.Scrollbar(self.area, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.cards = tk.Frame(self.canvas, bg=background_color)
        self.cards_id = self.canvas.create_window((0, 0), window=self.cards, anchor="nw")
        self.cards.bind(
            "<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        self.canvas.bind(
            "<Configure>", lambda e: self.canvas.itemconfigure(self.cards_id, width=e.width)
        )

    def _build_dropdown(self):
        self.listbox = tk.Listbox(
            self.root,
            activestyle="none",
            exportselection=False,
            font=self.f_list,
            borderwidth=0,
            highlightthickness=1,
            highlightbackground=border_color,
            highlightcolor=border_color,
            bg=card_color,
            fg=ink_color,
            selectbackground=accent_color,
            selectforeground="white",
            cursor="hand2",
        )

    def _bind_events(self):
        self.var.trace_add("write", self.on_change)
        self.entry.bind("<Return>", lambda e: self.do_search())
        self.entry.bind("<Down>", self.focus_dropdown)
        self.entry.bind("<Tab>", self.tab_complete)
        self.entry.bind("<Escape>", lambda e: self.hide_dropdown())
        self.entry.bind(
            "<FocusIn>", lambda e: self.search_card.config(highlightbackground="#fbcfe8")
        )
        self.entry.bind(
            "<FocusOut>", lambda e: self.search_card.config(highlightbackground=card_color)
        )
        self.listbox.bind("<Return>", self.accept_selected)
        self.listbox.bind("<ButtonRelease-1>", self.accept_selected)
        self.listbox.bind("<Escape>", self.back_to_entry)
        self.listbox.bind("<Up>", self.listbox_up)
        self.listbox.bind("<Motion>", self.hover_dropdown)
        self.canvas.bind("<Button-1>", lambda e: self.hide_dropdown(), add="+")
        self.home_frame.bind("<Button-1>", lambda e: self.hide_dropdown(), add="+")
        for seq in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            self.root.bind_all(seq, self.on_wheel)

    def show_home(self):
        self.mode = "home"
        self.hide_dropdown()
        self.results_frame.pack_forget()
        self.doc_frame.pack_forget()
        self.root.title("DSA Search Engine")
        self.header.config(height=self.HOME_HEIGHT)
        self.home_frame.pack(fill="both", expand=True)
        self._suppress = True
        self.var.set("")
        self._suppress = False
        self._layout_header()
        self.entry.focus_set()

    def show_results_page(self):
        if self.mode == "results":
            return
        self.mode = "results"
        self.home_frame.pack_forget()
        self.doc_frame.pack_forget()
        self.root.title("DSA Search Engine")
        self.header.config(height=self.COMPACT_HEIGHT)
        self.results_frame.pack(fill="both", expand=True)
        self._layout_header()

    @staticmethod
    def _display_name(filename):
        return filename[:-4] if filename.lower().endswith(".txt") else filename

    def on_wheel(self, event):
        if self.mode != "results":
            return
        try:
            if event.widget.winfo_toplevel() is not self.root:
                return
        except (AttributeError, KeyError, tk.TclError):
            return
        if event.num == 4:
            step = -1
        elif event.num == 5:
            step = 1
        else:
            step = -1 if event.delta > 0 else 1
        self.canvas.yview_scroll(step * 2, "units")

    def _insert_highlighted(self, widget, text, stems, tags=()):
        i, n = 0, len(text)
        while i < n:
            is_word = text[i].isalnum()
            j = i
            while j < n and text[j].isalnum() == is_word:
                j += 1
            run = text[i:j]
            use = tags + ("hit",) if is_word and stem(run.lower()) in stems else tags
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
        suggestions = [
            s for s in self.engine.autocomplete(prefix, self.MAX_SUGGESTIONS) if s != prefix
        ]
        if not suggestions:
            self.hide_dropdown()
            return
        self.listbox.delete(0, "end")
        for s in suggestions:
            self.listbox.insert("end", "  " + s)
        self.root.update_idletasks()
        row_h = self.f_list.metrics("linespace") + 7
        x = self.search_card.winfo_rootx() - self.root.winfo_rootx()
        y = (
            self.search_card.winfo_rooty()
            - self.root.winfo_rooty()
            + self.search_card.winfo_height()
            + 2
        )
        self.listbox.place(
            x=x, y=y, width=self.search_card.winfo_width(), height=len(suggestions) * row_h + 4
        )
        self.listbox.lift()
        self._dropdown_visible = True

    def hide_dropdown(self):
        self.listbox.place_forget()
        self._dropdown_visible = False

    def hover_dropdown(self, event):
        index = self.listbox.nearest(event.y)
        self.listbox.selection_clear(0, "end")
        self.listbox.selection_set(index)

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
            self.apply_suggestion(self.listbox.get(0).strip())
            return "break"

    def accept_selected(self, _event=None):
        sel = self.listbox.curselection()
        if sel:
            self.apply_suggestion(self.listbox.get(sel[0]).strip())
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
        started = time.perf_counter()
        results = self.engine.search(query, self.RESULT_LIMIT)
        fix = self.engine.did_you_mean(query)
        shown = query
        if not results and fix:
            results = self.engine.search(fix, self.RESULT_LIMIT)
            shown = fix
            self.dym.config(
                text=f'No results for "{query}".  Showing results for "{fix}".',
                fg=muted_color,
                font=self.f_body,
                cursor="",
            )
            self.dym.unbind("<Button-1>")
        elif fix:
            self.dym.config(
                text=f"Did you mean:  {fix}  ?", fg=accent_color, font=self.f_link, cursor="hand2"
            )
            self.dym.bind("<Button-1>", lambda e, f=fix: self.do_search(f))
        else:
            self.dym.config(text="", cursor="")
            self.dym.unbind("<Button-1>")
        elapsed = (time.perf_counter() - started) * 1000
        self.status.config(text=f"{len(results)} result(s) in {elapsed:.1f} ms" if results else "")
        self.show_results_page()
        self._show_related(self.engine.related(results, shown))
        self.render(results, shown)
        self.entry.focus_set()
        self.entry.icursor("end")

    def _show_related(self, words):
        for child in self.related.winfo_children():
            child.destroy()
        if not words:
            self.related.pack_forget()
            return
        tk.Label(
            self.related,
            text="Related searches",
            font=self.f_small_bold,
            fg=muted_color,
            bg=background_color,
        ).pack(side="left", padx=(0, 10))
        for word in words:
            self._chip(self.related, word, lambda w=word: self.do_search(w)).pack(
                side="left", padx=(0, 6)
            )
        self.related.pack(fill="x", padx=26, pady=(8, 0), after=self.status)

    def _clear_cards(self):
        for child in self.cards.winfo_children():
            child.destroy()
        self.canvas.yview_moveto(0)

    def _message(self, headline, detail):
        box = tk.Frame(self.cards, bg=background_color)
        box.pack(fill="x", pady=(40, 0))
        tk.Label(
            box, text=headline, font=self.f_card_title, fg=ink_color, bg=background_color
        ).pack()
        tk.Label(box, text=detail, font=self.f_body, fg=muted_color, bg=background_color).pack(
            pady=(6, 0)
        )

    def render(self, results, shown_query):
        self._clear_cards()
        if not results:
            self._message(
                "No documents found", f'Nothing matches "{shown_query}". Try another word.'
            )
            return
        for rank, result in enumerate(results, 1):
            self._add_card(rank, result)

    def _add_card(self, rank, result):
        outer = tk.Frame(self.cards, bg=background_color)
        outer.pack(fill="x", pady=(0, 12), padx=(0, 6))
        card = tk.Frame(
            outer, bg=card_color, highlightbackground=border_color, highlightthickness=1
        )
        card.pack(fill="x")
        tk.Frame(card, bg=accent_color, width=4).pack(side="left", fill="y")
        body = tk.Frame(card, bg=card_color)
        body.pack(side="left", fill="both", expand=True, padx=16, pady=12)

        top = tk.Frame(body, bg=card_color)
        top.pack(fill="x")
        tk.Label(top, text=f"{rank:02d}", font=self.f_rank, fg=accent_color, bg=card_color).pack(
            side="left", padx=(0, 12)
        )
        title = tk.Label(
            top,
            text=self._display_name(result.doc.filename),
            font=self.f_card_title,
            fg=ink_color,
            bg=card_color,
            cursor="hand2",
            anchor="w",
        )
        title.pack(side="left")
        tk.Label(
            top,
            text=f"score {result.score:.2f}",
            font=self.f_small,
            fg=accent_dark_color,
            bg=pill_color,
            padx=9,
            pady=2,
        ).pack(side="right")
        title.bind("<Enter>", lambda e, w=title: w.config(fg=accent_color))
        title.bind("<Leave>", lambda e, w=title: w.config(fg=ink_color))
        title.bind("<Button-1>", lambda e, d=result.doc, s=result.stems: self.show_document(d, s))

        snippet = tk.Text(
            body,
            height=3,
            wrap="word",
            borderwidth=0,
            highlightthickness=0,
            bg=card_color,
            fg=text_color,
            font=self.f_body,
            padx=0,
            pady=0,
            cursor="arrow",
        )
        snippet.pack(fill="x", pady=(8, 0))
        snippet.tag_configure(
            "hit", font=self.f_bold, foreground=accent_dark_color, background=hit_background_color
        )
        self._insert_highlighted(snippet, result.snippet, result.stems)
        snippet.config(state="disabled")
        snippet.bind("<Configure>", lambda e, t=snippet: self._fit_height(t))

    @staticmethod
    def _fit_height(text_widget):
        try:
            counted = text_widget.count("1.0", "end", "displaylines")
        except tk.TclError:
            return
        lines = counted[0] if isinstance(counted, tuple) else (counted or 1)
        lines = max(1, int(lines))
        if int(text_widget.cget("height")) != lines:
            text_widget.config(height=lines)

    def _build_document(self):
        bar = tk.Frame(self.doc_frame, bg=background_color)
        bar.pack(fill="x", padx=26, pady=(14, 8))
        self._chip(bar, "←  Back to results", self.show_results_page).pack(side="left")

        holder = tk.Frame(
            self.doc_frame, bg=card_color, highlightbackground=border_color, highlightthickness=1
        )
        holder.pack(fill="both", expand=True, padx=26, pady=(0, 16))
        tk.Frame(holder, bg=accent_color, height=4).pack(fill="x")
        body = tk.Frame(holder, bg=card_color)
        body.pack(fill="both", expand=True)
        self.doc_text = tk.Text(
            body,
            wrap="word",
            padx=46,
            pady=28,
            borderwidth=0,
            highlightthickness=0,
            bg=card_color,
            fg=text_color,
            font=self.f_doc_body,
            spacing2=4,
            spacing3=6,
            state="disabled",
        )
        scrollbar = ttk.Scrollbar(body, command=self.doc_text.yview)
        self.doc_text.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.doc_text.pack(side="left", fill="both", expand=True)
        self.doc_text.tag_configure(
            "hit", font=self.f_bold, foreground=accent_dark_color, background=hit_background_color
        )
        self.doc_text.tag_configure(
            "header",
            font=self.f_doc_header,
            justify="center",
            foreground=ink_color,
            spacing1=4,
            spacing3=22,
        )

    def show_document(self, doc, stems):
        self.hide_dropdown()
        self.mode = "document"
        self.results_frame.pack_forget()
        self.doc_frame.pack(fill="both", expand=True)
        self.root.title(f"{self._display_name(doc.filename)} - DSA Search Engine")
        box = self.doc_text
        box.config(state="normal")
        box.delete("1.0", "end")
        first_line, _, rest = doc.text.partition("\n")
        self._insert_highlighted(box, first_line.strip(), stems, ("header",))
        box.insert("end", "\n", "header")
        self._insert_highlighted(box, rest.lstrip("\n"), stems)
        box.config(state="disabled")
        box.yview_moveto(0)
