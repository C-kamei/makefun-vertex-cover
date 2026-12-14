# Minimum Vertex Cover

[![make.fun](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![rank](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/C-kamei/makefun-vertex-cover/rank.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![reward](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/C-kamei/makefun-vertex-cover/reward.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)

Exact minimum vertex cover for the make.fun bounty: the least CPU time wins.
It reads a batch of graphs from /input/<id>.in and writes one cover size per
graph to /output/<id>.out.
Per graph it deduplicates edges, splits into connected components, applies
the leaf rule (a leaf's neighbour joins some minimum cover), then solves the
remaining core as a maximum independent set with a Tomita-style max-clique
branch and bound (greedy-colouring bound, Python-int bitsets) on the
complement graph. Cover size = vertices left minus the independent set size.
Checked against the kit's public examples (ex1-brief, ex2-edges, p1-practice),
60 random small graphs against brute force, 12 structured graphs against
known answers, and 64-graph batches of hard 40-vertex cases (random regular,
dense, planted) timed well inside the 1.9 s cap.
Entry: main.py, Python 3.13 standard library only.
Round 1 kept the Round 0 design and swapped one popcount for int.bit_count;
hold-out timings were unchanged within noise, so the best checkpoint stands.
