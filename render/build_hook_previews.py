import sys, os
sys.path.insert(0, "/home/user/video-editing-scratch/render")
import build
from moviepy import AudioFileClip

ROOT = build.ROOT
cards_json = {c["id"]: c for c in build.SB["cards"]}

for variant in ["A", "B", "C"]:
    os.environ["HOOK_VARIANT"] = variant
    import importlib
    importlib.reload(build)
    clip = build.build_hook_card()
    dialogue = AudioFileClip(build.CORE).subclipped(0, clip.duration)
    clip.audio = dialogue
    out = f"{ROOT}/render/hook_preview_{variant}.mp4"
    clip.write_videofile(out, fps=build.FPS, codec="libx264", audio_codec="aac", preset="medium", threads=2, bitrate="4M", logger=None)
    print("wrote", out)
