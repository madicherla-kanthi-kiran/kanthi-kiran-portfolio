"""Pure-Python stdlib single-page ATS-parseable resume PDF generator and verifier."""

from __future__ import annotations

import argparse
import os
import re
from dataclasses import dataclass
from typing import Sequence

_REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DEFAULT_OUTPUT = os.path.join(_REPO_ROOT, "resume.pdf")

# Page geometry: US Letter (612 x 792 pt)
PAGE_W = 612.0
PAGE_H = 792.0
MARGIN_X = 36.0
MARGIN_TOP = 32.0
MARGIN_BOTTOM = 28.0
CONTENT_W = PAGE_W - 2.0 * MARGIN_X

# Standard Adobe Helvetica / Helvetica-Bold glyph widths (in 1/1000 em)
_HELV_REGULAR_WIDTHS: dict[str, int] = {
    " ": 278, "!": 278, '"': 355, "#": 556, "$": 556, "%": 889, "&": 667, "'": 191,
    "(": 333, ")": 333, "*": 389, "+": 584, ",": 278, "-": 333, ".": 278, "/": 278,
    "0": 556, "1": 556, "2": 556, "3": 556, "4": 556, "5": 556, "6": 556, "7": 556,
    "8": 556, "9": 556, ":": 278, ";": 278, "<": 584, "=": 584, ">": 584, "?": 556,
    "@": 1015, "A": 667, "B": 667, "C": 722, "D": 722, "E": 667, "F": 611, "G": 778,
    "H": 722, "I": 278, "J": 500, "K": 667, "L": 556, "M": 833, "N": 722, "O": 778,
    "P": 667, "Q": 778, "R": 722, "S": 667, "T": 611, "U": 722, "V": 667, "W": 944,
    "X": 667, "Y": 667, "Z": 611, "[": 278, "\\": 278, "]": 278, "^": 469, "_": 556,
    "`": 333, "a": 556, "b": 556, "c": 500, "d": 556, "e": 556, "f": 278, "g": 556,
    "h": 556, "i": 222, "j": 222, "k": 500, "l": 222, "m": 833, "n": 556, "o": 556,
    "p": 556, "q": 556, "r": 333, "s": 500, "t": 278, "u": 556, "v": 500, "w": 722,
    "x": 500, "y": 500, "z": 500, "{": 334, "|": 260, "}": 334, "~": 584,
}

_HELV_BOLD_WIDTHS: dict[str, int] = {
    " ": 278, "!": 333, '"': 474, "#": 556, "$": 556, "%": 889, "&": 722, "'": 238,
    "(": 333, ")": 333, "*": 389, "+": 584, ",": 278, "-": 333, ".": 278, "/": 278,
    "0": 556, "1": 556, "2": 556, "3": 556, "4": 556, "5": 556, "6": 556, "7": 556,
    "8": 556, "9": 556, ":": 333, ";": 333, "<": 584, "=": 584, ">": 584, "?": 611,
    "@": 975, "A": 722, "B": 722, "C": 722, "D": 722, "E": 667, "F": 611, "G": 778,
    "H": 722, "I": 278, "J": 556, "K": 722, "L": 611, "M": 833, "N": 722, "O": 778,
    "P": 667, "Q": 778, "R": 722, "S": 667, "T": 611, "U": 722, "V": 667, "W": 944,
    "X": 667, "Y": 667, "Z": 611, "[": 333, "\\": 278, "]": 333, "^": 584, "_": 556,
    "`": 333, "a": 556, "b": 611, "c": 556, "d": 611, "e": 556, "f": 333, "g": 611,
    "h": 611, "i": 278, "j": 278, "k": 556, "l": 278, "m": 889, "n": 611, "o": 611,
    "p": 611, "q": 611, "r": 389, "s": 556, "t": 333, "u": 611, "v": 556, "w": 778,
    "x": 556, "y": 556, "z": 500, "{": 389, "|": 280, "}": 389, "~": 584,
}

# Colors (RGB 0..1)
NAVY = (0.059, 0.161, 0.259)     # #0F2942
ACCENT = (0.114, 0.306, 0.847)   # #1D4ED8
INK = (0.118, 0.145, 0.188)      # #1E2530
MUTED = (0.320, 0.365, 0.435)    # #525D6F
RULE = (0.796, 0.835, 0.882)     # #CBD5E1


def text_width(text: str, size: float, bold: bool = False) -> float:
    table = _HELV_BOLD_WIDTHS if bold else _HELV_REGULAR_WIDTHS
    return sum(table.get(ch, 556) for ch in text) * (size / 1000.0)


def _pdf_escape(text: str) -> bytes:
    raw = text.encode("cp1252", errors="replace")
    out = bytearray()
    for byte in raw:
        if byte in (40, 41, 92):  # (, ), \
            out.extend(b"\\")
            out.append(byte)
        elif 32 <= byte <= 126:
            out.append(byte)
        else:
            out.extend(f"\\{byte:03o}".encode("ascii"))
    return bytes(out)


def wrap_lines(text: str, max_width: float, size: float, bold: bool = False) -> list[str]:
    words = text.split()
    if not words:
        return []
    lines: list[str] = []
    cur = words[0]
    for word in words[1:]:
        cand = f"{cur} {word}"
        if text_width(cand, size, bold=bold) <= max_width - 4.0:
            cur = cand
        else:
            lines.append(cur)
            cur = word
    lines.append(cur)
    return lines


@dataclass
class LinkAnnot:
    x1: float
    y1: float
    x2: float
    y2: float
    uri: str


class SinglePageCanvas:
    """Minimal pure-Python PDF content stream builder for a single US Letter page."""

    def __init__(self) -> None:
        self.ops: list[bytes] = []
        self.links: list[LinkAnnot] = []
        self.y = PAGE_H - MARGIN_TOP

    def _font_id(self, bold: bool) -> str:
        return "/F2" if bold else "/F1"

    def draw_text(
        self,
        x: float,
        y: float,
        text: str,
        size: float,
        bold: bool = False,
        color: tuple[float, float, float] = INK,
    ) -> float:
        r, g, b = color
        encoded = _pdf_escape(text)
        self.ops.append(
            f"BT {self._font_id(bold)} {size:.2f} Tf {r:.3f} {g:.3f} {b:.3f} rg "
            f"1 0 0 1 {x:.2f} {y:.2f} Tm (".encode("ascii")
            + encoded
            + b") Tj ET\n"
        )
        return text_width(text, size, bold=bold)

    def draw_link(
        self,
        x: float,
        y: float,
        label: str,
        uri: str,
        size: float,
        bold: bool = False,
        color: tuple[float, float, float] = ACCENT,
    ) -> float:
        w = self.draw_text(x, y, label, size, bold=bold, color=color)
        self.links.append(LinkAnnot(x, y - 2.0, x + w, y + size * 0.9, uri))
        return w

    def draw_rule(self, y: float, thickness: float = 0.75, color: tuple[float, float, float] = RULE) -> None:
        r, g, b = color
        self.ops.append(
            f"q {r:.3f} {g:.3f} {b:.3f} RG {thickness:.2f} w "
            f"{MARGIN_X:.2f} {y:.2f} m {PAGE_W - MARGIN_X:.2f} {y:.2f} l S Q\n".encode("ascii")
        )

    def section_header(self, title: str) -> None:
        self.y -= 7.0
        self.draw_text(MARGIN_X, self.y, title.upper(), 10.0, bold=True, color=NAVY)
        self.y -= 4.0
        self.draw_rule(self.y, thickness=0.8, color=NAVY)
        self.y -= 13.5

    def draw_wrapped(
        self,
        text: str,
        x: float = MARGIN_X,
        max_width: float = CONTENT_W,
        size: float = 8.8,
        leading: float = 12.2,
        bold: bool = False,
        color: tuple[float, float, float] = INK,
    ) -> None:
        for line in wrap_lines(text, max_width, size, bold=bold):
            self.draw_text(x, self.y, line, size, bold=bold, color=color)
            self.y -= leading

    def draw_bullet(self, text: str, size: float = 8.6, leading: float = 12.0) -> None:
        bullet_x = MARGIN_X + 4.0
        text_x = MARGIN_X + 13.0
        avail = CONTENT_W - (text_x - MARGIN_X)
        lines = wrap_lines(text, avail, size, bold=False)
        for idx, line in enumerate(lines):
            if idx == 0:
                self.draw_text(bullet_x, self.y, "-", size, bold=True, color=ACCENT)
            self.draw_text(text_x, self.y, line, size, bold=False, color=INK)
            self.y -= leading

    def draw_labeled_line(
        self,
        label: str,
        body: str,
        size: float = 8.5,
        leading: float = 12.0,
    ) -> None:
        label_w = text_width(label + " ", size, bold=True)
        first_avail = CONTENT_W - label_w - 4.0
        words = body.split()
        first_words: list[str] = []
        rest_words: list[str] = []
        cur = ""
        for idx, word in enumerate(words):
            cand = word if not cur else f"{cur} {word}"
            if text_width(cand, size, bold=False) <= first_avail:
                cur = cand
                first_words.append(word)
            else:
                rest_words = words[idx:]
                break
        self.draw_text(MARGIN_X, self.y, label, size, bold=True, color=NAVY)
        if first_words:
            self.draw_text(MARGIN_X + label_w, self.y, " ".join(first_words), size, bold=False, color=INK)
        self.y -= leading
        if rest_words:
            self.draw_wrapped(
                " ".join(rest_words),
                x=MARGIN_X + 10.0,
                max_width=CONTENT_W - 10.0,
                size=size,
                leading=leading,
                bold=False,
                color=INK,
            )

    def render_pdf(self) -> bytes:
        if self.y < MARGIN_BOTTOM:
            raise RuntimeError(
                f"Resume overflowed single page (bottom y={self.y:.1f} < {MARGIN_BOTTOM})"
            )

        content = b"".join(self.ops)
        objects: list[bytes] = []

        objects.append(b"<< /Type /Catalog /Pages 2 0 R >>")
        objects.append(b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>")

        first_annot_id = 8
        annot_refs = " ".join(f"{first_annot_id + i} 0 R" for i in range(len(self.links)))
        annots_entry = f" /Annots [{annot_refs}]" if self.links else ""

        objects.append(
            (
                f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {PAGE_W:.0f} {PAGE_H:.0f}] "
                f"/Resources << /Font << /F1 4 0 R /F2 5 0 R >> >> "
                f"/Contents 6 0 R{annots_entry} >>"
            ).encode("ascii")
        )
        objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>")
        objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>")
        objects.append(
            f"<< /Length {len(content)} >>\nstream\n".encode("ascii") + content + b"endstream"
        )
        objects.append(
            b"<< /Title (Madicherla Kanthi Kiran - Resume) "
            b"/Author (Madicherla Kanthi Kiran) "
            b"/Subject (AI/ML, Computer Vision, GenAI & Full-Stack Engineer Resume) "
            b"/Creator (scripts/build_resume.py) >>"
        )

        for link in self.links:
            uri_escaped = link.uri.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
            objects.append(
                (
                    f"<< /Type /Annot /Subtype /Link "
                    f"/Rect [{link.x1:.2f} {link.y1:.2f} {link.x2:.2f} {link.y2:.2f}] "
                    f"/Border [0 0 0] "
                    f"/A << /S /URI /URI ({uri_escaped}) >> >>"
                ).encode("ascii")
            )

        buf = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
        offsets: list[int] = [0]
        for idx, obj in enumerate(objects, start=1):
            offsets.append(len(buf))
            buf.extend(f"{idx} 0 obj\n".encode("ascii"))
            buf.extend(obj)
            buf.extend(b"\nendobj\n")

        xref_pos = len(buf)
        buf.extend(f"xref\n0 {len(objects) + 1}\n".encode("ascii"))
        buf.extend(b"0000000000 65535 f \n")
        for off in offsets[1:]:
            buf.extend(f"{off:010d} 00000 n \n".encode("ascii"))

        buf.extend(
            (
                f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R /Info 7 0 R >>\n"
                f"startxref\n{xref_pos}\n%%EOF\n"
            ).encode("ascii")
        )
        return bytes(buf)


def _draw_inline_links(
    canvas: SinglePageCanvas,
    items: Sequence[tuple[str, str | None]],
    size: float = 8.1,
    leading: float = 12.0,
) -> None:
    x = MARGIN_X
    sep = "  |  "
    sep_w = text_width(sep, size, bold=False)
    for idx, (label, uri) in enumerate(items):
        if idx > 0:
            canvas.draw_text(x, canvas.y, sep, size, bold=False, color=MUTED)
            x += sep_w
        if uri:
            x += canvas.draw_link(x, canvas.y, label, uri, size, bold=False, color=ACCENT)
        else:
            x += canvas.draw_text(x, canvas.y, label, size, bold=False, color=INK)
    canvas.y -= leading


def build_resume_pdf(out_path: str = DEFAULT_OUTPUT) -> tuple[bytes, float, int]:
    """Build the single-page ATS resume PDF and write it to out_path."""
    c = SinglePageCanvas()

    # Header
    c.draw_text(MARGIN_X, c.y, "MADICHERLA KANTHI KIRAN", 18.0, bold=True, color=NAVY)
    c.y -= 21.0
    c.draw_text(
        MARGIN_X,
        c.y,
        "AI/ML, Computer Vision, GenAI & Full-Stack Engineer",
        10.2,
        bold=True,
        color=ACCENT,
    )
    c.y -= 14.5

    _draw_inline_links(
        c,
        [
            ("kanthikiran.22mis7234@vitapstudent.ac.in", "mailto:kanthikiran.22mis7234@vitapstudent.ac.in"),
            ("rockingkanthi12345@gmail.com", "mailto:rockingkanthi12345@gmail.com"),
            ("+91 9347902449", None),
        ],
        size=7.9,
        leading=12.0,
    )
    _draw_inline_links(
        c,
        [
            ("kanthi-kiran.vercel.app", "https://kanthi-kiran.vercel.app"),
            ("kanthi-kiran.vercel.app/demo.html", "https://kanthi-kiran.vercel.app/demo.html"),
            ("github.com/rockingkanthi12345-cell", "https://github.com/rockingkanthi12345-cell"),
            ("linkedin.com/in/kanthi-kiran-04a02b25a", "https://www.linkedin.com/in/kanthi-kiran-04a02b25a"),
        ],
        size=7.9,
        leading=12.0,
    )
    _draw_inline_links(
        c,
        [
            ("leetcode.com/u/kanthikiran1234", "https://leetcode.com/u/kanthikiran1234/"),
            ("hackerrank.com/profile/kanthikiran_22m1", "https://www.hackerrank.com/profile/kanthikiran_22m1"),
            ("Bhopal (Open to Hyderabad, Chennai, Bengaluru, Remote)", None),
        ],
        size=7.9,
        leading=11.0,
    )
    c.draw_rule(c.y, thickness=1.1, color=NAVY)
    c.y -= 9.0

    # Summary
    c.section_header("Summary")
    c.draw_wrapped(
        "M.Tech Integrated CSE student at VIT-AP University (2022-2027, CGPA 8.5/10, 0 backlogs) with 250+ DSA "
        "problems solved and hands-on engineering across Computer Vision, Hybrid RAG/MCP Agents, Resilient "
        "Backends, AppSec, and Quantum Optimization. Available for a 1-year internship (Jul 2026 - Jul 2027, college NOC ready).",
        size=8.6,
        leading=12.2,
    )

    # Education
    c.section_header("Education")
    edu_rows = [
        ("VIT-AP University", "M.Tech Integrated in Computer Science & Engineering  |  CGPA: 8.5 / 10 (0 backlogs)", "2022 - 2027"),
        ("Tirumala Junior College", "Class XII (MPC)  |  91.6%", "2022"),
        ("Narayana Olympiad School", "Class X  |  100%", "2020"),
    ]
    for school, detail, period in edu_rows:
        w_school = c.draw_text(MARGIN_X, c.y, school, 8.7, bold=True, color=NAVY)
        c.draw_text(MARGIN_X + w_school + 6.0, c.y, f"- {detail}", 8.5, bold=False, color=INK)
        p_w = text_width(period, 8.4, bold=True)
        c.draw_text(PAGE_W - MARGIN_X - p_w, c.y, period, 8.4, bold=True, color=MUTED)
        c.y -= 13.0

    # Key Engineering Projects
    c.section_header("Key Engineering Projects")

    projects = [
        (
            "Eco-Loop Building Agents (Honeywell_ECO)",
            "Python, EnergyPlus, MCP, Pytest",
            ("GitHub: Honeywell_ECO", "https://github.com/rockingkanthi12345-cell/Honeywell_ECO"),
            "Paired EnergyPlus thermal simulation with Model Context Protocol (MCP) agents to optimize HVAC scheduling "
            "under occupant comfort constraints, achieving 19% energy savings with 37/37 automated pytest checks passing.",
        ),
        (
            "Early Lung Cancer Detection",
            "TensorFlow, Inception V3, Random Forest, SMOTE",
            None,
            "Built a histopathology imaging classifier combining Inception V3 deep embeddings, SMOTE minority-class balancing, "
            "and a Random Forest ensemble, reaching >90% accuracy validated across Precision, Recall, F1, and ROC-AUC.",
        ),
        (
            "Cloth Defect Detection & Textile Marketplace + VisionGuard",
            "PyTorch, TensorFlow, CNN, OpenCV, YOLO",
            ("Live Vision Demo", "https://kanthi-kiran.vercel.app/demo.html#vision"),
            "Delivered a CNN defect & fiber classifier (cotton/silk/wool) for marketplace listings alongside VisionGuard "
            "(3x3 Sobel edge gradients, Otsu thresholding, iterative BFS region boxes, and automated A/B/Reject grading).",
        ),
        (
            "Hybrid RAG Search, Async Agent DAG & AppSec Policy Gate",
            "Python, BM25, TF-IDF, RRF, Asyncio, AST SAST, SARIF",
            ("Live RAG Demo", "https://kanthi-kiran.vercel.app/demo.html#rag"),
            "Implemented zero-API hybrid retrieval (Okapi BM25 + TF-IDF cosine + RRF with P@K/MRR/NDCG), Kahn topological "
            "DAG execution (bounded concurrency, retries, timeouts), and an AST SAST + secret-entropy gate emitting SARIF v2.1.0.",
        ),
        (
            "Quantum QUBO/QAOA Lab & Circuit Simulator",
            "Python, QUBO, QAOA, Simulated Annealing, Statevector Gates",
            ("Live QUBO Demo", "https://kanthi-kiran.vercel.app/demo.html#qubo"),
            "Built exact 2^n Max-Cut & task-allocation solvers, Simulated Annealing, and 1-layer QAOA statevector grid search, "
            "plus an H/X/Z/CNOT Bell-state simulator modeling depolarizing and bit-flip quantum noise channels.",
        ),
        (
            "Ziptrrip Full-Stack Todo App & Air Canvas",
            "React, Node.js, Express, REST API, OpenCV, MediaPipe",
            None,
            "Built Ziptrrip, a responsive React + Node.js/Express REST task application, and Air Canvas, a touchless real-time "
            "gesture drawing tool powered by OpenCV and MediaPipe hand-landmark tracking.",
        ),
    ]

    for title, stack, link_info, bullet in projects:
        w1 = c.draw_text(MARGIN_X, c.y, title, 8.8, bold=True, color=NAVY)
        c.draw_text(MARGIN_X + w1 + 5.0, c.y, f"|  {stack}", 7.9, bold=False, color=MUTED)
        if link_info is not None:
            lbl, uri = link_info
            lw = text_width(lbl, 7.9, bold=False)
            c.draw_link(PAGE_W - MARGIN_X - lw, c.y, lbl, uri, 7.9, bold=False, color=ACCENT)
        c.y -= 12.5
        c.draw_bullet(bullet, size=8.45, leading=11.8)
        c.y -= 2.5

    # Technical Skills
    c.section_header("Technical Skills")
    skill_lines = [
        ("Languages & Core:", "Python, Java, C++, TypeScript, JavaScript, SQL, Data Structures & Algorithms (250+ problems)"),
        ("AI / ML & Vision:", "PyTorch, TensorFlow, OpenCV, YOLO, Inception V3, MediaPipe, Scikit-learn, SMOTE, Sobel, Otsu, BFS"),
        ("GenAI & Agents:", "Hybrid RAG (Okapi BM25, TF-IDF Cosine, RRF), MCP Protocol, Transformer Attention, Int8 Vector Index, Agent DAGs"),
        ("Full-Stack & Systems:", "React, Next.js, Node.js, Express, MongoDB, REST APIs, Circuit Breakers, Token/Leaky Bucket Rate Limiters"),
        ("Security, MLOps & Quantum:", "Python AST SAST, SARIF v2.1.0, Strict CSP/HSTS, HMAC-SHA256, PSI/KS/ECE Drift, QUBO, QAOA, Bell States"),
        ("Tools & Verification:", "Git, GitHub Actions CI, Pytest, Pandas, Docker Basics, Vercel"),
    ]
    for label, body in skill_lines:
        c.draw_labeled_line(label, body, size=8.4, leading=12.0)

    # Certificates & Achievements
    c.section_header("Verified Certificates, Achievements & Languages")
    c.draw_labeled_line(
        "Certificates (9):",
        "Quantum Fundamentals 2025-2026 (Amaravati Quantum Valley / Qubitech / WISER); WISER Insider - BQPhy (2026); "
        "Oracle OCI AI Foundations (2026); Hashgraph Developer Course (2026); Wix Academy Optimization (Classical + AI + Quantum); "
        "CSI VIT-AP Web Development (2022-2023); Entrepreneurship Development (5-Day); Email Advantage - Next Nexus (VIT-AP, 2024); IGL Participation.",
        size=8.25,
        leading=11.8,
    )
    c.draw_labeled_line(
        "Achievements & Languages:",
        "250+ DSA problems solved across LeetCode & HackerRank | 100% Class X, 91.6% Class XII, 8.5/10 CGPA (0 backlogs) | "
        "Languages: English, Telugu | Internship Availability: July 2026 - July 2027 (VIT-AP NOC ready).",
        size=8.25,
        leading=11.8,
    )

    pdf_bytes = c.render_pdf()
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with open(out_path, "wb") as fh:
        fh.write(pdf_bytes)
    return pdf_bytes, c.y, len(c.links)


def check_resume_pdf(path: str = DEFAULT_OUTPUT) -> dict:
    """Verify PDF header, non-zero size, single-page count, and text parseability."""
    if not os.path.isfile(path):
        raise FileNotFoundError(f"Resume PDF not found: {path}")
    size = os.path.getsize(path)
    if size <= 0:
        raise ValueError(f"Resume PDF is empty: {path}")

    with open(path, "rb") as fh:
        raw = fh.read()
    if not raw.startswith(b"%PDF-"):
        raise ValueError("Missing %PDF- header")
    if b"%%EOF" not in raw[-64:]:
        raise ValueError("Missing %%EOF trailer")

    pages_count_match = re.search(rb"/Type\s*/Pages\b[^>]*?/Count\s+(\d+)", raw)
    page_objs = re.findall(rb"/Type\s*/Page\b(?!s)", raw)
    page_count = int(pages_count_match.group(1)) if pages_count_match else len(page_objs)
    if page_count != 1:
        raise ValueError(f"Expected 1 page, found {page_count}")

    uri_count = len(re.findall(rb"/Subtype\s*/Link\b", raw))

    extracted_chars = 0
    try:
        import pymupdf  # type: ignore

        doc = pymupdf.open(path)
        if len(doc) != 1:
            raise ValueError(f"pymupdf reported {len(doc)} pages (expected 1)")
        text = doc[0].get_text("text")
        extracted_chars = len(text.strip())
        if "MADICHERLA KANTHI KIRAN" not in text:
            raise ValueError("Expected candidate name missing from extracted PDF text")
        doc.close()
    except ImportError:
        pass

    return {
        "path": path,
        "size_bytes": size,
        "pages": page_count,
        "clickable_links": uri_count,
        "extracted_chars": extracted_chars,
        "status": "ok",
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build and verify single-page ATS resume PDF")
    parser.add_argument("--out", default=DEFAULT_OUTPUT, help="Output PDF path")
    parser.add_argument("--check", action="store_true", help="Verify existing PDF without rebuilding")
    args = parser.parse_args(argv)

    if args.check:
        report = check_resume_pdf(args.out)
        print("RESUME_CHECK:", report)
        return 0

    pdf_bytes, bottom_y, link_count = build_resume_pdf(args.out)
    report = check_resume_pdf(args.out)
    report["bottom_y_pt"] = round(bottom_y, 2)
    report["generated_links"] = link_count
    report["bytes_written"] = len(pdf_bytes)
    print("RESUME_BUILT:", report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
