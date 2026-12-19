import os
import sys
from engine import SearchEngine

HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "dataset", "docs")

SEARCH_CASES = [
    ("dijkstra", "doc10_dijkstra_shortest_path.txt",
     ["doc24_routing_protocols.txt", "doc06_heaps_priority_queues.txt"]),
    ("binary search", "doc08_binary_search_algorithm.txt",
     ["doc04_binary_search_trees.txt", "doc09_graph_traversal_bfs_dfs.txt"]),
    ("cache memory", "doc15_cache_memory_hierarchy.txt",
     ["doc20_virtual_memory_paging.txt", "doc14_cpu_architecture_pipelining.txt"]),
    ("inverted index", "doc28_search_engines_inverted_index.txt",
     ["doc03_hash_tables.txt", "doc27_relational_databases_sql.txt"]),
    ("microcontroller", "doc13_microcontrollers_and_arduino.txt",
     ["doc17_fpga_and_verilog.txt"]),
]
AUTOCOMPLETE_CASES = [
    ("alg", ["algorithms", "algorithm", "algebra"]),
    ("bin", ["binary"]),
    ("net", ["network", "networks", "networking"]),
    ("mem", ["memory", "memoization"]),
]
AUTOCORRECT_CASES = [
    ("algoritm", "algorithm"), ("dijksta", "dijkstra"), ("binaary", "binary"),
    ("microcontroler", "microcontroller"), ("databse", "database"),
    ("compilor", "compiler"), ("netwrok", "network"),
]
# The shared dataset's files are named after each document's title, so the
# "docNN_..." names in the test-case table are mapped to those titles here.
TITLES = {
    "doc03_hash_tables.txt": "Hash Tables and Collision Resolution",
    "doc04_binary_search_trees.txt": "Binary Search Trees and Balanced Traversal",
    "doc06_heaps_priority_queues.txt": "Heaps and Priority Queues",
    "doc08_binary_search_algorithm.txt": "Binary Search Algorithm on Sorted Data",
    "doc09_graph_traversal_bfs_dfs.txt": "Graph Traversal with Breadth First and Depth First Search",
    "doc10_dijkstra_shortest_path.txt": "Dijkstra Shortest Path Algorithm",
    "doc13_microcontrollers_and_arduino.txt": "Microcontrollers and Embedded Hardware Interfacing",
    "doc14_cpu_architecture_pipelining.txt": "CPU Architecture and Instruction Pipelining",
    "doc15_cache_memory_hierarchy.txt": "Cache Memory and the Memory Hierarchy",
    "doc17_fpga_and_verilog.txt": "FPGAs and Hardware Description with Verilog",
    "doc20_virtual_memory_paging.txt": "Virtual Memory and Paging Management",
    "doc24_routing_protocols.txt": "Network Routing Protocols and Path Selection",
    "doc27_relational_databases_sql.txt": "Relational Databases and B+ Tree Indexing",
    "doc28_search_engines_inverted_index.txt": "Search Engines, Inverted Indexes, and TF-IDF Ranking",
}


def strip_ext(name):
    return name[:-4] if name.lower().endswith(".txt") else name


def normalize(expected):
    """Expected name from the table -> how this dataset actually names it."""
    return TITLES.get(expected, strip_ext(expected))


TOP_N = 5          

passed = failed = 0

def check(ok, label, detail=""):
    global passed, failed
    passed += ok
    failed += (not ok)
    print(f"  [{'PASS' if ok else 'FAIL'}] {label}" + (f"  -> {detail}" if detail else ""))

engine = SearchEngine(DOCS)
check(len(engine.index.docs) == 30, "all 30 documents are loaded", str(len(engine.index.docs)))
print(f"Loaded {len(engine.index.docs)} documents, {len(engine.index.vocab)} unique words\n")

print("1. Search & ranking")
for query, top1, others in SEARCH_CASES:
    names = [strip_ext(r.doc.filename) for r in engine.search(query, 10)]
    top1 = normalize(top1)
    check(bool(names) and names[0] == top1, f"'{query}' top result is {top1}", names[0] if names else "no results")
    for o in map(normalize, others):
        check(o in names[:TOP_N], f"'{query}' has {o} in top {TOP_N}",
              f"rank {names.index(o) + 1}" if o in names else "missing")

print("\n2. Autocomplete")
for prefix, expected in AUTOCOMPLETE_CASES:
    got = engine.autocomplete(prefix, len(expected))
    check(got == expected, f"'{prefix}' -> {expected}", str(got))

print("\n3. Autocorrect")
for typo, expected in AUTOCORRECT_CASES:
    got = engine.correct(typo)
    check(got == expected, f"'{typo}' -> '{expected}'", str(got))

print(f"\n{passed} passed, {failed} failed")
sys.exit(1 if failed else 0)
