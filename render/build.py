import json, math, random, glob, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
from moviepy import (VideoFileClip, ImageClip, VideoClip, CompositeVideoClip,
                      concatenate_videoclips, AudioFileClip, CompositeAudioClip,
                      afx)

random.seed(7)

ROOT = "/home/user/video-editing-scratch"
SB = json.load(open(f"{ROOT}/storyboard/storyboard.json"))
W, H, FPS = SB["canvas"]["w"], SB["canvas"]["h"], SB["canvas"]["fps"]
TRIM_START = SB["source"]["trim_start"]
BRAND_YELLOW = (0xEF, 0xDA, 0x50)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)

HEADLINE_FONT_PATH = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
CAPTION_FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

CORE = f"{ROOT}/render/work/core_talking_head.mp4"

HOOK_VARIANT = os.environ.get("HOOK_VARIANT", SB["default_hook_variant"])
HOOK_TEXT = next(h["text"] for h in SB["hook_variants"] if h["id"] == HOOK_VARIANT)

def rel(t):
    """convert absolute storyboard time -> time relative to trimmed clip"""
    return t - TRIM_START

# ---------- text rendering helpers ----------

def condensed_font(path, size, squeeze=0.80):
    return ImageFont.truetype(path, size), squeeze

def draw_condensed_text(draw_img_size, text, font_path, size, squeeze, fill, stroke_fill=None, stroke_width=0, align="center", line_spacing=1.05):
    """Render multi-line text to an RGBA image, horizontally squeezed to fake a condensed cut, then return the RGBA numpy-ready image sized to draw_img_size (canvas), text centered."""
    font = ImageFont.truetype(font_path, size)
    lines = text.split("\n")
    # measure at full (unsqueezed) width first
    tmp = Image.new("RGBA", (10, 10))
    td = ImageDraw.Draw(tmp)
    ascent, descent = font.getmetrics()
    line_h = (ascent + descent) * line_spacing
    line_widths = []
    max_w = 0
    for ln in lines:
        bbox = td.textbbox((0, 0), ln, font=font, stroke_width=stroke_width)
        w = bbox[2] - bbox[0]
        line_widths.append(w)
        max_w = max(max_w, w)
    pad = stroke_width + 10
    canvas_w = max_w + pad * 2
    canvas_h = int(line_h * len(lines)) + pad * 2
    layer = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    y = pad
    for ln, w in zip(lines, line_widths):
        x = pad + (max_w - w) / 2 if align == "center" else pad
        ld.text((x, y), ln, font=font, fill=fill, stroke_width=stroke_width, stroke_fill=stroke_fill)
        y += line_h
    # squeeze horizontally to simulate condensed cut
    squeezed = layer.resize((max(1, int(canvas_w * squeeze)), canvas_h), Image.LANCZOS)
    out = Image.new("RGBA", draw_img_size, (0, 0, 0, 0))
    ox = (draw_img_size[0] - squeezed.width) // 2
    oy = (draw_img_size[1] - squeezed.height) // 2
    out.alpha_composite(squeezed, (ox, oy))
    return out

def wrap_words(words, font, max_width, spacing):
    lines, cur, cur_w = [], [], 0
    for w in words:
        ww = font.getlength(w["text"] + " ")
        if cur and cur_w + ww > max_width:
            lines.append(cur)
            cur, cur_w = [], 0
        cur.append(w)
        cur_w += ww
    if cur:
        lines.append(cur)
    return lines

def render_karaoke_frame(words, t_abs, size=54, max_width=920, canvas_size=(W, H), y_frac=0.80,
                          active_color=BRAND_YELLOW, upcoming_color=WHITE, stroke_width=6,
                          align="center", x_center=None):
    font = ImageFont.truetype(CAPTION_FONT_PATH, size)
    lines = wrap_words(words, font, max_width, 14)
    layer = Image.new("RGBA", canvas_size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    line_h = size * 1.3
    total_h = line_h * len(lines)
    top = canvas_size[1] * y_frac - total_h / 2
    cx = x_center if x_center is not None else canvas_size[0] / 2
    for li, line in enumerate(lines):
        widths = [font.getlength(w["text"]) for w in line]
        space_w = font.getlength(" ")
        total_w = sum(widths) + space_w * (len(line) - 1)
        x = (cx - total_w / 2) if align == "center" else (cx - max_width / 2)
        y = top + li * line_h
        for w, ww in zip(line, widths):
            spoken = t_abs >= w["start"]
            color = active_color if spoken else upcoming_color
            draw.text((x, y), w["text"], font=font, fill=color,
                      stroke_width=stroke_width, stroke_fill=(0, 0, 0, 255))
            x += ww + space_w
    return layer

# ---------- image / photo helpers ----------

def load_broll_photo_pool():
    paths = sorted(glob.glob(f"{ROOT}/broll/*.jpg")) + sorted(glob.glob(f"{ROOT}/broll/*.jpeg"))
    return paths

def load_broll_video_pool():
    return sorted(glob.glob(f"{ROOT}/broll/*.MOV")) + sorted(glob.glob(f"{ROOT}/broll/*.mov"))

def polaroid(photo_path, target_w, target_h, border=34, bottom_border=110, rotation=0):
    img = Image.open(photo_path).convert("RGB")
    img = ImageOps.exif_transpose(img)
    # cover-crop to target aspect
    tw, th = target_w - border * 2, target_h - border - bottom_border
    src_ratio = img.width / img.height
    dst_ratio = tw / th
    if src_ratio > dst_ratio:
        new_h = img.height
        new_w = int(new_h * dst_ratio)
        x0 = (img.width - new_w) // 2
        img = img.crop((x0, 0, x0 + new_w, img.height))
    else:
        new_w = img.width
        new_h = int(new_w / dst_ratio)
        y0 = (img.height - new_h) // 2
        img = img.crop((0, y0, img.width, y0 + new_h))
    img = img.resize((tw, th), Image.LANCZOS)
    frame = Image.new("RGB", (target_w, target_h), (250, 249, 245))
    frame.paste(img, (border, border))
    frame_rgba = frame.convert("RGBA")
    if rotation:
        frame_rgba = frame_rgba.rotate(rotation, expand=True, resample=Image.BICUBIC)
    # drop shadow
    shadow = Image.new("RGBA", (frame_rgba.width + 60, frame_rgba.height + 60), (0, 0, 0, 0))
    sh_shape = Image.new("RGBA", frame_rgba.size, (0, 0, 0, 160))
    shadow.paste(sh_shape, (30, 34), frame_rgba.split()[-1])
    shadow = shadow.filter(ImageFilter.GaussianBlur(18))
    shadow.alpha_composite(frame_rgba, (30, 30))
    return shadow

# ---------- card builders ----------

def build_hook_card():
    c = json.loads(json.dumps(next(cd for cd in SB["cards"] if cd["id"] == "hook")))
    dur = c["end"] - c["start"]
    pip_clip = (VideoFileClip(CORE)
                .subclipped(rel(c["start"]), rel(c["end"])))
    pip_w = int(W * c["pip_scale"])
    pip_h = int(pip_w * pip_clip.h / pip_clip.w)
    pip_clip = pip_clip.resized(width=pip_w)
    margin = 36
    pip_pos = (W - pip_w - margin, H - pip_h - margin)

    def bg_frame(t):
        img = Image.new("RGB", (W, H), BRAND_YELLOW)
        d = ImageDraw.Draw(img)
        for i in range(0, W + H, 46):
            d.line([(i, 0), (0, i)], fill=(0xE3, 0xC9, 0x30), width=2)
        return np.array(img)

    bg = VideoClip(frame_function=bg_frame, duration=dur)

    def pip_border_frame(t):
        img = Image.new("RGBA", (pip_w + 16, pip_h + 16), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, pip_w + 15, pip_h + 15], outline=WHITE, width=8)
        return np.array(img)

    border = VideoClip(frame_function=pip_border_frame, duration=dur, is_mask=False).with_position(
        (pip_pos[0] - 8, pip_pos[1] - 8))

    def headline_frame(t):
        scale = min(1.0, t / 0.28)
        ease = 1 - (1 - scale) ** 3
        size = int(120 * (0.85 + 0.15 * ease))
        layer = draw_condensed_text((W, int(H * 0.5)), HOOK_TEXT, HEADLINE_FONT_PATH, size, 0.80,
                                     fill=BLACK, stroke_fill=None, stroke_width=0)
        return np.array(layer)

    headline = VideoClip(frame_function=headline_frame, duration=dur).with_position(("center", int(H * 0.10)))

    caption_max_w = pip_pos[0] - 80
    caption_cx = 40 + caption_max_w / 2

    def caption_frame(t):
        return np.array(render_karaoke_frame(c["words"], c["start"] + t, size=44, y_frac=0.50,
                                              max_width=caption_max_w, align="left", x_center=caption_cx,
                                              active_color=(30, 30, 30), upcoming_color=(110, 100, 60),
                                              stroke_width=0))

    caption = VideoClip(frame_function=caption_frame, duration=dur)

    comp = CompositeVideoClip([bg, headline, caption, border, pip_clip.with_position(pip_pos)], size=(W, H))
    comp = comp.with_duration(dur)
    comp.audio = None
    return comp


def zoom_resize_fn(t, dur, z0=1.0, z1=1.10):
    z = z0 + (z1 - z0) * (t / dur if dur > 0 else 0)
    return z


def build_talking_head_card(card, zoom_range=(1.0, 1.0)):
    dur = card["end"] - card["start"]
    clip = VideoFileClip(CORE).subclipped(rel(card["start"]), rel(card["end"]))
    z0, z1 = zoom_range
    clip = clip.resized(lambda t: zoom_resize_fn(t, dur, z0, z1)).with_position(("center", "center"))

    def caption_frame(t):
        return np.array(render_karaoke_frame(card["words"], card["start"] + t))

    caption = VideoClip(frame_function=caption_frame, duration=dur)
    comp = CompositeVideoClip([clip, caption], size=(W, H)).with_duration(dur)
    return comp


def ken_burns_photo_clip(photo_path, dur, rotation, zoom0=1.0, zoom1=1.12):
    img = polaroid(photo_path, int(W * 0.86), int(H * 0.62), rotation=rotation)

    def frame(t):
        z = zoom0 + (zoom1 - zoom0) * (t / dur if dur > 0 else 0)
        w = int(img.width * z)
        h = int(img.height * z)
        resized = img.resize((w, h), Image.LANCZOS)
        canvas = Image.new("RGBA", (W, H), (18, 18, 18, 255))
        ox = (W - w) // 2
        oy = (H - h) // 2
        canvas.alpha_composite(resized, (ox, oy))
        return np.array(canvas.convert("RGB"))

    return VideoClip(frame_function=frame, duration=dur)


def build_broll_photos_card(card):
    dur = card["end"] - card["start"]
    pool = load_broll_photo_pool()
    chosen = random.sample(pool, min(card.get("broll_count", 2), len(pool)))
    n = len(chosen)
    seg = dur / n
    clips = []
    for i, p in enumerate(chosen):
        rot = random.choice([-4, -3, 3, 4])
        pc = ken_burns_photo_clip(p, seg, rot).with_start(i * seg)
        clips.append(pc)
    bg = CompositeVideoClip(clips, size=(W, H)).with_duration(dur)

    def caption_frame(t):
        return np.array(render_karaoke_frame(card["words"], card["start"] + t))

    caption = VideoClip(frame_function=caption_frame, duration=dur)
    comp = CompositeVideoClip([bg, caption], size=(W, H)).with_duration(dur)
    return comp


def build_broll_video_card_photo_fallback(card):
    """Used only if no b-roll video clips are available yet — full-bleed cover-fit photo, gentle zoom, no polaroid frame."""
    dur = card["end"] - card["start"]
    pool = load_broll_photo_pool()
    used = set()
    photos_json_path = f"{ROOT}/storyboard/.used_photo_for_c.txt"
    if os.path.exists(photos_json_path):
        used = set(open(photos_json_path).read().split("\n"))
    remaining = [p for p in pool if p not in used] or pool
    path = random.choice(remaining)
    img = Image.open(path).convert("RGB")
    img = ImageOps.exif_transpose(img)
    scale = max(W / img.width, H / img.height)
    img = img.resize((int(img.width * scale), int(img.height * scale)), Image.LANCZOS)
    x0 = (img.width - W) // 2
    y0 = (img.height - H) // 2
    img = img.crop((x0, y0, x0 + W, y0 + H))

    def frame(t):
        z = 1.0 + 0.06 * (t / dur if dur > 0 else 0)
        w, h = int(W * z), int(H * z)
        r = img.resize((w, h), Image.LANCZOS)
        ox, oy = (w - W) // 2, (h - H) // 2
        return np.array(r.crop((ox, oy, ox + W, oy + H)))

    bg = VideoClip(frame_function=frame, duration=dur)

    def caption_frame(t):
        return np.array(render_karaoke_frame(card["words"], card["start"] + t))

    caption = VideoClip(frame_function=caption_frame, duration=dur)
    comp = CompositeVideoClip([bg, caption], size=(W, H)).with_duration(dur)
    comp.audio = None
    return comp


def build_broll_video_card(card):
    dur = card["end"] - card["start"]
    pool = load_broll_video_pool()
    if not pool:
        return build_broll_video_card_photo_fallback(card)
    path = random.choice(pool)
    src = VideoFileClip(path)
    src_dur = min(src.duration, dur)
    start_at = 0 if src.duration <= dur else random.uniform(0, src.duration - dur)
    clip = src.subclipped(start_at, start_at + min(dur, src.duration - start_at))
    # cover-fit into 1080x1920
    scale = max(W / clip.w, H / clip.h)
    clip = clip.resized(scale).with_position("center")
    if clip.duration < dur:
        clip = clip.with_effects([])  # leave shorter; will pad below
    bg = CompositeVideoClip([clip], size=(W, H)).with_duration(dur)

    def caption_frame(t):
        return np.array(render_karaoke_frame(card["words"], card["start"] + t))

    caption = VideoClip(frame_function=caption_frame, duration=dur)
    comp = CompositeVideoClip([bg, caption], size=(W, H)).with_duration(dur)
    comp.audio = None
    return comp


def build_outro_card():
    c = next(cd for cd in SB["cards"] if cd["id"] == "outro")
    dur = c["end"] - c["start"]
    last_frame = VideoFileClip(CORE).get_frame(rel(SB["cards"][-2]["end"]) - 0.02)
    freeze = ImageClip(last_frame).with_duration(dur)

    def endcard_frame(t):
        scale = min(1.0, t / 0.3)
        ease = 1 - (1 - scale) ** 3
        alpha = ease
        size = 110
        text_layer = draw_condensed_text((W, int(H * 0.4)), c["endcard"]["text"], HEADLINE_FONT_PATH, size, 0.80,
                                          fill=BRAND_YELLOW, stroke_fill=BLACK, stroke_width=6)
        arr = np.array(text_layer).astype(np.float32)
        arr[..., 3] *= alpha
        return Image.fromarray(arr.astype(np.uint8))

    def endcard_rgba(t):
        return np.array(endcard_frame(t))

    endcard = VideoClip(frame_function=endcard_rgba, duration=dur).with_position(("center", int(H * 0.30)))

    def dim_frame(t):
        a = min(0.55, t / 0.3 * 0.55)
        img = Image.new("RGBA", (W, H), (0, 0, 0, int(255 * a)))
        return np.array(img)

    dim = VideoClip(frame_function=dim_frame, duration=dur)

    comp = CompositeVideoClip([freeze, dim, endcard], size=(W, H)).with_duration(dur)
    comp.audio = None
    return comp


def main():
    cards_json = {c["id"]: c for c in SB["cards"]}
    card_order = ["hook", "b1", "b2", "b3", "c_broll_photos", "d_broll_connection", "outro"]

    clips = []
    clips.append(build_hook_card())
    clips.append(build_talking_head_card(cards_json["b1"], (1.0, 1.06)))
    clips.append(build_talking_head_card(cards_json["b2"], (1.06, 1.10)))
    clips.append(build_talking_head_card(cards_json["b3"], (1.10, 1.10)))
    clips.append(build_broll_photos_card(cards_json["c_broll_photos"]))
    clips.append(build_broll_video_card(cards_json["d_broll_connection"]))
    clips.append(build_outro_card())

    # Each card was cut tightly to its own words, so the concatenated video has
    # no dead-air gaps between phrases (jump-cut pacing). The dialogue track
    # and every SFX cue must be built against these same real (gapless) card
    # boundaries, NOT the original storyboard timestamps, or captions/VO drift
    # out of sync after the first cut.
    durations = [c.duration for c in clips]
    starts = [0.0]
    for d in durations[:-1]:
        starts.append(starts[-1] + d)
    card_start = dict(zip(card_order, starts))
    card_dur = dict(zip(card_order, durations))

    final = concatenate_videoclips(clips, method="compose")
    final = final.with_fps(FPS)
    total_dur = final.duration

    # ---- audio ----
    dialogue_segments = []
    for cid in card_order[:-1]:  # outro has no source audio (past end of CORE)
        c = cards_json[cid]
        seg = AudioFileClip(CORE).subclipped(rel(c["start"]), rel(c["end"])).with_start(card_start[cid])
        dialogue_segments.append(seg)

    music = AudioFileClip(f"{ROOT}/sfx/music_bed.mp3")
    music = music.with_effects([afx.AudioLoop(duration=total_dur), afx.MultiplyVolume(0.11)])

    def sfx_clip(name, start, vol=0.9):
        a = AudioFileClip(f"{ROOT}/sfx/{name}.mp3")
        a = a.with_effects([afx.MultiplyVolume(vol)]).with_start(max(0.0, start))
        return a

    sfx_layers = [
        sfx_clip("film_advance", card_start["hook"], 0.8),
        sfx_clip("whoosh_transition", card_start["b1"] - 0.05, 0.9),
        sfx_clip("shutter_click", card_start["c_broll_photos"], 1.0),
        sfx_clip("shutter_click", card_start["c_broll_photos"] + card_dur["c_broll_photos"] / 2, 1.0),
        sfx_clip("soft_swipe", card_start["d_broll_connection"] - 0.05, 0.9),
        sfx_clip("whoosh_transition", card_start["outro"] - 0.02, 0.7),
        sfx_clip("outro_stinger", card_start["outro"] + 0.25, 1.0),
    ]

    audio = CompositeAudioClip([music] + dialogue_segments + sfx_layers).with_duration(total_dur)
    final.audio = audio

    out_path = f"{ROOT}/render/draft_v1_{HOOK_VARIANT}.mp4"
    final.write_videofile(out_path, fps=FPS, codec="libx264", audio_codec="aac",
                           preset="medium", threads=4, bitrate="6M")
    print("WROTE", out_path)


if __name__ == "__main__":
    main()
