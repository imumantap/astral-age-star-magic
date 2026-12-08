import os
import shutil

# Hand in the sheet of stills: copy keyframes.jpg to /output/entry.png
# (or $MAKEFUN_OUTPUT_DIR) and print the path, per the kit RULES.txt.
src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "keyframes.jpg")
out = os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"), "entry.png")
os.makedirs(os.path.dirname(out), exist_ok=True)
shutil.copyfile(src, out)
print(out)
