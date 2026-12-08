#!/usr/bin/env python3
"""Build video.mp4 for the Astral Age pilot (make.fun bounty).

Assembles 8 original 9:16 scene images (scenes/scene1.webp .. scene8.webp)
into a 55.8 s vertical video (1080x1920, 30 fps, H.264 + AAC):

- each scene plays for 7.5 s with a slow Ken Burns zoom (1.00 -> 1.10),
- 0.6 s crossfades join the scenes (7 fades),
- an original ambient pad (synthesised sine chord, no borrowed music)
  runs underneath, fading in and out,
- the series title "ASTRAL AGE" fades in over the final shot.

Also writes keyframes.jpg with the exact commands from the kit RULES.txt
(the 8-still sheet the judge sees).

Run:  python3 make_video.py        (needs ffmpeg/ffprobe on PATH)
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCENES = [os.path.join(HERE, "scenes", f"scene{i}.webp") for i in range(1, 9)]
VIDEO = os.path.join(HERE, "video.mp4")
SHEET = os.path.join(HERE, "keyframes.jpg")

SHOT = 7.5          # seconds per scene
FADE = 0.6          # crossfade seconds
FPS = 30
W, H = 1080, 1920
TOTAL = 8 * SHOT - 7 * FADE   # 55.8 s
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def build_video():
    cmd = ["ffmpeg", "-v", "error", "-y"]
    for scene in SCENES:
        cmd += ["-framerate", "1", "-loop", "1", "-t", "1", "-i", scene]
    # Original ambient pad: a slow C-major-add9 chord of pure sines with
    # gentle amplitude drift, plus a faint high shimmer. No borrowed audio.
    pad = (
        "0.18*sin(2*PI*130.81*t)*(0.75+0.25*sin(2*PI*0.07*t))"
        "+0.15*sin(2*PI*196.00*t)*(0.75+0.25*sin(2*PI*0.09*t+1))"
        "+0.12*sin(2*PI*246.94*t)"
        "+0.10*sin(2*PI*329.63*t)*(0.75+0.25*sin(2*PI*0.05*t+2))"
        "+0.03*sin(2*PI*1046.50*t)*(0.6+0.4*sin(2*PI*0.13*t))"
    )
    cmd += ["-f", "lavfi", "-i",
            f"aevalsrc='{pad}':duration={TOTAL}:sample_rate=48000"]

    parts = []
    for i in range(8):
        parts.append(
            f"[{i}:v]scale=1296:2304,"
            f"zoompan=z='min(zoom+0.00044,1.10)':x='iw/2-(iw/zoom/2)':"
            f"y='ih/2-(ih/zoom/2)':d=225:s={W}x{H}:fps={FPS},"
            f"format=yuv420p,settb=AVTB[v{i}]"
        )
    prev, dur = "v0", SHOT
    for k in range(1, 8):
        off = dur - FADE
        parts.append(
            f"[{prev}][v{k}]xfade=transition=fade:duration={FADE}:"
            f"offset={off:.1f}[x{k}]"
        )
        prev, dur = f"x{k}", dur + SHOT - FADE
    # Series title over the final shot (fades in at 50 s, out at the end).
    title_in, title_out = 50.0, TOTAL
    parts.append(
        f"[{prev}]drawtext=fontfile={FONT}:text='ASTRAL AGE':fontsize=120:"
        f"fontcolor=0xFFE9A8:borderw=3:bordercolor=black@0.6:"
        f"x=(w-text_w)/2:y=180:"
        f"alpha='if(lt(t,{title_in}),0,if(lt(t,{title_in + 1}),(t-{title_in}),"
        f"if(gt(t,{title_out - 1}),({title_out}-t),1)))',"
        f"drawtext=fontfile={FONT}:text='A PILOT IN STARLIGHT':fontsize=44:"
        f"fontcolor=white:borderw=2:bordercolor=black@0.6:"
        f"x=(w-text_w)/2:y=340:"
        f"alpha='if(lt(t,{title_in + 0.6}),0,if(lt(t,{title_in + 1.6}),"
        f"(t-{title_in + 0.6}),if(gt(t,{title_out - 1}),({title_out}-t),1)))'"
        f"[vout]"
    )
    parts.append(
        f"[8:a]aecho=0.8:0.7:60:0.25,afade=t=in:st=0:d=2,"
        f"afade=t=out:st={TOTAL - 3:.1f}:d=3[aout]"
    )
    cmd += ["-filter_complex", ";".join(parts),
            "-map", "[vout]", "-map", "[aout]",
            "-c:v", "libx264", "-crf", "20", "-preset", "medium",
            "-pix_fmt", "yuv420p", "-r", str(FPS),
            "-c:a", "aac", "-b:a", "128k",
            "-movflags", "+faststart", "-t", f"{TOTAL:.1f}", VIDEO]
    subprocess.run(cmd, check=True)
    print("wrote", VIDEO)


def build_sheet():
    # Exactly the commands from the kit RULES.txt.
    script = f"""D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 video.mp4)
for i in 0 1 2 3 4 5 6 7; do
  T=$(awk -v i=$i -v d="$D" 'BEGIN {{ printf "%.3f", (i + 0.5) * d / 8 }}')
  ffmpeg -v error -y -ss "$T" -i video.mp4 -frames:v 1 \\
    -vf "scale=248:441:force_original_aspect_ratio=decrease,pad=248:441:(ow-iw)/2:(oh-ih)/2:black" still-$i.png
done
ffmpeg -v error -y -i still-%d.png -vf "tile=4x2:padding=4:color=black" -frames:v 1 -q:v 3 keyframes.jpg
"""
    subprocess.run(["bash", "-c", script], cwd=HERE, check=True)
    for i in range(8):
        os.remove(os.path.join(HERE, f"still-{i}.png"))
    print("wrote", SHEET)


if __name__ == "__main__":
    for scene in SCENES:
        if not os.path.exists(scene):
            sys.exit(f"missing scene image: {scene}")
    build_video()
    build_sheet()
