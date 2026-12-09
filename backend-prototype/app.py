import os
from pathlib import Path
from typing import List, Optional

import gradio as gr
import spaces
import torch
from PIL import Image, ImageDraw, ImageFont
from huggingface_hub import hf_hub_download

APP_DIR = Path(__file__).parent
WEIGHTS_DIR = APP_DIR / "weights"
DWPose_DIR = WEIGHTS_DIR / "dwpose"
CATEGORIES = ["tops", "bottoms", "one-pieces"]
_pipeline = None


def download_weights():
    WEIGHTS_DIR.mkdir(parents=True, exist_ok=True)
    DWPose_DIR.mkdir(parents=True, exist_ok=True)

    model_path = WEIGHTS_DIR / "model.safetensors"
    if not model_path.exists():
        hf_hub_download(
            repo_id="fashn-ai/fashn-vton-1.5",
            filename="model.safetensors",
            local_dir=str(WEIGHTS_DIR),
        )

    for filename in ["yolox_l.onnx", "dw-ll_ucoco_384.onnx"]:
        target = DWPose_DIR / filename
        if not target.exists():
            hf_hub_download(
                repo_id="fashn-ai/DWPose",
                filename=filename,
                local_dir=str(DWPose_DIR),
            )


def get_pipeline():
    global _pipeline
    if _pipeline is None:
        if not torch.cuda.is_available():
            raise gr.Error(
                "A free GPU was not allocated. Please try again later; "
                "this demo needs Hugging Face ZeroGPU."
            )
        download_weights()
        from fashn_vton import TryOnPipeline
        _pipeline = TryOnPipeline(weights_dir=str(WEIGHTS_DIR), device="cuda")
    return _pipeline


@spaces.GPU(duration=180)
def generate_catalog(
    person_image: Image.Image,
    garment_files,
    category: str,
    garment_photo_type: str,
    layout: str,
    product_codes: str,
    shop_name: str,
    background_color: str,
    text_color: str,
    steps: int,
    seed: int,
):
    if person_image is None:
        raise gr.Error("Upload a model/person photo first.")
    if not garment_files:
        raise gr.Error("Upload at least one garment photo.")

    paths = []
    for item in garment_files:
        path = item if isinstance(item, str) else getattr(item, "name", None)
        if path and os.path.exists(path):
            paths.append(path)
    if not paths:
        raise gr.Error("I couldn't read the uploaded garment photos.")

    max_items = {"Single photo": 1, "Korean Duo": 2, "Triple Edit": 3}.get(layout, 1)
    paths = paths[:max_items]
    codes = [x.strip() for x in (product_codes or "").split(",") if x.strip()]
    pipeline = get_pipeline()
    person = person_image.convert("RGB")
    results = []

    for i, path in enumerate(paths):
        garment = Image.open(path).convert("RGB")
        result = pipeline(
            person_image=person,
            garment_image=garment,
            category=category,
            garment_photo_type=garment_photo_type,
            num_samples=1,
            num_timesteps=int(steps),
            guidance_scale=1.5,
            seed=int(seed) + i,
            segmentation_free=True,
        )
        results.append(result.images[0].convert("RGB"))

    catalog = compose_catalog(
        results,
        codes,
        shop_name or "LOVELY THRIFT SHOP",
        background_color,
        text_color,
        layout,
    )
    return results, catalog


def load_font(size: int):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSerif-Regular.ttf",
    ]
    for candidate in candidates:
        if os.path.exists(candidate):
            try:
                return ImageFont.truetype(candidate, size)
            except Exception:
                pass
    return ImageFont.load_default()


def cover_fit(image: Image.Image, size):
    w, h = size
    ratio = max(w / image.width, h / image.height)
    resized = image.resize((int(image.width * ratio), int(image.height * ratio)), Image.Resampling.LANCZOS)
    left = (resized.width - w) // 2
    top = (resized.height - h) // 2
    return resized.crop((left, top, left + w, top + h))


def compose_catalog(images, codes, shop_name, bg, ink, layout):
    count = len(images)
    width, height = (1080, 1350)
    margin, gap, header_h, footer_h = 42, 16, 150, 65
    canvas = Image.new("RGB", (width, height), bg)
    draw = ImageDraw.Draw(canvas)
    draw.text((margin, 28), shop_name.upper(), fill=ink, font=load_font(24))
    draw.text((margin, 72), "HANDPICKED FINDS", fill=ink, font=load_font(42))

    panel_w = (width - 2 * margin - gap * (count - 1)) // count
    panel_h = height - header_h - footer_h
    for i, image in enumerate(images):
        x = margin + i * (panel_w + gap)
        y = header_h
        fitted = cover_fit(image, (panel_w, panel_h))
        canvas.paste(fitted, (x, y))
        label = codes[i] if i < len(codes) else f"LOOK 0{i+1}"
        draw.rectangle((x + 10, y + 10, x + 190, y + 66), fill=(255, 255, 255, 210))
        draw.text((x + 18, y + 13), label, fill=ink, font=load_font(36))

    footer = "CURATED WITH LOVE  ·  LOVELY THRIFT SHOP"
    bbox = draw.textbbox((0, 0), footer, font=load_font(18))
    draw.text(((width - (bbox[2] - bbox[0])) // 2, height - 43), footer, fill=ink, font=load_font(18))
    return canvas


with gr.Blocks(theme=gr.themes.Soft(primary_hue="stone", neutral_hue="stone")) as demo:
    gr.Markdown(
        """
        # LOVELY FASHION LAB
        ### AI virtual try-on · Korean-inspired thrift catalog
        Upload a reusable model photo and your real garment photos. The AI will create try-on images and arrange them into a catalog.
        """
    )
    with gr.Row():
        with gr.Column():
            person_image = gr.Image(
                label="Your model photo (reuse the same Korean model photo for consistency)",
                type="pil",
                sources=["upload", "clipboard"],
            )
            gr.Markdown(
                "**Tip:** Use a clear, full-body front-facing adult model photo, standing against a plain background. "
                "The app does not create a Korean model from scratch; this image is the person the garment is fitted onto."
            )
        with gr.Column():
            garment_files = gr.File(
                label="Garment photo(s) — upload one or more",
                file_count="multiple",
                file_types=["image"],
                type="filepath",
            )
            garment_photo_type = gr.Radio(
                ["flat-lay", "model"],
                value="flat-lay",
                label="Garment photo type",
                info="Use flat-lay for isolated garments/mannequin-style product shots; use model for clothing worn by a person.",
            )
            category = gr.Dropdown(CATEGORIES, value="tops", label="Clothing category")

    with gr.Accordion("Catalog design", open=True):
        layout = gr.Radio(
            ["Single photo", "Korean Duo", "Triple Edit"],
            value="Korean Duo",
            label="Layout",
        )
        product_codes = gr.Textbox(
            label="Product codes (comma-separated)",
            placeholder="e.g. b116, b122, b128",
        )
        shop_name = gr.Textbox(label="Shop name", value="Lovely Thrift Shop")
        with gr.Row():
            background_color = gr.ColorPicker(label="Background", value="#f4f1ed")
            text_color = gr.ColorPicker(label="Text", value="#292522")
        steps = gr.Slider(10, 50, value=30, step=5, label="Quality / processing steps")
        seed = gr.Number(value=42, precision=0, label="Seed")

    run = gr.Button("✨ Generate AI catalog", variant="primary", size="lg")
    with gr.Row():
        output_gallery = gr.Gallery(label="AI try-on results", columns=2, height="auto")
        catalog_output = gr.Image(label="Finished catalog", type="pil")
    gr.Markdown(
        """
        **Free-tier note:** This app is designed for Hugging Face ZeroGPU. Free GPU access has daily limits and queues;
        generations may be delayed or temporarily unavailable. Uploaded photos are processed by the hosted app.
        Avoid uploading private or sensitive photos.

        **Accuracy note:** AI try-on can alter small garment details. Always compare the result with your original item
        before posting it for sale. Use the real garment photo and actual measurements in your listing.
        """
    )
    run.click(
        fn=generate_catalog,
        inputs=[
            person_image, garment_files, category, garment_photo_type, layout,
            product_codes, shop_name, background_color, text_color, steps, seed
        ],
        outputs=[output_gallery, catalog_output],
    )
    demo.queue(default_concurrency_limit=1, max_size=10)

if __name__ == "__main__":
    demo.launch()
