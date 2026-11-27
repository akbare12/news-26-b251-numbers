"""Entry program for make.fun news-image-20261126 (b251, numbers).

The image is drawn at build time by gen.py (PIL) and committed as
entry.png. This program is intentionally stdlib-only: the grader runs
with the standard library alone, so importing PIL or numpy here would
fail the run. All it does is copy the committed image into the output
directory the grader provides.

Copy policy (proven on earlier entries):
  * shutil.copyfile straight to the destination — never tempfile +
    os.replace, because mkstemp makes mode 0600 and the scorer, running
    as another user, cannot read the output.
  * os.chmod(dst, 0o644) explicitly after the copy, because this VM's
    umask (0007) would otherwise leave the copy at 0660.
  * The destination is MAKEFUN_OUTPUT_DIR/entry.png, defaulting to
    ./out/entry.png when the variable is unset (local runs).
  * After copying, the program re-reads both files and compares their
    SHA-256 digests, so a truncated or partial copy fails loudly here
    instead of silently passing a broken image to the judge.
"""

import hashlib
import os
import shutil
import sys

# The image itself (what the judge sees):
#   A newspaper front page, "THE WORLD IN ONE DAY", for Thursday
#   26 November 2026: a giant serif date title, a strip of six big
#   numbers (60 MPH, 100th, STOXX +1.6%, MSCI +0.4%, 5 aircraft,
#   13/13 Bogor), a region bar, a "THE DAY IN UTC" strip, three hero
#   columns (Macy's 100th parade postponed, Hormuz tanker mine claim,
#   markets rebound), ten picture cards, a dotted world map with ten
#   numbered pins, an ALSO column, a red-bordered DATE CHECK box listing
#   five stories that are NOT 26 November news, a HOW SURE legend
#   (C = confirmed, R = reported, CL = claim), and a source footer.
#   36 stories in total across six regions. Every story carries its
#   C / R / CL tag and its source. Nothing in the image is fetched from
#   the network at run time: the PNG is already in this repository.
#
# PNG magic bytes, checked before the copy so a corrupt or swapped
# file is caught here rather than at the gate.
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def sha256_of(path):
    """Return the hex SHA-256 digest of the file at path."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    dst = os.path.join(out_dir, "entry.png")

    if not os.path.isfile(src):
        print("entry.png missing next to main.py", file=sys.stderr)
        return 1

    with open(src, "rb") as handle:
        magic = handle.read(len(PNG_MAGIC))
    if magic != PNG_MAGIC:
        print("entry.png is not a PNG file", file=sys.stderr)
        return 1

    os.makedirs(out_dir, exist_ok=True)

    # Direct copy: the destination keeps a world-readable mode.
    shutil.copyfile(src, dst)
    os.chmod(dst, 0o644)

    # Verify the copy byte for byte before reporting success.
    src_hash = sha256_of(src)
    dst_hash = sha256_of(dst)
    if src_hash != dst_hash:
        print("copy mismatch: %s != %s" % (src_hash, dst_hash),
              file=sys.stderr)
        return 1

    size = os.path.getsize(dst)
    if size > 1048576:
        print("entry.png over 1 MiB: %d bytes" % size, file=sys.stderr)
        return 1

    mode = oct(os.stat(dst).st_mode & 0o777)
    print("wrote %s (%d bytes, sha256 %s, mode %s)"
          % (dst, size, dst_hash, mode))
    return 0


if __name__ == "__main__":
    sys.exit(main())
