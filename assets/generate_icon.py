"""Uygulama için çok çözünürlüklü modern MD Dönüştürücü simgesi (.ico) üretir."""

from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


def _load_bold_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        Path(r"C:\Windows\Fonts\segoeuib.ttf"),
        Path(r"C:\Windows\Fonts\arialbd.ttf"),
        Path(r"C:\Windows\Fonts\calibrib.ttf"),
        Path(r"C:\Windows\Fonts\verdanab.ttf"),
    ]
    for font_path in candidates:
        if font_path.exists():
            return ImageFont.truetype(str(font_path), size)
    return ImageFont.load_default()


def build_icon(output_path: Path) -> None:
    # 512px tuval üzerinde çizip küçültmek keskin kenar (anti-aliasing) sağlar.
    canvas_size = 512
    img = Image.new("RGBA", (canvas_size, canvas_size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Koyu lacivert/indigo degrade arka plan (yuvarlatılmış kare)
    pad = 24
    radius = 104
    base = Image.new("RGBA", (canvas_size, canvas_size), (0, 0, 0, 0))
    base_draw = ImageDraw.Draw(base)
    for y in range(pad, canvas_size - pad):
        t = (y - pad) / (canvas_size - 2 * pad)
        r = int(20 + 29 * t)
        g = int(31 + 26 * t)
        b = int(68 + 82 * t)
        base_draw.line([(pad, y), (canvas_size - pad, y)], fill=(r, g, b, 255))

    mask = Image.new("L", (canvas_size, canvas_size), 0)
    mask_draw = ImageDraw.Draw(mask)
    mask_draw.rounded_rectangle(
        [pad, pad, canvas_size - pad, canvas_size - pad],
        radius=radius,
        fill=255,
    )
    img.paste(base, (0, 0), mask)

    # Hafif dış çerçeve parlaklığı
    draw.rounded_rectangle(
        [pad, pad, canvas_size - pad, canvas_size - pad],
        radius=radius,
        outline=(96, 165, 250, 140),
        width=8,
    )

    # Üst sol köşede belge ikonu vurgusu (kıvrık köşe hissi)
    accent_x1, accent_y1, accent_x2, accent_y2 = 96, 92, 416, 420
    draw.rounded_rectangle(
        [accent_x1, accent_y1, accent_x2, accent_y2],
        radius=36,
        fill=(15, 23, 42, 165),
        outline=(147, 197, 253, 180),
        width=6,
    )

    # Büyük ve okunaklı "MD" yazısı
    font = _load_bold_font(152)
    text = "MD"
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    tx = (canvas_size - tw) / 2 - bbox[0]
    ty = 128 - bbox[1]
    draw.text((tx, ty), text, font=font, fill=(248, 250, 252, 255))

    # Alt kısımda mavi dönüşüm oku (Markdown aşağı/dönüşüm sembolü)
    arrow_color = (59, 130, 246, 255)
    arrow_highlight = (96, 165, 250, 255)
    cx = canvas_size // 2
    shaft_w = 24
    # Yatay üst çizgi (dosyadan çıkış vurgusu)
    draw.rounded_rectangle([156, 304, 356, 318], radius=7, fill=arrow_highlight)
    # Aşağı yönlü ok gövdesi
    draw.rounded_rectangle([cx - shaft_w // 2, 308, cx + shaft_w // 2, 360], radius=6, fill=arrow_color)
    # Aşağı ok başı
    draw.polygon(
        [(cx - 52, 350), (cx + 52, 350), (cx, 404)],
        fill=arrow_color,
    )

    # Küçük boyutlarda netlik için LANCZOS ile kaydet
    output_path.parent.mkdir(parents=True, exist_ok=True)
    final_256 = img.resize((256, 256), Image.Resampling.LANCZOS)
    sizes = [(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
    final_256.save(output_path, format="ICO", sizes=sizes)


if __name__ == "__main__":
    project_root = Path(__file__).resolve().parent.parent
    build_icon(project_root / "assets" / "app_icon.ico")
