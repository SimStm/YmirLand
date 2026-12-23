"""Films a real area being built in Unity by the YmirLand package, for the tutorial "From the map to Unity".

Usage: python scripts/real_grid.py 37.7976 -122.4244 37.8066 -122.4130 --zoom 16 --elevation usgs3dep --imagery naip --detail 2 --size 1025 --photo-trees --out TutorialCity
       python scripts/tutorials/unity_film.py <Unity executable> [TutorialCity]
Writes out/<name>/Clips/{terrain,roads,buildings,trees,street}.mp4 (1920 x 1080, 60 frames per second)."""
import shutil
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[2]
work = root / "out" / (sys.argv[2] if len(sys.argv) > 2 else "TutorialCity")
shutil.copyfile(root / "scripts/tutorials/TutorialFilm.cs", work / "Check/Assets/Editor/TutorialFilm.cs")
shutil.copytree(root / "engine/unity", work / "Fixture/unity/Package", dirs_exist_ok=True)
log = work / "film.log"
subprocess.run([sys.argv[1], "-batchmode", "-projectPath", str(work / "Check"), "-executeMethod", "TutorialFilm.Run", "-quit", "-logFile", str(log)])
if "YMIR_FILM_DONE" not in log.read_text("utf8", "replace"):
    sys.exit(f"Unity did not finish: {log}")
(work / "Clips").mkdir(exist_ok=True)
for folder in (work / "Frames").iterdir():
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "60", "-i", str(folder / "%04d.jpg"), "-c:v", "h264_nvenc", "-preset", "p6", "-rc", "vbr", "-cq", "18", "-b:v", "0",
                    "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(work / "Clips" / (folder.name + ".mp4"))], check=True)
    print(folder.name, len(list(folder.glob("*.jpg"))), "frames")
