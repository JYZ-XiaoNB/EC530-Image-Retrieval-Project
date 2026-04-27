from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "demo_assets"


def font(size: int) -> ImageFont.ImageFont:
    try:
        return ImageFont.truetype("arial.ttf", size)
    except OSError:
        return ImageFont.load_default()


def make_scene() -> Image.Image:
    image = Image.new("RGB", (960, 540), "#f6f7f9")
    draw = ImageDraw.Draw(image)

    draw.rectangle([0, 330, 960, 540], fill="#d9dde3")
    draw.rectangle([0, 0, 960, 330], fill="#cfe5f8")
    draw.rectangle([0, 305, 960, 330], fill="#74a56a")

    # Road.
    draw.polygon([(0, 540), (380, 330), (580, 330), (960, 540)], fill="#535a61")
    for x in range(430, 960, 130):
        draw.rectangle([x, 420, x + 60, 430], fill="#f7d65a")

    # Car.
    draw.rectangle([250, 310, 610, 410], fill="#2962a8", outline="#173a63", width=4)
    draw.polygon([(320, 310), (390, 245), (520, 245), (575, 310)], fill="#3f7fc4", outline="#173a63")
    draw.ellipse([295, 380, 365, 450], fill="#17191c")
    draw.ellipse([500, 380, 570, 450], fill="#17191c")
    draw.rectangle([405, 255, 505, 305], fill="#b7ddf5")

    # Person.
    draw.ellipse([675, 195, 725, 245], fill="#f0b38a", outline="#7a4b32", width=2)
    draw.rectangle([685, 245, 715, 340], fill="#e45b5b")
    draw.line([685, 270, 640, 320], fill="#30343b", width=8)
    draw.line([715, 270, 760, 320], fill="#30343b", width=8)
    draw.line([692, 340, 665, 430], fill="#30343b", width=9)
    draw.line([708, 340, 735, 430], fill="#30343b", width=9)

    draw.text((28, 28), "img_1042: images/street_1042.jpg", fill="#20242a", font=font(26))
    return image


def draw_label(draw: ImageDraw.ImageDraw, box: list[int], label: str, color: str) -> None:
    x1, y1, x2, y2 = box
    draw.rectangle(box, outline=color, width=5)
    text = label
    text_box = draw.textbbox((x1, y1), text, font=font(24))
    label_w = text_box[2] - text_box[0] + 18
    label_h = text_box[3] - text_box[1] + 14
    draw.rectangle([x1, y1 - label_h, x1 + label_w, y1], fill=color)
    draw.text((x1 + 9, y1 - label_h + 5), text, fill="white", font=font(24))


def make_annotated(scene: Image.Image) -> Image.Image:
    annotated = scene.copy()
    draw = ImageDraw.Draw(annotated)
    draw_label(draw, [245, 240, 615, 452], "car 0.91", "#22a06b")
    draw_label(draw, [635, 185, 765, 435], "person 0.87", "#d9480f")
    draw.text((28, 72), "After inference.completed -> annotation.stored", fill="#20242a", font=font(24))
    return annotated


def make_side_by_side(before: Image.Image, after: Image.Image) -> Image.Image:
    canvas = Image.new("RGB", (1920, 620), "white")
    draw = ImageDraw.Draw(canvas)
    draw.text((32, 24), "Before: image.submitted", fill="#20242a", font=font(34))
    draw.text((992, 24), "After: simulated annotation", fill="#20242a", font=font(34))
    canvas.paste(before, (0, 80))
    canvas.paste(after, (960, 80))
    draw.line([960, 0, 960, 620], fill="#c5cad3", width=4)
    return canvas


def main() -> None:
    OUT.mkdir(exist_ok=True)
    before = make_scene()
    after = make_annotated(before)
    comparison = make_side_by_side(before, after)

    before.save(OUT / "before_image_submitted.png")
    after.save(OUT / "after_annotation_stored.png")
    comparison.save(OUT / "before_after_comparison.png")
    print(f"Created demo assets in {OUT}")


if __name__ == "__main__":
    main()
