"""Render pages and flag layout risks using the rendered pixels."""
import html
import json
import re
from pathlib import Path
import tempfile

from runtime import renderer


def review(pdf, transcript, offline):
    renderer(offline)
    import pypdfium2 as pdfium
    from PIL import ImageOps

    folder = Path(tempfile.mkdtemp(prefix=pdf.stem + ".review-", dir=pdf.parent))
    warnings = sorted(set(line.strip() for line in transcript.splitlines() if re.search(
        r"Overfull \\[hv]box|Missing character:|undefined references|Citation .*undefined|Reference .*undefined",
        line, re.I)))
    pages = []
    cards = []
    with pdfium.PdfDocument(str(pdf)) as doc:
        for number in range(1, len(doc) + 1):
            page = doc[number - 1]
            scale = min(2, 1800 / max(page.get_size()))
            bitmap = page.render(scale=scale)
            image = bitmap.to_pil().convert("RGB")
            bitmap.close()
            page.close()
            width, height = image.size
            ink = ImageOps.invert(image.convert("L")).point(lambda x: 255 if x > 35 else 0)
            box = ink.getbbox()
            issues = []
            if not box:
                issues.append("Blank page — check page breaks")
            else:
                margins = (box[0], box[1], width - box[2], height - box[3])
                for edge, dist in zip(("left", "top", "right", "bottom"), margins):
                    if dist < 9 * scale:
                        issues.append(f"Ink within 9 pt of {edge} edge — check clipping")
                if (box[3] - box[1]) < height * .12:
                    issues.append("Sparse page — check pagination")
            name = f"page-{number:03}.png"
            image.save(folder / name)
            pages.append(dict(page=number, image=name, ink_bounds=box, issues=issues))
            label = html.escape(" · ".join(issues) or "No pixel flags")
            cards.append(f'<article><h2>Page {number}</h2><p>{label}</p>'
                         f'<a href="{name}"><img loading="lazy" src="{name}" alt="Page {number}"></a></article>')
    (folder / "report.json").write_text(json.dumps(dict(warnings=warnings, pages=pages),
                                                     indent=2), encoding="utf-8")
    header = """<!doctype html><meta charset="utf-8"><title>LaTeX review</title>
<style>body{font:16px system-ui;background:#edf2f5;color:#183047;margin:4%}
main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(420px,100%),1fr));gap:24px}
article{padding:18px;background:white;border-radius:10px}img{width:100%;border:1px solid #ddd}
pre{white-space:pre-wrap;color:#893800}h2{margin:0}p{color:#81521a}</style>"""
    (folder / "index.html").write_text(
        header + "<h1>" + html.escape(pdf.name) + "</h1><pre>" +
        html.escape("\n".join(warnings) or "No matching TeX warnings") +
        "</pre><main>" + "".join(cards) + "</main>", encoding="utf-8")
    return folder / "index.html", warnings + [
        f"Page {p['page']}: {issue}" for p in pages for issue in p["issues"]]
