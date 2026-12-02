#!/usr/bin/env python3
"""Reformat Indigo source notes into Knockout Math house style."""

from __future__ import annotations

import argparse
import copy
import re
import shutil
import subprocess
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from xml.etree import ElementTree as ET

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
REL = "http://schemas.openxmlformats.org/package/2006/relationships"

SOURCE = Path("/Users/shuning.wang/kom-website/output/source-raw.docx")
TEMPLATE = Path("/Users/shuning.wang/kom-website/.templates/KOM-COVER-PAGE.docx")
OUTPUT = Path(
    "/Users/shuning.wang/kom-website/output/"
    "[SC] T2W3-6 S3A C5 Exponential and Logarithmic Function - KOM.docx"
)
OUTPUT_PDF = OUTPUT.with_suffix(".pdf")
WORK = Path("/Users/shuning.wang/kom-website/.tmp-reformat")
FONTS_DIR = Path("/Users/shuning.wang/kom-website/.fonts")
LIBREOFFICE = Path("/Applications/LibreOffice.app/Contents/MacOS/soffice")
OUTPUT_DIR = Path("/Users/shuning.wang/kom-website/output")

OUTFIT_REGULAR_URL = (
    "https://fonts.gstatic.com/s/outfit/v15/QGYyz_MVcBeNP4NjuGObqx1XmO1I4TC1C4E.ttf"
)
OUTFIT_BOLD_URL = (
    "https://fonts.gstatic.com/s/outfit/v15/QGYyz_MVcBeNP4NjuGObqx1XmO1I4deyC4E.ttf"
)

EMPTY_HEADER_XML = (
    f'<?xml version="1.0" encoding="UTF-8"?>'
    f'<w:hdr xmlns:w="{W}"><w:p/></w:hdr>'
).encode()


@dataclass
class ChapterMeta:
    level: str
    chapter_num: int
    title: str
    lesson_outline: list[str] = field(default_factory=list)
    source: Path = SOURCE
    output: Path = OUTPUT

    @property
    def chapter_label(self) -> str:
        return f"Chapter {self.chapter_num}:"

    @property
    def output_pdf(self) -> Path:
        return self.output.with_suffix(".pdf")


DEFAULT_META = ChapterMeta(
    level="Secondary 3 Additional Mathematics",
    chapter_num=5,
    title="Exponential and Logarithmic Functions",
    lesson_outline=[
        "Introduction to logarithms and converting between index and logarithmic form",
        "Solving simple logarithmic equations, common logarithms and natural logarithms",
        "Laws of logarithms and the change of base formula",
        "Logarithmic and exponential equations, functions and graphs",
        "Applications of exponential and logarithmic functions",
    ],
)

REL_HDR = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/header"
REL_FTR = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer"
REL_IMG = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image"
REL_FONT = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/font"
WORD_XML_DECL = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
FONT_TABLE_RELS_XML = (
    f"{WORD_XML_DECL}\n"
    f'<Relationships xmlns="{REL}">'
    f'<Relationship Id="rId1" Type="{REL_FONT}" Target="fonts/Outfit-Regular.ttf"/>'
    f'<Relationship Id="rId2" Type="{REL_FONT}" Target="fonts/Outfit-Bold.ttf"/>'
    f"</Relationships>"
)


def serialize_xml(root: ET.Element) -> bytes:
    """Serialize XML the way Word expects (double quotes, standalone=yes)."""
    xml = ET.tostring(root, encoding="utf-8", xml_declaration=True)
    return xml.replace(
        b"<?xml version='1.0' encoding='utf-8'?>",
        WORD_XML_DECL.encode("utf-8"),
    )


def read_relationships_text(rels_path: Path) -> str:
    text = rels_path.read_text()
    text = re.sub(r"<(?:[\w]+:)?Relationships", "<Relationships", text)
    text = text.replace("ns0:", "")
    text = re.sub(r"xmlns:ns0=", "xmlns=", text)
    return text


def write_relationships(rels_path: Path, text: str) -> None:
    if not text.lstrip().startswith("<?xml"):
        text = f"{WORD_XML_DECL}\n{text}"
    rels_path.write_text(text)


def remove_relationships(text: str, *type_suffixes: str) -> str:
    for suffix in type_suffixes:
        text = re.sub(
            rf'<Relationship[^>]+Type="[^"]*{re.escape(suffix)}"[^>]*/>\s*',
            "",
            text,
        )
    return text


def append_relationship(text: str, rel_id: str, rel_type: str, target: str) -> str:
    return text.replace(
        "</Relationships>",
        f'<Relationship Id="{rel_id}" Type="{rel_type}" Target="{target}"/></Relationships>',
    )
ET.register_namespace("w", W)
ET.register_namespace("r", R)
ET.register_namespace("w14", "http://schemas.microsoft.com/office/word/2010/wordml")
ET.register_namespace("mc", "http://schemas.openxmlformats.org/markup-compatibility/2006")
ET.register_namespace("wpc", "http://schemas.microsoft.com/office/word/2010/wordprocessingCanvas")
ET.register_namespace("wp", "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing")
ET.register_namespace("a", "http://schemas.openxmlformats.org/drawingml/2006/main")
ET.register_namespace("pic", "http://schemas.openxmlformats.org/drawingml/2006/picture")
ET.register_namespace("v", "urn:schemas-microsoft-com:vml")
ET.register_namespace("o", "urn:schemas-microsoft-com:office:office")
ET.register_namespace("m", "http://schemas.openxmlformats.org/officeDocument/2006/math")

M = "http://schemas.openxmlformats.org/officeDocument/2006/math"

NS = {"w": W, "m": M}


def wtag(name: str) -> str:
    return f"{{{W}}}{name}"


def para_text(p: ET.Element) -> str:
    return "".join(t.text or "" for t in p.findall(".//w:t", NS)).strip()


def clone(elem: ET.Element) -> ET.Element:
    return copy.deepcopy(elem)


def make_run(text: str, *, bold=False, italic=False, size=None) -> ET.Element:
    run = ET.Element(wtag("r"))
    rpr = ET.SubElement(run, wtag("rPr"))
    fonts = ET.SubElement(rpr, wtag("rFonts"))
    fonts.set(wtag("ascii"), "Outfit")
    fonts.set(wtag("hAnsi"), "Outfit")
    fonts.set(wtag("cs"), "Outfit")
    fonts.set(wtag("eastAsia"), "Outfit")
    if bold:
        ET.SubElement(rpr, wtag("b"))
        ET.SubElement(rpr, wtag("bCs"))
    if italic:
        ET.SubElement(rpr, wtag("i"))
        ET.SubElement(rpr, wtag("iCs"))
    if size:
        ET.SubElement(rpr, wtag("sz")).set(wtag("val"), str(size))
        ET.SubElement(rpr, wtag("szCs")).set(wtag("val"), str(size))
    t = ET.SubElement(run, wtag("t"))
    t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    t.text = text
    return run


def make_list_item(text: str, num_id: str) -> ET.Element:
    p = ET.Element(wtag("p"))
    ppr = ET.SubElement(p, wtag("pPr"))
    ET.SubElement(ppr, wtag("pStyle")).set(wtag("val"), "ListParagraph")
    num_pr = ET.SubElement(ppr, wtag("numPr"))
    ET.SubElement(num_pr, wtag("ilvl")).set(wtag("val"), "0")
    ET.SubElement(num_pr, wtag("numId")).set(wtag("val"), num_id)
    spacing = ET.SubElement(ppr, wtag("spacing"))
    spacing.set(wtag("after"), "160")
    spacing.set(wtag("line"), "360")
    spacing.set(wtag("lineRule"), "auto")
    p.append(make_run(text))
    return p


def merge_outline_numbering(source_num: bytes, template_num: bytes) -> tuple[bytes, str]:
    src_root = ET.fromstring(source_num)
    tpl_root = ET.fromstring(template_num)

    outline_num_id = "26"
    tpl_num = None
    tpl_abstract = None
    for num in tpl_root.findall("w:num", NS):
        if num.get(wtag("numId")) == outline_num_id:
            tpl_num = clone(num)
            abstract_id = num.find("w:abstractNumId", NS).get(wtag("val"))
            for abstract in tpl_root.findall("w:abstractNum", NS):
                if abstract.get(wtag("abstractNumId")) == abstract_id:
                    tpl_abstract = clone(abstract)
                    break
            break

    if tpl_num is None or tpl_abstract is None:
        raise RuntimeError("Template outline numbering (numId 26) not found")

    # Avoid abstractNumId collision
    max_abs = max(
        int(a.get(wtag("abstractNumId"), "0")) for a in src_root.findall("w:abstractNum", NS)
    )
    new_abs_id = str(max_abs + 1)
    tpl_abstract.set(wtag("abstractNumId"), new_abs_id)
    tpl_num.find("w:abstractNumId", NS).set(wtag("val"), new_abs_id)

    max_num = max(int(n.get(wtag("numId"), "0")) for n in src_root.findall("w:num", NS))
    new_num_id = str(max_num + 1)
    tpl_num.set(wtag("numId"), new_num_id)

    src_root.append(tpl_abstract)
    src_root.append(tpl_num)
    return serialize_xml(src_root), new_num_id


def add_tutorial_numbering(numbering_xml: bytes) -> tuple[bytes, str]:
    root = ET.fromstring(numbering_xml)
    max_abs = max(int(a.get(wtag("abstractNumId"), "0")) for a in root.findall("w:abstractNum", NS))
    max_num = max(int(n.get(wtag("numId"), "0")) for n in root.findall("w:num", NS))
    abs_id = str(max_abs + 1)
    num_id = str(max_num + 1)

    abstract = ET.SubElement(root, wtag("abstractNum"))
    abstract.set(wtag("abstractNumId"), abs_id)
    ET.SubElement(abstract, wtag("multiLevelType")).set(wtag("val"), "singleLevel")
    lvl = ET.SubElement(abstract, wtag("lvl"))
    lvl.set(wtag("ilvl"), "0")
    ET.SubElement(lvl, wtag("start")).set(wtag("val"), "1")
    ET.SubElement(lvl, wtag("numFmt")).set(wtag("val"), "decimal")
    ET.SubElement(lvl, wtag("lvlText")).set(wtag("val"), "%1.")
    ET.SubElement(lvl, wtag("lvlJc")).set(wtag("val"), "left")
    lvl_ppr = ET.SubElement(lvl, wtag("pPr"))
    ind = ET.SubElement(lvl_ppr, wtag("ind"))
    ind.set(wtag("left"), "720")
    ind.set(wtag("hanging"), "360")

    num = ET.SubElement(root, wtag("num"))
    num.set(wtag("numId"), num_id)
    ET.SubElement(num, wtag("abstractNumId")).set(wtag("val"), abs_id)
    return serialize_xml(root), num_id


def build_cover(template_doc: bytes, outline_num_id: str, meta: ChapterMeta) -> list[ET.Element]:
    tpl_body = ET.fromstring(template_doc).find("w:body", NS)
    cover: list[ET.Element] = []
    for child in list(tpl_body):
        if child.tag == wtag("sectPr"):
            break
        cover.append(clone(child))

    # Level line (para 0): keep logo drawing, replace text
    p0 = cover[0]
    for t in p0.findall(".//w:t", NS):
        t.text = ""
    p0.append(make_run(meta.level, italic=True))

    # Title (para 1)
    p1 = cover[1]
    for t in p1.findall(".//w:t", NS):
        t.text = ""
    p1.append(make_run(meta.chapter_label, bold=True, size=32))
    # Add second line for topic title
    cover.insert(2, ET.Element(wtag("p")))
    p_title = cover[2]
    ppr = ET.SubElement(p_title, wtag("pPr"))
    spacing = ET.SubElement(ppr, wtag("spacing"))
    spacing.set(wtag("after"), "120")
    spacing.set(wtag("line"), "276")
    spacing.set(wtag("lineRule"), "auto")
    p_title.append(make_run(meta.title, bold=True, size=32))

    # Remove placeholder xx items; inject outline after 'Lesson Outline:'
    outline_at = next(i for i, p in enumerate(cover) if para_text(p) == "Lesson Outline:")
    remove = [i for i, p in enumerate(cover) if para_text(p) == "xx"]
    for i in reversed(remove):
        cover.pop(i)
        if i < outline_at:
            outline_at -= 1

    insert = outline_at + 1
    for item in meta.lesson_outline:
        cover.insert(insert, make_list_item(item, outline_num_id))
        insert += 1

    # Drop template tail (old page break / Notes) and rebuild page 1 → page 2 split.
    while len(cover) > insert:
        cover.pop()

    tpl_notes = None
    for child in tpl_body:
        if child.tag == wtag("p") and para_text(child).rstrip(":") == "Notes":
            tpl_notes = clone(child)
            break

    cover.append(make_page_break_paragraph())
    if tpl_notes is not None:
        cover.append(tpl_notes)
    else:
        notes_heading = ET.Element(wtag("p"))
        notes_heading.append(make_run("Notes", bold=True))
        center_paragraph(notes_heading)
        cover.append(notes_heading)
    return cover


def strip_q_prefix(p: ET.Element) -> bool:
    if not re.match(r"^Q\d+\.", para_text(p)):
        return False
    for t in p.findall(".//w:t", NS):
        if t.text:
            new = re.sub(r"^Q\d+\.\s*", "", t.text)
            if new != t.text:
                t.text = new
                return True
    return False


def add_num(p: ET.Element, num_id: str) -> None:
    ppr = p.find("w:pPr", NS)
    if ppr is None:
        ppr = ET.Element(wtag("pPr"))
        p.insert(0, ppr)
    if ppr.find("w:numPr", NS) is not None:
        return
    num_pr = ET.SubElement(ppr, wtag("numPr"))
    ET.SubElement(num_pr, wtag("ilvl")).set(wtag("val"), "0")
    ET.SubElement(num_pr, wtag("numId")).set(wtag("val"), num_id)


def center_paragraph(p: ET.Element) -> None:
    ppr = p.find("w:pPr", NS)
    if ppr is None:
        ppr = ET.SubElement(p, wtag("pPr"))
    jc = ppr.find("w:jc", NS)
    if jc is None:
        jc = ET.SubElement(ppr, wtag("jc"))
    jc.set(wtag("val"), "center")


def has_page_break(p: ET.Element) -> bool:
    return any(br.get(wtag("type")) == "page" for br in p.findall(".//w:br", NS))


def make_page_break_paragraph() -> ET.Element:
    p = ET.Element(wtag("p"))
    run = ET.SubElement(p, wtag("r"))
    br = ET.SubElement(run, wtag("br"))
    br.set(wtag("type"), "page")
    return p


def set_margins(sect_pr: ET.Element) -> None:
    pg = sect_pr.find("w:pgMar", NS)
    if pg is None:
        pg = ET.SubElement(sect_pr, wtag("pgMar"))
    for side in ("top", "right", "bottom", "left"):
        pg.set(wtag(side), "1440")
    pg.set(wtag("header"), "708")
    pg.set(wtag("footer"), "567")
    pg.set(wtag("gutter"), "0")


def patch_styles(styles_xml: bytes) -> bytes:
    root = ET.fromstring(styles_xml)
    theme_attrs = (
        wtag("asciiTheme"),
        wtag("hAnsiTheme"),
        wtag("eastAsiaTheme"),
        wtag("cstheme"),
    )
    for fonts in root.findall(".//w:rFonts", NS):
        for attr in theme_attrs:
            if attr in fonts.attrib:
                del fonts.attrib[attr]
        fonts.set(wtag("ascii"), "Outfit")
        fonts.set(wtag("hAnsi"), "Outfit")
        fonts.set(wtag("cs"), "Outfit")
        fonts.set(wtag("eastAsia"), "Outfit")
    return serialize_xml(root)


def patch_theme(theme_xml: bytes) -> bytes:
    root = ET.fromstring(theme_xml)
    a_ns = "http://schemas.openxmlformats.org/drawingml/2006/main"
    for latin in root.findall(f".//{{{a_ns}}}latin"):
        latin.set("typeface", "Outfit")
    return serialize_xml(root)


def build_parent_map(root: ET.Element) -> dict[ET.Element, ET.Element]:
    return {child: parent for parent in root.iter() for child in parent}


def inside_math(elem: ET.Element, parent_map: dict[ET.Element, ET.Element]) -> bool:
    current: ET.Element | None = elem
    while current is not None:
        tag = current.tag.split("}")[-1] if "}" in current.tag else current.tag
        if tag in ("oMath", "oMathPara"):
            return True
        current = parent_map.get(current)
    return False


def set_run_outfit(run: ET.Element) -> None:
    rpr = run.find("w:rPr", NS)
    if rpr is None:
        rpr = ET.SubElement(run, wtag("rPr"))
    fonts = rpr.find("w:rFonts", NS)
    if fonts is None:
        fonts = ET.SubElement(rpr, wtag("rFonts"))
    for attr in (wtag("asciiTheme"), wtag("hAnsiTheme"), wtag("eastAsiaTheme"), wtag("cstheme")):
        if attr in fonts.attrib:
            del fonts.attrib[attr]
    fonts.set(wtag("ascii"), "Outfit")
    fonts.set(wtag("hAnsi"), "Outfit")
    fonts.set(wtag("cs"), "Outfit")
    fonts.set(wtag("eastAsia"), "Outfit")


def apply_outfit_fonts(root: ET.Element) -> None:
    parent_map = build_parent_map(root)
    for run in root.findall(".//w:r", NS):
        if inside_math(run, parent_map):
            continue
        if run.find("m:oMath", NS) is not None:
            continue
        set_run_outfit(run)


def has_image(p: ET.Element) -> bool:
    return bool(p.findall(".//w:drawing", NS) or p.findall(".//w:pict", NS))


def is_qr_extent(cx: int, cy: int) -> bool:
    """Indigo QR code sizes — excludes cover logo and non-square math fragments."""
    if 500000 <= cx <= 530000 and 500000 <= cy <= 540000:
        return False
    if max(cx, cy) == 0:
        return False
    if min(cx, cy) / max(cx, cy) < 0.80:
        return False
    mx = max(cx, cy)
    return (200000 <= mx <= 270000) or (680000 <= mx <= 900000)


def drawing_is_qr(elem: ET.Element) -> bool:
    xml = ET.tostring(elem, encoding="unicode")
    if re.search(r"qr code", xml, re.I):
        return True
    for match in re.finditer(r'cx="(\d+)" cy="(\d+)"', xml):
        if is_qr_extent(int(match.group(1)), int(match.group(2))):
            return True
    return False


def has_content_image(p: ET.Element) -> bool:
    for tag in ("drawing", "pict"):
        for elem in p.findall(f".//w:{tag}", NS):
            if not drawing_is_qr(elem):
                return True
    return False


def strip_qr_from_paragraph(p: ET.Element) -> bool:
    """Remove QR code drawings from a paragraph. Return True to drop the paragraph."""
    for run in list(p.findall("w:r", NS)):
        visuals = run.findall(".//w:drawing", NS) + run.findall(".//w:pict", NS)
        if not visuals:
            continue
        if all(drawing_is_qr(v) for v in visuals):
            p.remove(run)
            continue
        run_parent_map = build_parent_map(run)
        for visual in list(visuals):
            if not drawing_is_qr(visual):
                continue
            parent = run_parent_map.get(visual)
            if parent is not None:
                parent.remove(visual)
    return not para_text(p) and not has_content_image(p) and not has_page_break(p)


def table_cell_has_content(tc: ET.Element) -> bool:
    for p in tc.findall("w:p", NS):
        if para_text(p) or has_content_image(p):
            return True
    return False


def table_has_content(tbl: ET.Element) -> bool:
    return any(table_cell_has_content(tc) for tc in tbl.findall(".//w:tc", NS))


def cleanup_tables(root: ET.Element) -> None:
    parent_map = build_parent_map(root)
    for tbl in list(root.findall(".//w:tbl", NS)):
        for tr in list(tbl.findall("w:tr", NS)):
            for tc in list(tr.findall("w:tc", NS)):
                if not table_cell_has_content(tc):
                    tr.remove(tc)
            if not tr.findall("w:tc", NS):
                tbl.remove(tr)

        rows = tbl.findall("w:tr", NS)
        if not rows or not table_has_content(tbl):
            parent = parent_map.get(tbl)
            if parent is not None:
                parent.remove(tbl)
            continue

        counts = [len(tr.findall("w:tc", NS)) for tr in rows]
        if counts and max(counts) != min(counts):
            target_cols = min(counts)
            for tr in rows:
                cells = tr.findall("w:tc", NS)
                while len(cells) > target_cols:
                    tr.remove(cells[-1])
                    cells = tr.findall("w:tc", NS)

        target_cols = len(rows[0].findall("w:tc", NS)) if rows else 0
        grid = tbl.find("w:tblGrid", NS)
        if grid is not None and target_cols > 0:
            grid_cols = list(grid.findall("w:gridCol", NS))
            while len(grid_cols) > target_cols:
                grid.remove(grid_cols[-1])
                grid_cols = list(grid.findall("w:gridCol", NS))
            while len(grid_cols) < target_cols:
                ET.SubElement(grid, wtag("gridCol"))
                grid_cols = list(grid.findall("w:gridCol", NS))


def run_has_content(run: ET.Element) -> bool:
    for t in run.findall(".//w:t", NS):
        if (t.text or "").strip():
            return True
    if run.findall(".//w:br", NS) or run.findall(".//w:tab", NS):
        return True
    if run.findall(".//w:drawing", NS) or run.findall(".//w:pict", NS):
        return True
    if run.findall(".//m:oMath", NS):
        return True
    return False


def cleanup_empty_runs(root: ET.Element) -> None:
    for p in root.findall(".//w:p", NS):
        for run in list(p.findall("w:r", NS)):
            if not run_has_content(run):
                p.remove(run)


def strip_qr_from_document(root: ET.Element) -> None:
    """Remove QR codes from all paragraphs, including those inside tables."""
    parent_map = build_parent_map(root)
    body = root.find("w:body", NS)
    if body is None:
        return
    for p in list(body.findall(".//w:p", NS)):
        drop = strip_qr_from_paragraph(p)
        if drop:
            parent = parent_map.get(p)
            if parent is not None:
                parent.remove(p)
    cleanup_tables(root)
    cleanup_empty_runs(root)


def trim_trailing_indigo_pages(children: list[ET.Element]) -> list[ET.Element]:
    """Drop empty/image-only trailing paragraphs (Indigo back pages)."""
    trimmed = list(children)
    while trimmed:
        ch = trimmed[-1]
        if ch.tag != wtag("p"):
            break
        text = para_text(ch)
        if text:
            break
        if has_image(ch) and not has_content_image(ch):
            trimmed.pop()
            continue
        if has_content_image(ch) or not text:
            trimmed.pop()
            continue
        break
    return trimmed


def install_kom_headers_footers(work: Path) -> tuple[str, str, str]:
    copy_kom_branding(work)
    rels_path = work / "word/_rels/document.xml.rels"
    rels_text = read_relationships_text(rels_path)
    rels_text = remove_relationships(rels_text, "/header", "/footer")

    even_hdr = next_rel_id(rels_text)
    rels_text = append_relationship(rels_text, even_hdr, REL_HDR, "header1.xml")
    default_hdr = next_rel_id(rels_text)
    rels_text = append_relationship(rels_text, default_hdr, REL_HDR, "header2.xml")
    footer = next_rel_id(rels_text)
    rels_text = append_relationship(rels_text, footer, REL_FTR, "footer1.xml")

    logo_match = re.search(r'Id="(rId\d+)"[^>]+Target="media/image1\.png"', rels_text)
    if logo_match:
        logo = logo_match.group(1)
    else:
        logo = next_rel_id(rels_text)
        rels_text = append_relationship(rels_text, logo, REL_IMG, "media/image1.png")

    write_relationships(rels_path, rels_text)
    fix_cover_logo(work, logo_rid=logo)
    return even_hdr, default_hdr, footer


def copy_kom_branding(work: Path) -> None:
    """Copy KOM headers, footers, watermark media without changing document rel IDs."""
    with zipfile.ZipFile(TEMPLATE) as tz:
        files = {
            "word/header1.xml": tz.read("word/header1.xml"),
            "word/header2.xml": tz.read("word/header2.xml"),
            "word/footer1.xml": tz.read("word/footer1.xml"),
            "word/_rels/header1.xml.rels": tz.read("word/_rels/header1.xml.rels"),
            "word/_rels/header2.xml.rels": tz.read("word/_rels/header2.xml.rels"),
            "word/media/image1.png": tz.read("word/media/image1.png"),
            "word/media/image2.jpeg": tz.read("word/media/image2.jpeg"),
        }
    for rel, data in files.items():
        path = work / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)


def next_rel_id(rels_text: str) -> str:
    used = {int(m.group(1)) for m in re.finditer(r'Id="rId(\d+)"', rels_text)}
    n = 100
    while n in used:
        n += 1
    return f"rId{n}"


def append_document_relationship(work: Path, *, target: str, rel_type: str, rel_id: str) -> None:
    """Append a relationship without rewriting the whole .rels file."""
    rels_path = work / "word/_rels/document.xml.rels"
    rels_text = read_relationships_text(rels_path)
    if target in rels_text:
        return
    rels_text = append_relationship(rels_text, rel_id, rel_type, target)
    write_relationships(rels_path, rels_text)


def fix_cover_logo(work: Path, *, logo_rid: str | None = None) -> str:
    """Ensure cover logo image exists and the first body drawing embeds it."""
    with zipfile.ZipFile(TEMPLATE) as tz:
        (work / "word/media/image1.png").write_bytes(tz.read("word/media/image1.png"))

    rels_path = work / "word/_rels/document.xml.rels"
    rels_text = rels_path.read_text()
    if logo_rid is None:
        match = re.search(
            r'Id="(rId\d+)"[^>]+Target="media/image1\.png"',
            rels_text,
        )
        logo_rid = match.group(1) if match else next_rel_id(rels_text)

    append_document_relationship(
        work,
        target="media/image1.png",
        rel_type=REL_IMG,
        rel_id=logo_rid,
    )

    doc_path = work / "word/document.xml"
    doc_text = doc_path.read_text()
    doc_text = re.sub(
        r'(<a:blip r:embed=")rId\d+(")',
        rf"\1{logo_rid}\2",
        doc_text,
        count=1,
    )
    doc_path.write_text(doc_text)
    return logo_rid


def transform_document(
    doc_xml: bytes,
    template_doc: bytes,
    outline_num_id: str,
    tutorial_num_id: str,
    header_ids: tuple[str, str, str],
    meta: ChapterMeta,
) -> bytes:
    root = ET.fromstring(doc_xml)
    body = root.find("w:body", NS)
    children = list(body)

    notes_idx = next(
        (
            i
            for i, ch in enumerate(children)
            if ch.tag == wtag("p") and re.fullmatch(r"Notes:?", para_text(ch))
        ),
        14,
    )

    new_children = build_cover(template_doc, outline_num_id, meta)
    new_children.extend(children[notes_idx + 1 :])

    cleaned: list[ET.Element] = []
    sect_pr = None
    for ch in new_children:
        if ch.tag == wtag("sectPr"):
            sect_pr = ch
        else:
            cleaned.append(ch)

    if sect_pr is None:
        sect_pr = ET.Element(wtag("sectPr"))
    set_margins(sect_pr)

    if sect_pr.find("w:titlePg", NS) is None:
        ET.SubElement(sect_pr, wtag("titlePg"))
    pg_num = sect_pr.find("w:pgNumType", NS)
    if pg_num is None:
        pg_num = ET.SubElement(sect_pr, wtag("pgNumType"))
    pg_num.set(wtag("start"), "1")

    for ref, rid in (("even", header_ids[0]), ("default", header_ids[1])):
        for old in sect_pr.findall("w:headerReference", NS):
            if old.get(wtag("type")) == ref:
                sect_pr.remove(old)
        ET.SubElement(
            sect_pr,
            wtag("headerReference"),
            {wtag("type"): ref, f"{{{R}}}id": rid},
        )
    for old in sect_pr.findall("w:footerReference", NS):
        sect_pr.remove(old)
    ET.SubElement(
        sect_pr,
        wtag("footerReference"),
        {wtag("type"): "default", f"{{{R}}}id": header_ids[2]},
    )

    final: list[ET.Element] = []
    in_tutorial = False

    for ch in cleaned:
        if ch.tag != wtag("p"):
            final.append(ch)
            continue

        text = para_text(ch)

        if re.search(r"indigo|infringement|scan here|sale or duplication|copyright ©", text, re.I):
            continue

        if re.search(r"TERM \d|WEEK \d|Upper Secondary", text, re.I) and len(text) < 120:
            continue

        for t in ch.findall(".//w:t", NS):
            if t.text:
                t.text = re.sub(
                    r"\s*\[Level:\s*(Basic|Intermediate|Advanced)\]\s*",
                    "",
                    t.text,
                    flags=re.I,
                )

        if re.match(r"Chapter \d+:", text):
            center_paragraph(ch)
            final.append(ch)
            continue

        if re.fullmatch(r"Tutorial Questions?", text, re.I):
            in_tutorial = True
            center_paragraph(ch)
            for t in ch.findall(".//w:t", NS):
                if t.text and re.fullmatch(r"Tutorial Questions?", t.text.strip(), re.I):
                    t.text = "Tutorial Questions"
            final.append(ch)
            continue

        if text == "Tutorial Answers":
            in_tutorial = False
            center_paragraph(ch)
            final.append(ch)
            continue

        if text.rstrip(":") == "Notes":
            center_paragraph(ch)

        if in_tutorial and strip_q_prefix(ch):
            add_num(ch, tutorial_num_id)

        if strip_qr_from_paragraph(ch):
            continue

        final.append(ch)

    final = trim_trailing_indigo_pages(final)

    body.clear()
    body.extend(final)
    body.append(sect_pr)
    strip_qr_from_document(root)
    apply_outfit_fonts(root)
    return serialize_xml(root)


def embed_outfit_fonts(work: Path) -> None:
    """Embed Outfit TTF files so Word/Pages render the correct body font."""
    regular_src = FONTS_DIR / "Outfit-Regular.ttf"
    bold_src = FONTS_DIR / "Outfit-Bold.ttf"
    if not regular_src.exists() or not bold_src.exists():
        return

    fonts_dir = work / "word/fonts"
    fonts_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(regular_src, fonts_dir / "Outfit-Regular.ttf")
    shutil.copy2(bold_src, fonts_dir / "Outfit-Bold.ttf")

    rels_path = work / "word/_rels/fontTable.xml.rels"
    rels_path.write_text(FONT_TABLE_RELS_XML)

    font_table = ET.fromstring((work / "word/fontTable.xml").read_bytes())
    outfit_font = None
    for font in font_table.findall("w:font", NS):
        if font.get(wtag("name")) == "Outfit":
            outfit_font = font
            break
    if outfit_font is None:
        outfit_font = ET.SubElement(font_table, wtag("font"))
        outfit_font.set(wtag("name"), "Outfit")

    for tag in ("embedRegular", "embedBold"):
        existing = outfit_font.find(f"w:{tag}", NS)
        if existing is not None:
            outfit_font.remove(existing)

    embed_regular = ET.SubElement(outfit_font, wtag("embedRegular"))
    embed_regular.set(f"{{{R}}}id", "rId1")
    embed_regular.set(wtag("fontKey"), "{A1B2C3D4-E5F6-7890-ABCD-EF1234567890}")

    embed_bold = ET.SubElement(outfit_font, wtag("embedBold"))
    embed_bold.set(f"{{{R}}}id", "rId2")
    embed_bold.set(wtag("fontKey"), "{B2C3D4E5-F6A7-8901-BCDE-F12345678901}")

    (work / "word/fontTable.xml").write_bytes(serialize_xml(font_table))

    settings_path = work / "word/settings.xml"
    settings = ET.fromstring(settings_path.read_bytes())
    for tag in ("embedTrueTypeFonts", "saveSubsetFonts"):
        if settings.find(f"w:{tag}", NS) is None:
            ET.SubElement(settings, wtag(tag))
    settings_path.write_bytes(serialize_xml(settings))

    ct_path = work / "[Content_Types].xml"
    ct = ct_path.read_text()
    if 'Extension="ttf"' not in ct:
        ct = ct.replace(
            '<Default Extension="png"',
            '<Default Extension="ttf" ContentType="application/x-font-ttf"/><Default Extension="png"',
        )
    ct_path.write_text(ct)


def ensure_outfit_fonts() -> None:
    """Download valid Outfit TTF files if missing or corrupt."""
    import urllib.request

    FONTS_DIR.mkdir(parents=True, exist_ok=True)
    targets = {
        FONTS_DIR / "Outfit-Regular.ttf": OUTFIT_REGULAR_URL,
        FONTS_DIR / "Outfit-Bold.ttf": OUTFIT_BOLD_URL,
    }
    for path, url in targets.items():
        if path.exists() and path.read_bytes()[:4] == b"\x00\x01\x00\x00":
            continue
        urllib.request.urlretrieve(url, path)


def install_outfit_system_fonts() -> None:
    """Install Outfit for local renderers (optional; LO uses doc runs)."""
    ensure_outfit_fonts()
    dest = Path.home() / "Library/Fonts"
    dest.mkdir(parents=True, exist_ok=True)
    for name in ("Outfit-Regular.ttf", "Outfit-Bold.ttf"):
        shutil.copy2(FONTS_DIR / name, dest / name)


def read_sect_rel_ids(work: Path) -> tuple[str, str, str]:
    """Return (even_header_id, default_header_id, footer_id) from the source doc."""
    root = ET.fromstring((work / "word/document.xml").read_bytes())
    sect = root.find(".//w:sectPr", NS)
    even = default = footer = None
    for ref in sect.findall("w:headerReference", NS):
        rid = ref.get(f"{{{R}}}id")
        if ref.get(wtag("type")) == "even":
            even = rid
        elif ref.get(wtag("type")) == "default":
            default = rid
    fref = sect.find("w:footerReference", NS)
    if fref is not None:
        footer = fref.get(f"{{{R}}}id")
    header = default or even or "rId19"
    return even or header, header, footer or "rId20"


def update_sect_rel_ids(doc_xml: bytes, header_ids: tuple[str, str, str]) -> bytes:
    root = ET.fromstring(doc_xml)
    sect = root.find(".//w:sectPr", NS)
    for ref in list(sect.findall("w:headerReference", NS)):
        sect.remove(ref)
    for ref in list(sect.findall("w:footerReference", NS)):
        sect.remove(ref)
    ET.SubElement(
        sect,
        wtag("headerReference"),
        {wtag("type"): "even", f"{{{R}}}id": header_ids[0]},
    )
    ET.SubElement(
        sect,
        wtag("headerReference"),
        {wtag("type"): "default", f"{{{R}}}id": header_ids[1]},
    )
    ET.SubElement(
        sect,
        wtag("footerReference"),
        {wtag("type"): "default", f"{{{R}}}id": header_ids[2]},
    )
    return serialize_xml(root)


def strip_font_embedding(work: Path) -> None:
    fonts_dir = work / "word/fonts"
    if fonts_dir.exists():
        for path in fonts_dir.glob("*"):
            path.unlink()
    rels = work / "word/_rels/fontTable.xml.rels"
    if rels.exists():
        rels.unlink()
    root = ET.fromstring((work / "word/fontTable.xml").read_bytes())
    for font in root.findall("w:font", NS):
        for tag in ("embedRegular", "embedBold"):
            el = font.find(f"w:{tag}", NS)
            if el is not None:
                font.remove(el)
    (work / "word/fontTable.xml").write_bytes(serialize_xml(root))


def prepare_lo_export(work: Path) -> None:
    """LibreOffice PDF copy: KOM branding, cover logo, no font embedding."""
    copy_kom_branding(work)
    fix_cover_logo(work)
    strip_font_embedding(work)


def export_pdf_libreoffice(docx_path: Path, pdf_path: Path) -> None:
    if not LIBREOFFICE.exists():
        raise RuntimeError(f"LibreOffice not found at {LIBREOFFICE}")
    export_copy = docx_path.with_name("_lo-export-temp.docx")
    shutil.copy2(docx_path, export_copy)
    if pdf_path.exists():
        pdf_path.unlink()
    result = subprocess.run(
        [
            str(LIBREOFFICE),
            "--headless",
            "--convert-to",
            "pdf",
            "--outdir",
            str(pdf_path.parent),
            str(export_copy),
        ],
        capture_output=True,
        text=True,
        timeout=300,
    )
    generated = export_copy.with_suffix(".pdf")
    export_copy.unlink(missing_ok=True)
    if not generated.exists():
        raise RuntimeError(
            f"LibreOffice PDF export failed: {result.stderr or result.stdout}"
        )
    if generated != pdf_path:
        generated.replace(pdf_path)


def rebuild(work: Path, output: Path) -> None:
    if output.exists():
        output.unlink()
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as zout:
        for path in sorted(work.rglob("*")):
            if path.is_file() and path.suffix not in (".docx", ".pdf"):
                zout.write(path, path.relative_to(work).as_posix())


def patch_content_types(ct_path: Path) -> None:
    ct = ct_path.read_text()
    if 'Extension="jpeg"' not in ct:
        ct = ct.replace(
            '<Default Extension="png"',
            '<Default Extension="jpeg" ContentType="image/jpeg"/><Default Extension="png"',
        )
    if "/word/header2.xml" not in ct:
        ct = ct.replace(
            '<Override PartName="/word/header1.xml"',
            '<Override PartName="/word/header2.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml"/><Override PartName="/word/header1.xml"',
        )
    ct_path.write_text(ct)


def resolve_source(path: Path) -> Path:
    """Return a .docx path LibreOffice/zip can read (copy .DOC if needed)."""
    path = path.expanduser().resolve()
    if not path.exists():
        raise FileNotFoundError(path)
    if path.suffix.lower() == ".docx":
        return path
    dest = OUTPUT_DIR / f"{path.stem}.docx"
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, dest)
    return dest


def default_output_for(source: Path) -> Path:
    stem = source.stem
    if stem.endswith(" - KOM"):
        return OUTPUT_DIR / f"{stem}.docx"
    return OUTPUT_DIR / f"{stem} - KOM.docx"


def parse_args(argv: list[str] | None = None) -> ChapterMeta:
    parser = argparse.ArgumentParser(description="Reformat Indigo notes into KOM house style.")
    parser.add_argument("--source", type=Path, help="Raw Indigo .doc/.docx source file")
    parser.add_argument("--output", type=Path, help="Output .docx path")
    parser.add_argument("--level", help="Cover level line, e.g. 'Secondary 3 Additional Mathematics'")
    parser.add_argument("--chapter", type=int, help="Chapter number")
    parser.add_argument("--title", help="Chapter topic title (without 'Chapter N:')")
    parser.add_argument(
        "--outline",
        nargs="+",
        help="Lesson outline bullet points (space-separated strings)",
    )
    args = parser.parse_args(argv)

    meta = ChapterMeta(
        level=args.level or DEFAULT_META.level,
        chapter_num=args.chapter or DEFAULT_META.chapter_num,
        title=args.title or DEFAULT_META.title,
        lesson_outline=args.outline or list(DEFAULT_META.lesson_outline),
    )
    if args.source:
        meta.source = resolve_source(args.source)
    if args.output:
        meta.output = args.output.expanduser().resolve()
    elif args.source:
        meta.output = default_output_for(args.source.expanduser().resolve())
    else:
        meta.output = OUTPUT
    return meta


def run(meta: ChapterMeta) -> None:
    ensure_outfit_fonts()
    install_outfit_system_fonts()

    if WORK.exists():
        shutil.rmtree(WORK)
    WORK.mkdir()

    with zipfile.ZipFile(meta.source) as zin:
        zin.extractall(WORK)

    orig_header_ids = read_sect_rel_ids(WORK)

    with zipfile.ZipFile(TEMPLATE) as tz:
        template_num = tz.read("word/numbering.xml")
        template_doc = tz.read("word/document.xml")
        kom_footer = tz.read("word/footer1.xml")

    numbering_path = WORK / "word/numbering.xml"
    merged_num, outline_num_id = merge_outline_numbering(numbering_path.read_bytes(), template_num)
    merged_num, tutorial_num_id = add_tutorial_numbering(merged_num)
    numbering_path.write_bytes(merged_num)

    patch_content_types(WORK / "[Content_Types].xml")

    doc_path = WORK / "word/document.xml"
    doc_path.write_bytes(
        transform_document(
            doc_path.read_bytes(),
            template_doc,
            outline_num_id,
            tutorial_num_id,
            orig_header_ids,
            meta,
        )
    )

    styles_path = WORK / "word/styles.xml"
    styles_path.write_bytes(patch_styles(styles_path.read_bytes()))

    theme_path = WORK / "word/theme/theme1.xml"
    if theme_path.exists():
        theme_path.write_bytes(patch_theme(theme_path.read_bytes()))

    fix_cover_logo(WORK)

    # --- PDF export (LibreOffice + Outfit) ---
    work_lo = WORK.parent / ".tmp-lo-reformat"
    if work_lo.exists():
        shutil.rmtree(work_lo)
    shutil.copytree(WORK, work_lo)
    prepare_lo_export(work_lo)
    lo_docx = meta.output.parent / "_lo-export.docx"
    rebuild(work_lo, lo_docx)
    export_pdf_libreoffice(lo_docx, meta.output_pdf)
    lo_docx.unlink(missing_ok=True)
    shutil.rmtree(work_lo)
    print(f"Wrote {meta.output_pdf}")

    # --- Word export (full KOM branding) ---
    kom_header_ids = install_kom_headers_footers(WORK)
    doc_path.write_bytes(update_sect_rel_ids(doc_path.read_bytes(), kom_header_ids))
    (WORK / "word/footer1.xml").write_bytes(kom_footer)

    for part in ("word/header1.xml", "word/header2.xml", "word/footer1.xml"):
        part_path = WORK / part
        if part_path.exists():
            part_root = ET.fromstring(part_path.read_bytes())
            apply_outfit_fonts(part_root)
            part_path.write_bytes(serialize_xml(part_root))

    embed_outfit_fonts(WORK)
    rebuild(WORK, meta.output)
    print(f"Wrote {meta.output}")


def main() -> None:
    run(parse_args())


if __name__ == "__main__":
    main()
