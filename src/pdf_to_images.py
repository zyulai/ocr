import os
from typing import List, Tuple

import pypdfium2 as pdfium
from PIL import Image, ImageOps


def ensure_dir(path: str) -> None:
    os.makedirs(path, exist_ok=True)


def save_pil_image(
    image: Image.Image, out_path: str, fmt: str = "webp", quality: int = 88
) -> None:
    image = ImageOps.expand(image, border=0)
    params = {}
    if fmt.lower() == "jpeg":
        params = {"quality": quality, "optimize": True}
    elif fmt.lower() == "webp":
        params = {"quality": quality, "method": 4}
    image.save(out_path, format=fmt.upper(), **params)


def resize_if_needed(
    img_path: str, long_edge_limit: int = 2000, fmt: str = "webp", quality: int = 88
) -> None:
    img = Image.open(img_path)
    w, h = img.size
    long_edge = max(w, h)
    if long_edge <= long_edge_limit:
        return
    scale = long_edge_limit / float(long_edge)
    new_size: Tuple[int, int] = (int(w * scale), int(h * scale))
    img = img.resize(new_size, Image.LANCZOS)
    params = {}
    if fmt.lower() == "jpeg":
        params = {"quality": quality, "optimize": True}
    elif fmt.lower() == "webp":
        params = {"quality": quality, "method": 4}
    img.save(img_path, format=fmt.upper(), **params)


def pdf_to_images(
    pdf_path: str,
    out_dir: str,
    dpi: int = 250,
    fmt: str = "webp",
    quality: int = 88,
    long_edge_limit: int = 2000,
    start_page: int = 1,
    end_page: int = -1,
) -> List[str]:
    """
    将 PDF 渲染为按页图片，返回图片路径列表（顺序与页码一致，1-based）。
    """
    assert os.path.isfile(pdf_path), f"PDF 不存在: {pdf_path}"
    ensure_dir(out_dir)

    pdf = pdfium.PdfDocument(pdf_path)
    n_pages = len(pdf)
    if end_page == -1:
        end_page = n_pages
    assert 1 <= start_page <= end_page <= n_pages, "页码范围不合法"

    scale = dpi / 72.0
    img_paths: List[str] = []
    for index in range(start_page - 1, end_page):
        page = pdf.get_page(index)
        bitmap = page.render(scale=scale, rotation=0)
        pil_image = bitmap.to_pil()
        basename = f"page_{index + 1:04d}.{fmt.lower()}"
        out_path = os.path.join(out_dir, basename)
        save_pil_image(pil_image, out_path, fmt=fmt, quality=quality)
        resize_if_needed(
            out_path, long_edge_limit=long_edge_limit, fmt=fmt, quality=quality
        )
        img_paths.append(out_path)
        page.close()
        bitmap.close()

    pdf.close()
    return img_paths
