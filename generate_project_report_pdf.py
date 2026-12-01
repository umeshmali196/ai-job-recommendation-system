"""Create a dependency-free, readable PDF from the project analysis Markdown."""

from pathlib import Path
import re
import textwrap


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "PROJECT_ANALYSIS_REPORT.md"
DESTINATION = ROOT / "AI_Job_Recommender_Project_Analysis.pdf"
PAGE_WIDTH = 595
PAGE_HEIGHT = 842
LEFT_MARGIN = 45
TOP_MARGIN = 55
BOTTOM_MARGIN = 45
BODY_LEADING = 12


def pdf_text(value: str) -> str:
    value = value.translate(str.maketrans({"—": "-", "–": "-", "•": "-", "’": "'", "“": '"', "”": '"', "…": "...", "→": "->", "≥": ">=", "≤": "<="}))
    value = value.encode("latin-1", "replace").decode("latin-1")
    return value.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def line_parts(markdown: str):
    in_code_block = False
    for raw_line in markdown.splitlines():
        stripped = raw_line.rstrip()
        if stripped.startswith("```"):
            in_code_block = not in_code_block
            yield ("code", "")
            continue
        if in_code_block:
            yield ("code", stripped)
        elif stripped.startswith("# "):
            yield ("title", stripped[2:])
        elif stripped.startswith("## "):
            yield ("section", stripped[3:])
        elif stripped.startswith("### "):
            yield ("subsection", stripped[4:])
        elif stripped.startswith("|"):
            cells = [cell.strip() for cell in stripped.strip("|").split("|")]
            if not all(set(cell) <= {"-", ":", " "} for cell in cells):
                yield ("table", " | ".join(cells))
        elif stripped.startswith(("* ", "- ")):
            yield ("bullet", "• " + stripped[2:])
        elif re.match(r"^\d+\. ", stripped):
            yield ("bullet", stripped)
        elif not stripped:
            yield ("blank", "")
        else:
            yield ("body", stripped.replace("**", "").replace("`", ""))


def wrap(kind: str, value: str):
    widths = {"title": 57, "section": 70, "subsection": 76, "body": 92, "bullet": 88, "table": 86, "code": 88}
    if not value:
        return [(kind, "")]
    return [(kind, part) for part in textwrap.wrap(value, width=widths[kind], break_long_words=False, break_on_hyphens=False) or [""]]


def build_pages(markdown: str):
    lines = []
    for kind, value in line_parts(markdown):
        lines.extend(wrap(kind, value))

    pages = []
    page = []
    available_lines = (PAGE_HEIGHT - TOP_MARGIN - BOTTOM_MARGIN) // BODY_LEADING
    for line in lines:
        line_cost = 2 if line[0] in {"title", "section"} else 1
        if len(page) + line_cost > available_lines:
            pages.append(page)
            page = []
        page.append(line)
        if line_cost == 2:
            page.append(("blank", ""))
    if page:
        pages.append(page)
    return pages


def page_stream(lines, page_number, page_count):
    commands = ["BT", "/F1 8 Tf", f"{LEFT_MARGIN} {PAGE_HEIGHT - 30} Td", f"({pdf_text('AI Job Recommender - Project Analysis')}) Tj", "ET"]
    commands += ["BT", "/F1 8 Tf", f"{PAGE_WIDTH - 95} 25 Td", f"(Page {page_number} of {page_count}) Tj", "ET"]
    y = PAGE_HEIGHT - TOP_MARGIN
    for kind, text in lines:
        if kind == "blank":
            y -= BODY_LEADING // 2
            continue
        font, size = {
            "title": ("F2", 17),
            "section": ("F2", 13),
            "subsection": ("F2", 10),
            "code": ("F3", 8),
            "table": ("F1", 7),
        }.get(kind, ("F1", 9))
        x = LEFT_MARGIN + (10 if kind == "bullet" else 0)
        commands += ["BT", f"/{font} {size} Tf", f"{x} {y} Td", f"({pdf_text(text)}) Tj", "ET"]
        y -= BODY_LEADING
    return "\n".join(commands).encode("latin-1")


def make_pdf(pages):
    objects = [b"<< /Type /Catalog /Pages 2 0 R >>", None, b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>", b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>", b"<< /Type /Font /Subtype /Type1 /BaseFont /Courier >>"]
    page_refs = []
    for index, page in enumerate(pages):
        page_object = len(objects) + 1
        content_object = page_object + 1
        page_refs.append(page_object)
        stream = page_stream(page, index + 1, len(pages))
        objects.append(f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {PAGE_WIDTH} {PAGE_HEIGHT}] /Resources << /Font << /F1 3 0 R /F2 4 0 R /F3 5 0 R >> >> /Contents {content_object} 0 R >>".encode())
        objects.append(b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"\nendstream")
    kids = " ".join(f"{reference} 0 R" for reference in page_refs)
    objects[1] = f"<< /Type /Pages /Kids [{kids}] /Count {len(page_refs)} >>".encode()
    result = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = [0]
    for number, body in enumerate(objects, start=1):
        offsets.append(len(result))
        result.extend(f"{number} 0 obj\n".encode())
        result.extend(body)
        result.extend(b"\nendobj\n")
    xref = len(result)
    result.extend(f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode())
    for offset in offsets[1:]:
        result.extend(f"{offset:010} 00000 n \n".encode())
    result.extend(f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode())
    return bytes(result)


if __name__ == "__main__":
    pages = build_pages(SOURCE.read_text(encoding="utf-8"))
    DESTINATION.write_bytes(make_pdf(pages))
    print(f"Created {DESTINATION.name} with {len(pages)} pages.")
