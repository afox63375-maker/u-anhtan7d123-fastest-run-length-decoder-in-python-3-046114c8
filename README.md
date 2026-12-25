[![make.fun · u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/afox63375-maker/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/afox63375-maker/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)

# Fastest Run-Length Decoder in Python 3.13

Entry for the make.fun bounty of the same name: decode one run-length
encoded line (`a3b2c1` → `aaabbc`) with as little CPU time as possible.
Passing entries are ranked by least CPU time, net of a do-nothing control,
so the whole design is about not paying for anything per pair in Python.

## How it runs

The grader runs `python3 -P -s /bot/main.py` once per test. The program
reads the only file in `/input` (`<id>.in`) and writes the decoded string
plus a single LF to `/output/<id>.out`. If `MAKEFUN_INPUT_DIR` /
`MAKEFUN_OUTPUT_DIR` are set, those directories are used instead (the
local process driver hands the entry its directories that way). Standard
library only, offline, no imports beyond `os`.

## Approach

Benchmarked locally against a regex decoder, a manual byte loop, a
generator-expression join, and several translate/split variants; the
winner keeps every per-pair operation inside C loops:

1. **Letters** — one `bytes.translate` pass deletes digits and the LF;
   the result decodes to the pair letters in order. Iterating a `str`
   yields CPython's cached one-character strings, so no letter objects
   are built.
2. **Counts** — a second translate blanks the letters and `split()`
   yields the count strings in order.
3. **Expansion** — `"".join(map(str.__mul__, letters, counts_as_ints))`
   expands and concatenates all runs without a Python-level loop.
4. **Count parsing** — `int()` per count is the single most expensive
   step on long inputs (~7 ms per 100k counts locally, vs ~2.5 ms for
   dict lookup). On inputs over 100 KB the program builds a
   `{str(k): k}` table for 0..9999 (~1.5 ms) and resolves counts by
   lookup. A cheap guard translate (digits → `#`, letters → space)
   detects any five-digit count first; such lines, and short lines
   where the table would not pay for itself, use plain `int()` — so
   counts of any size (e.g. `k1000000`) stay correct.

Deliberately avoided: `re` (importing it costs more CPU than decoding a
short line), per-pair Python loops, and copying the result to append the
final newline (two `os.write` calls instead).

## Verify locally

```sh
mkdir -p in out
printf 'a3b2c1\n' > in/ex1.in
MAKEFUN_INPUT_DIR=$PWD/in MAKEFUN_OUTPUT_DIR=$PWD/out python3 -P -s main.py
cat out/ex1.out   # aaabbc
```
