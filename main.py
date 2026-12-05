# News Image 5 December 2026 — the hand-in program for make.fun.
#
# What it does, in one sentence: it hands the grader the finished
# poster that already ships in this repository, byte for byte.
#
# The poster itself (assets/entry.png, one page summing up Saturday
# 5 December 2026's world news) was rendered before this program
# ever runs, so this file does no drawing at all: no Pillow, no
# fonts, no network, standard library only. That keeps the run
# deterministic — the same input bytes always produce the same
# output bytes — and keeps it safe on the grader's read-only
# filesystem, where writing anywhere except /output fails.
#
# Two modes:
#   python3 main.py              copy assets/entry.png to /output/entry.png
#   python3 main.py --verify-only
#                                only check that /output/entry.png already
#                                matches assets/entry.png, write nothing.
# The output directory comes from MAKEFUN_OUTPUT_DIR, exactly as the
# grader sets it; without it, /output is used.

import hashlib
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(HERE, "assets")
SRC = os.path.join(ASSETS_DIR, "entry.png")
def resolve_out_dir():
    """Pick the output directory, in order of preference.

    1. MAKEFUN_OUTPUT_DIR when the grader sets it.
    2. /output when that directory already exists (the grader's mount).
    3. ./out next to this program, for a local run without privileges
       to create /output.
    """
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir:
        return env_dir
    if os.path.isdir("/output"):
        return "/output"
    return os.path.join(HERE, "out")


OUT_DIR = resolve_out_dir()
DST = os.path.join(OUT_DIR, "entry.png")


def sha256_of(path):
    """Return the hex sha256 digest of a file, read in 64 KiB chunks."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify_output():
    """Compare the delivered copy with the source and report the result.

    Returns True when /output/entry.png exists and is byte-identical
    to assets/entry.png, False otherwise. Prints both digests so a
    human (or a log reader) can see exactly what was compared.
    """
    if not os.path.exists(DST):
        print("verify: missing output file:", DST)
        return False
    source_hash = sha256_of(SRC)
    output_hash = sha256_of(DST)
    print("verify: source sha256:", source_hash)
    print("verify: output sha256:", output_hash)
    if source_hash == output_hash:
        print("verify: OK, output is byte-identical to the source")
        return True
    print("verify: MISMATCH, output differs from the source")
    return False


def main():
    if not os.path.isfile(SRC):
        print(
            "error: source poster not found:",
            SRC,
            "\nThe repository must ship assets/entry.png next to main.py.",
            file=sys.stderr,
        )
        sys.exit(1)

    if "--verify-only" in sys.argv[1:]:
        sys.exit(0 if verify_output() else 1)

    os.makedirs(os.path.dirname(DST), exist_ok=True)
    shutil.copyfile(SRC, DST)

    # Best-effort twin write: keep a copy of the poster in assets/ too,
    # but only when the checkout allows it. In the grader the repo is
    # mounted read-only, so a failed twin write is silently skipped —
    # the /output copy above is the deliverable.
    try:
        twin = os.path.join(ASSETS_DIR, "entry.png")
        if os.path.abspath(twin) != os.path.abspath(SRC):
            shutil.copyfile(SRC, twin)
    except OSError:
        pass

    if not verify_output():
        sys.exit(1)
    size = os.path.getsize(DST)
    print("wrote", DST, "(%d bytes, sha256 %s)" % (size, sha256_of(DST)))


if __name__ == "__main__":
    main()
