#!/usr/bin/env python3
"""
App Store Slide Image Generator (1284 x 2778 - 6.5" iPhone Display)
Generates 4 App Store promotional slide images for:
  - mobile_app/Agri_English (農業英語ドリル)
  - mobile_app/medical_english (医療英語ドリル)

Guarantees:
  - Screenshots are kept 100% authentic and unedited inside a sleek titanium iPhone frame.
  - High-resolution (1284 x 2778) layout accepted by App Store Connect.
  - Crisp Japanese typography with width checks to prevent clipping.
"""

import math
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from generate_appstore_marketing_assets import create_gradient_bg

FONT_HEAVY = "/System/Library/Fonts/ヒラギノ角ゴシック W8.ttc"
FONT_BOLD = "/System/Library/Fonts/ヒラギノ角ゴシック W7.ttc"
FONT_MEDIUM = "/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc"

CANVAS_W = 1284
CANVAS_H = 2778
SCREEN_ASPECT = 1284 / 2778


def lf(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


def draw_pill_badge(
    draw, x, y, text, font, fill_color, text_color, border_color, dot_color=None
):
    bbox = font.getbbox(text)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    dot_space = 34 if dot_color else 0
    px, py = 32, 16
    w = tw + px * 2 + dot_space
    h = th + py * 2 + 4

    draw.rounded_rectangle(
        [(x, y), (x + w, y + h)],
        radius=h // 2,
        fill=fill_color,
        outline=border_color,
        width=2,
    )
    tx = x + px
    if dot_color:
        dot_r = 8
        dot_cy = y + h // 2
        dot_cx = x + px + dot_r
        draw.ellipse(
            [(dot_cx - dot_r, dot_cy - dot_r), (dot_cx + dot_r, dot_cy + dot_r)],
            fill=dot_color,
        )
        tx += dot_space

    # Vertically center text inside pill using bbox offset
    text_y = y + (h - th) // 2 - bbox[1]
    draw.text((tx, text_y), text, font=font, fill=text_color)
    return w, h


def render_phone_hires(
    screenshot_path,
    target_device_h,
    tilt_deg,
    shadow_blur=48,
    shadow_opacity=150,
):
    """Build a high-res tilted titanium iPhone frame around the raw screenshot."""
    theta = math.radians(abs(tilt_deg))
    cos_t = abs(math.cos(theta))
    sin_t = abs(math.sin(theta))

    sp = shadow_blur * 2
    canvas_pad = 90
    bezel = 22
    metal = 6
    pad = bezel + metal
    overhead = pad * 2 + canvas_pad * 2

    rhs = target_device_h - 2 * sp - overhead * (cos_t + sin_t)
    sc_h = max(400, int(rhs / (cos_t + SCREEN_ASPECT * sin_t)))
    sc_w = int(sc_h * SCREEN_ASPECT)

    sc = (
        Image.open(screenshot_path)
        .convert("RGB")
        .resize((sc_w, sc_h), Image.Resampling.LANCZOS)
        .convert("RGBA")
    )

    corner_r = int(sc_w * 0.135)
    fw = sc_w + pad * 2
    fh = sc_h + pad * 2
    cw = fw + canvas_pad * 2
    ch = fh + canvas_pad * 2

    frame = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(frame)
    fx = canvas_pad
    fy = canvas_pad

    # Hardware buttons (right power button + left mute/volume buttons)
    d.rounded_rectangle(
        [(fx + fw - 4, fy + int(fh * 0.22)), (fx + fw + 8, fy + int(fh * 0.35))],
        radius=5,
        fill=(78, 86, 102, 255),
    )
    d.rounded_rectangle(
        [(fx - 8, fy + int(fh * 0.13)), (fx + 4, fy + int(fh * 0.18))],
        radius=5,
        fill=(78, 86, 102, 255),
    )
    d.rounded_rectangle(
        [(fx - 8, fy + int(fh * 0.20)), (fx + 4, fy + int(fh * 0.28))],
        radius=5,
        fill=(78, 86, 102, 255),
    )
    d.rounded_rectangle(
        [(fx - 8, fy + int(fh * 0.30)), (fx + 4, fy + int(fh * 0.38))],
        radius=5,
        fill=(78, 86, 102, 255),
    )

    # Outer titanium rim & inner black bezel
    d.rounded_rectangle(
        [(fx, fy), (fx + fw, fy + fh)],
        radius=corner_r,
        fill=(32, 37, 49, 255),
        outline=(118, 128, 148, 255),
        width=4,
    )
    d.rounded_rectangle(
        [(fx + metal, fy + metal), (fx + fw - metal, fy + fh - metal)],
        radius=max(10, corner_r - metal),
        fill=(8, 10, 14, 255),
    )

    # Paste raw screenshot with rounded screen corners
    sx = fx + pad
    sy = fy + pad
    scr_mask = Image.new("L", (sc_w, sc_h), 0)
    smd = ImageDraw.Draw(scr_mask)
    smd.rounded_rectangle(
        [(0, 0), (sc_w, sc_h)], radius=max(8, corner_r - pad), fill=255
    )
    frame.paste(sc, (sx, sy), scr_mask)

    if tilt_deg != 0:
        frame = frame.rotate(tilt_deg, Image.Resampling.BICUBIC, expand=True)

    # Drop shadow composited cleanly via alpha_composite
    frame_alpha = frame.split()[3]
    w2 = frame.width + sp * 2
    h2 = frame.height + sp * 2

    shadow_layer = Image.new("RGBA", (w2, h2), (0, 0, 0, 0))
    shadow_fill = Image.new("RGBA", frame.size, (0, 0, 0, shadow_opacity))
    shadow_layer.paste(
        shadow_fill,
        (sp + int(tilt_deg * 2.5), sp + int(shadow_blur * 0.5)),
        frame_alpha,
    )
    shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(shadow_blur))

    frame_layer = Image.new("RGBA", (w2, h2), (0, 0, 0, 0))
    frame_layer.paste(frame, (sp, sp))

    return Image.alpha_composite(shadow_layer, frame_layer)


def get_device_content_bounds(dev, min_alpha=120):
    alpha = dev.split()[3]
    bbox = alpha.point(lambda p: 255 if p > min_alpha else 0).getbbox()
    if not bbox:
        return 0, dev.height
    return bbox[1], bbox[3]


def place_phone(canvas, dev, cx, cy):
    dw, dh = dev.size
    x = cx - dw // 2
    y = cy - dh // 2
    tmp = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    src_x = max(0, -x)
    src_y = max(0, -y)
    dst_x = max(0, x)
    dst_y = max(0, y)
    w = min(dw - src_x, canvas.width - dst_x)
    h = min(dh - src_y, canvas.height - dst_y)
    if w > 0 and h > 0:
        tmp.paste(dev.crop((src_x, src_y, src_x + w, src_y + h)), (dst_x, dst_y))
    return Image.alpha_composite(canvas, tmp)


def fit_font_to_width(font_path, initial_size, text, max_width):
    size = initial_size
    while size > 20:
        f = lf(font_path, size)
        bbox = f.getbbox(text)
        if (bbox[2] - bbox[0]) <= max_width:
            return f
        size -= 2
    return lf(font_path, size)


def generate_app_slides(app_cfg):
    base_dir = app_cfg["base_dir"]
    print(f"=== Generating App Store Slides for {app_cfg['name']} ===")

    for idx, slide in enumerate(app_cfg["slides"], start=1):
        bg = create_gradient_bg(
            CANVAS_W,
            CANVAS_H,
            app_cfg["grad_top"],
            app_cfg["grad_bot"],
            radial_glow=(
                int(CANVAS_W * 0.56),
                int(CANVAS_H * 0.56),
                760,
                app_cfg["glow_rgba"],
            ),
        )
        canvas = bg.convert("RGBA")

        # Secondary subtle top-left glow for depth behind headline
        glow_only = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow_only)
        gx, gy, gr, gc = (220, 240, 500, app_cfg["top_glow_rgba"])
        for rad in range(gr, 0, -10):
            factor = (1.0 - (rad / gr)) ** 2.0
            gd.ellipse(
                [(gx - rad, gy - rad), (gx + rad, gy + rad)],
                fill=(gc[0], gc[1], gc[2], int(gc[3] * factor)),
            )
        canvas = Image.alpha_composite(canvas, glow_only)

        # Render tilted device mockup
        dev_h = 2160
        screenshot_path = os.path.join(base_dir, slide["screenshot"])
        dev = render_phone_hires(
            screenshot_path,
            target_device_h=dev_h,
            tilt_deg=slide["tilt"],
            shadow_blur=48,
            shadow_opacity=155,
        )

        # Position phone so top of device bezel sits comfortably below subtitle
        # and bottom sits cleanly with bottom margin.
        top_y, bot_y = get_device_content_bounds(dev)
        device_visual_h = bot_y - top_y
        target_top = 640
        # Ensure bottom margin >= 80px
        if target_top + device_visual_h > CANVAS_H - 80:
            target_top = max(600, CANVAS_H - 80 - device_visual_h)

        cy = target_top - top_y + dev.height // 2
        cx = int(CANVAS_W * 0.51) if slide["tilt"] < 0 else int(CANVAS_W * 0.49)
        canvas = place_phone(canvas, dev, cx, cy)

        # Typography overlay
        overlay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(overlay)

        tx = 80
        max_text_w = CANVAS_W - tx * 2

        badge_font = lf(FONT_BOLD, 34)
        _, badge_h = draw_pill_badge(
            d,
            tx,
            110,
            slide["badge"],
            badge_font,
            fill_color=app_cfg["badge_fill"],
            text_color=app_cfg["badge_text"],
            border_color=app_cfg["badge_border"],
            dot_color=app_cfg["badge_dot"],
        )

        title_lines = slide["title"].split("\n")
        ty = 110 + badge_h + 42
        title_size = 94
        line_gap = 114
        for line in title_lines:
            f_title = fit_font_to_width(FONT_HEAVY, title_size, line, max_text_w)
            d.text((tx, ty), line, font=f_title, fill=(248, 250, 252, 255))
            ty += line_gap

        sub_y = ty + 16
        f_sub = fit_font_to_width(FONT_MEDIUM, 40, slide["subtitle"], max_text_w)
        d.text((tx, sub_y), slide["subtitle"], font=f_sub, fill=app_cfg["sub_color"])

        canvas = Image.alpha_composite(canvas, overlay)

        out_path = os.path.join(base_dir, f"appstore_slide_{idx:02d}.png")
        canvas.save(out_path, "PNG")
        print(f"  Saved {out_path} ({canvas.size[0]}x{canvas.size[1]})")


AGRI_CONFIG = {
    "name": "農業英語ドリル (Agri_English)",
    "base_dir": "/Users/ookubotomoakira/t-okb-dev/mobile_app/Agri_English",
    "grad_top": (10, 22, 26),
    "grad_bot": (14, 38, 32),
    "glow_rgba": (34, 197, 94, 70),
    "top_glow_rgba": (16, 185, 129, 45),
    "badge_fill": (20, 83, 45, 160),
    "badge_text": (134, 239, 172, 255),
    "badge_border": (74, 222, 128, 150),
    "badge_dot": (74, 222, 128, 255),
    "sub_color": (167, 243, 208, 235),
    "slides": [
        {
            "screenshot": "screenshot_03.png",
            "badge": "4択実践ドリル",
            "title": "現場の農業英語を\n4択でマスター！",
            "subtitle": "土壌・栽培・スマート農業・輸出まで150問収録",
            "tilt": -5,
        },
        {
            "screenshot": "screenshot_02.png",
            "badge": "AIロールプレイ会話",
            "title": "プロの現場を想定した\nリアル英語対話！",
            "subtitle": "農学者・アグリテック技術者・バイヤーと実践演習",
            "tilt": 5,
        },
        {
            "screenshot": "screenshot_04.png",
            "badge": "農業専門 単語カード",
            "title": "重要タームを\n音声とヒントで定着",
            "subtitle": "スワイプ操作で専門用語を効率よく反復暗記",
            "tilt": -5,
        },
        {
            "screenshot": "screenshot_01.png",
            "badge": "学習管理・オフラインAI",
            "title": "毎日の学習を\nカレンダーで習慣化",
            "subtitle": "連続学習記録と復習ノートで弱点を徹底克服",
            "tilt": 5,
        },
    ],
}

MEDICAL_CONFIG = {
    "name": "医療英語ドリル (medical_english)",
    "base_dir": "/Users/ookubotomoakira/t-okb-dev/mobile_app/medical_english",
    "grad_top": (10, 18, 42),
    "grad_bot": (15, 36, 68),
    "glow_rgba": (56, 189, 248, 75),
    "top_glow_rgba": (2, 132, 199, 55),
    "badge_fill": (12, 74, 110, 175),
    "badge_text": (125, 211, 252, 255),
    "badge_border": (56, 189, 248, 150),
    "badge_dot": (56, 189, 248, 255),
    "sub_color": (186, 230, 253, 235),
    "slides": [
        {
            "screenshot": "screenshot_03.png",
            "badge": "4択臨床ドリル",
            "title": "現場の医療英語を\n4択でマスター！",
            "subtitle": "問診・診察・SBAR・薬理まで150問を厳選収録",
            "tilt": -5,
        },
        {
            "screenshot": "screenshot_02.png",
            "badge": "AIロールプレイ会話",
            "title": "指導医や患者との\n臨床対話を実践！",
            "subtitle": "鑑別診断・申し送り・インフォームドコンセント対応",
            "tilt": 5,
        },
        {
            "screenshot": "screenshot_04.png",
            "badge": "医学・看護 単語カード",
            "title": "臨床キーワードを\n音声とヒントで定着",
            "subtitle": "スワイプ操作で医療専門用語をすきま時間に暗記",
            "tilt": -5,
        },
        {
            "screenshot": "screenshot_01.png",
            "badge": "学習管理・オフラインAI",
            "title": "当直や業務の合間に\n毎日続けられる！",
            "subtitle": "カレンダー進捗管理と復習ノートで着実に定着",
            "tilt": 5,
        },
    ],
}


if __name__ == "__main__":
    generate_app_slides(AGRI_CONFIG)
    generate_app_slides(MEDICAL_CONFIG)
    print("\nAll App Store slide images generated!")
