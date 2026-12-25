"""Fastest run-length decoder for make.fun (Python 3.13, stdlib only).

Reads the single /input/<id>.in file (MAKEFUN_INPUT_DIR overrides the
directory), decodes one line of letter+count pairs such as a3b2c1, and
writes the decoded string plus one LF to /output/<id>.out
(MAKEFUN_OUTPUT_DIR overrides that directory).

Method: two C-level translate passes split the line into its letters and
its count strings, then a single join over map(str.__mul__, ...) expands
every run. No regex (importing re costs more than decoding), no Python
loop over pairs. On long inputs the counts are resolved through a dict
built for 0..9999 instead of int(), which parses far slower per count;
a five-digit count anywhere (or a short input, where building the dict
would not pay for itself) takes the plain int() path instead.
"""

import os

in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
name = os.listdir(in_dir)[0]
data = open(in_dir + "/" + name, "rb").read()

# Letters in pair order: delete every digit and the trailing LF, decode.
letters = data.translate(None, b"0123456789\n").decode()
# Count strings in pair order: blank the letters, split on whitespace.
counts = data.decode().translate(
    str.maketrans("abcdefghijklmnopqrstuvwxyz", " " * 26)).split()

result = None
if len(data) > 100000:
    # A run of five '#' after mapping digits to '#' and letters to spaces
    # means some count has five digits or more, outside the dict's range;
    # such a line (and any short line) goes through int() below.
    digit_runs = data.translate(bytes.maketrans(
        b"abcdefghijklmnopqrstuvwxyz0123456789\n",
        b" " * 26 + b"#" * 10 + b" "))
    if b"#####" not in digit_runs:
        table = {str(k): k for k in range(10000)}
        try:
            result = "".join(map(str.__mul__, letters,
                                 map(table.__getitem__, counts)))
        except KeyError:  # count spelling outside the table: use int()
            result = None
if result is None:
    result = "".join(map(str.__mul__, letters, map(int, counts)))

fd = os.open(out_dir + "/" + name[:-3] + ".out",
             os.O_WRONLY | os.O_CREAT | os.O_TRUNC)
os.write(fd, result.encode())
os.write(fd, b"\n")
os.close(fd)
