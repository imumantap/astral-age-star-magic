import argparse
import os
import shutil
import sys

# Hand in the sheet of stills: copy keyframes.jpg to /output/entry.png
# (or $MAKEFUN_OUTPUT_DIR, or --output) and print the path, per the kit
# RULES.txt. Before handing it in, check the sheet actually exists and
# is a complete JPEG, so a missing or truncated file fails loudly here
# instead of silently submitting a broken entry.
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "keyframes.jpg")


def fail(message):
    print(f"main.py: error: {message}", file=sys.stderr)
    sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description="Hand in keyframes.jpg as the entry image."
    )
    parser.add_argument(
        "--output",
        default=None,
        help="where to write the entry image "
        "(default: $MAKEFUN_OUTPUT_DIR/entry.png, else /output/entry.png)",
    )
    args = parser.parse_args()

    if not os.path.isfile(SRC):
        fail(
            f"{SRC} is missing — rebuild it first with: python3 make_video.py"
        )
    with open(SRC, "rb") as f:
        head = f.read(2)
        f.seek(-2, os.SEEK_END)
        tail = f.read(2)
    if head != b"\xff\xd8" or tail != b"\xff\xd9":
        fail(
            f"{SRC} is not a complete JPEG (bad start/end markers) — "
            "rebuild it first with: python3 make_video.py"
        )

    out = args.output or os.path.join(
        os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"), "entry.png"
    )
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    shutil.copyfile(src=SRC, dst=out)
    if os.path.getsize(out) != os.path.getsize(SRC):
        fail(f"copy to {out} is incomplete — please retry")
    print(f"{out} ({os.path.getsize(out)} bytes)")


if __name__ == "__main__":
    main()
