# extract_frames.py
# pulls evenly spaced frames from a video and adds label rows to labels.csv.
# needs ffmpeg and ffprobe installed.
#
# run: python3 scripts/extract_frames.py VIDEO FILM_NAME --split train --label 3d
#   example: python3 scripts/extract_frames.py ~/Downloads/bbb.mp4 big_buck_bunny
#
# labels: --label 3d (default), 2d, or cel_shading. only that flag is set to 1.

import argparse
import csv
import os
import subprocess

COLUMNS = ["filename", "source_film", "split", "2d", "3d", "cel_shading", "notes"]


def get_duration(video):
    # video length in seconds, read with ffprobe
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video],
        capture_output=True, text=True, check=True,
    )
    return float(out.stdout.strip())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("film", help="short name, used as folder and source_film")
    ap.add_argument("--split", default="train", choices=["train", "val", "test"])
    ap.add_argument("--label", default="3d", choices=["2d", "3d", "cel_shading"])
    ap.add_argument("--root", default=".", help="project root folder")
    ap.add_argument("--every", type=float, default=10, help="seconds between frames")
    ap.add_argument("--skip-start", type=float, default=15, help="seconds skipped at the start (titles)")
    ap.add_argument("--skip-end", type=float, default=120, help="seconds skipped at the end (credits)")
    ap.add_argument("--width", type=int, default=1280)
    args = ap.parse_args()

    img_dir = os.path.join(args.root, "data", "training", "images", args.film)
    csv_path = os.path.join(args.root, "data", "training", "labels", "labels.csv")
    os.makedirs(img_dir, exist_ok=True)
    os.makedirs(os.path.dirname(csv_path), exist_ok=True)

    # filenames already in the csv, so reruns don't add duplicates
    known = set()
    if os.path.exists(csv_path):
        with open(csv_path, newline="", encoding="utf-8") as f:
            known = {row["filename"] for row in csv.DictReader(f)}

    duration = get_duration(args.video)
    end = duration - args.skip_end
    flags = {"2d": 0, "3d": 0, "cel_shading": 0}
    flags[args.label] = 1

    rows = []
    t = args.skip_start
    n = 1
    while t < end:
        fname = f"{args.film}_{n:04d}.jpg"
        path = os.path.join(img_dir, fname)
        # fast seek before the input, then grab a single frame
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-ss", str(t), "-i", args.video,
             "-frames:v", "1", "-vf", f"scale={args.width}:-2", "-q:v", "2", path],
            check=True,
        )
        if fname not in known:
            rows.append({"filename": fname, "source_film": args.film, "split": args.split,
                         **flags, "notes": ""})
        t += args.every
        n += 1

    new_file = not os.path.exists(csv_path)
    with open(csv_path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        if new_file:
            w.writeheader()
        w.writerows(rows)

    print(f"saved {n - 1} frames to {img_dir}")
    print(f"added {len(rows)} rows to {csv_path}")


main()
