import os
import re
import sys
from typing import List

from dotenv import load_dotenv
from loguru import logger
from tqdm import tqdm

from src.llm_client import SiliconFlowClient
from src.merge_markdown import merge_markdown_files
from src.pdf_to_images import ensure_dir, pdf_to_images
from src.prompts import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE


def extract_page_number_from_name(path: str) -> int:
    m = re.search(r"page_(\d+)", os.path.basename(path))
    return int(m.group(1)) if m else -1


def main() -> int:
    if len(sys.argv) != 2:
        print("用法: python -m src.main /abs/path/to/file.pdf")
        return 1
    pdf_path = sys.argv[1]
    if not os.path.isabs(pdf_path):
        pdf_path = os.path.abspath(pdf_path)
    if not os.path.isfile(pdf_path):
        print(f"PDF 不存在: {pdf_path}")
        return 1

    load_dotenv()  # 允许使用 .env

    base_name = os.path.splitext(os.path.basename(pdf_path))[0]
    out_root = os.path.join(os.path.dirname(__file__), "..", "outputs")
    out_root = os.path.abspath(out_root)
    images_dir = os.path.join(out_root, "images", base_name)
    md_dir = os.path.join(out_root, "markdown_pages", base_name)
    merged_md_path = os.path.join(out_root, f"{base_name}.merged.md")

    ensure_dir(images_dir)
    ensure_dir(md_dir)
    ensure_dir(os.path.dirname(merged_md_path))

    logger.info("渲染 PDF 为图片: {} -> {}", pdf_path, images_dir)
    image_paths: List[str] = pdf_to_images(pdf_path, images_dir)
    image_paths.sort(key=lambda p: extract_page_number_from_name(p))

    client = SiliconFlowClient()
    md_page_paths: List[str] = []

    for img_path in tqdm(image_paths, desc="多模态转写", unit="页"):
        page_no = extract_page_number_from_name(img_path)
        user_text = USER_PROMPT_TEMPLATE.format(page_number=page_no)
        try:
            md = client.chat_completion_with_image(
                SYSTEM_PROMPT,
                user_text,
                img_path,
                max_tokens=4096,
                temperature=0.0,
            )
        except Exception as e:
            logger.error("第 {} 页处理失败: {}", page_no, e)
            md = f"<!-- PAGE_START: {page_no} -->\n[UNSURE: API 调用失败: {e}]\n<!-- PAGE_END: {page_no} -->\n"

        out_md = os.path.join(md_dir, f"page_{page_no:04d}.md")
        with open(out_md, "w", encoding="utf-8") as f:
            f.write(md if md.endswith("\n") else md + "\n")
        md_page_paths.append(out_md)

    logger.info("合并分页 Markdown -> {}", merged_md_path)
    md_page_paths.sort()
    merge_markdown_files(md_page_paths, merged_md_path)

    logger.success("完成: {}", merged_md_path)
    print(merged_md_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
