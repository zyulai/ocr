import os
from typing import List


def ensure_dir(path: str) -> None:
    os.makedirs(path, exist_ok=True)


def merge_markdown_files(md_paths: List[str], out_path: str) -> None:
    parts: List[str] = []
    for p in md_paths:
        with open(p, "r", encoding="utf-8") as f:
            parts.append(f.read().rstrip())
    content = "\n\n".join(parts) + "\n"
    ensure_dir(os.path.dirname(out_path) or ".")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(content)
