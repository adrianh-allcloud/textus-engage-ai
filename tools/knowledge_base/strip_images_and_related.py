"""Produce RAG-ready markdown from scraped TextUs docs (raw/ → rag/)."""

import re
from pathlib import Path

RAW = Path("docs/textus/raw")
RAG = Path("docs/textus/rag")

# Linked-image wrapper must be stripped before bare images.
LINKED_IMAGE = re.compile(r"\[\s*!\[[^\]]*\]\([^)]*\)\s*\]\([^)]*\)")
BARE_IMAGE = re.compile(r"!\[[^\]]*\]\([^)]*\)")
RELATED_TAIL = re.compile(r"\n-{3,}\s*\nRelated Articles\b.*\Z", re.DOTALL)
EXTRA_BLANK = re.compile(r"\n{3,}")
TRAILING_SPACE = re.compile(r"[ \t]+$", re.MULTILINE)


def main() -> None:
    RAG.mkdir(parents=True, exist_ok=True)
    files = images = related = 0
    for src in sorted(RAW.glob("*.md")):
        text = src.read_text(encoding="utf-8")
        images += len(LINKED_IMAGE.findall(text))
        text = LINKED_IMAGE.sub("", text)
        images += len(BARE_IMAGE.findall(text))
        text = BARE_IMAGE.sub("", text)
        if RELATED_TAIL.search(text):
            text = RELATED_TAIL.sub("", text)
            related += 1
        text = TRAILING_SPACE.sub("", text)
        text = EXTRA_BLANK.sub("\n\n", text).strip() + "\n"
        (RAG / src.name).write_text(text, encoding="utf-8")
        files += 1
    print(
        f"Wrote {files} files → {RAG}/; "
        f"stripped {images} image refs, {related} Related Articles sections."
    )


if __name__ == "__main__":
    main()
