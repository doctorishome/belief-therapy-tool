"""Adds Brian's Therapeutic Relationship & Professional Boundaries addendum to the New Client Packet
as section 10 on a new page 10 (Dec 24, 2026). Works on the original 9-page packets kept in
backups/2026-12-24/, so it is safe to run again:

    python3 tools/add_boundaries_to_packet.py

Wording is Brian's own (his "Therapeutic Boundaries Consent Checklist", 2025).
The "Thank you" line moves from the bottom of page 9 to the end of page 10.
"""
import io, json, pathlib
from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.lib.colors import Color, white
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "backups" / "2026-12-24"
OUT = ROOT / "counselors" / "forms"
FD = "/usr/share/fonts/truetype/"
pdfmetrics.registerFont(TTFont("Car", FD + "crosextra/Carlito-Regular.ttf"))
pdfmetrics.registerFont(TTFont("CarI", FD + "crosextra/Carlito-Italic.ttf"))
pdfmetrics.registerFont(TTFont("CarB", FD + "crosextra/Carlito-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Head", FD + "dejavu/DejaVuSerif-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Sym", FD + "dejavu/DejaVuSans.ttf"))
NAVY = Color(0.1216, 0.1647, 0.2667)
GOLD = Color(0.7882, 0.6588, 0.2980)
GREY = Color(1 / 3, 1 / 3, 1 / 3)
H = 792
L, R = 58, 554

TITLE = ["10. THERAPEUTIC RELATIONSHIP & PROFESSIONAL BOUNDARIES", "(CONFIDENTIALITY ADDENDUM)"]
INTRO = ("As part of our commitment to providing a safe, respectful, and effective therapeutic environment, "
         "the following clarifies the boundaries of the professional counseling relationship.")
POINTS = [
    "The counseling relationship is a professional, not a personal relationship. All interactions between the counselor and client must remain within the scope of therapy, and no additional relationships (for example, friendships, business relationships, or romantic relationships) should be sought or initiated by the counselor or client.",
    "Physical contact beyond a handshake is not part of the therapeutic process and will not be initiated by the counselor, and should not be initiated by the client.",
    "Any communications outside of the counseling session (e.g., phone, email) are limited to logistical matters such as scheduling. No personal or private conversations should be sought or engaged in by the counselor and/or client.",
    "Although sexual topics may be part of the counseling process, the client and the counselor must completely refrain from any attempts to be sexually provocative or seductive, or encourage or initiate a romantic or physical relationship.",
    "In order to promote a professional relationship, clients are requested to wear modest attire and refrain from wearing clothes that may be considered sexually provocative or seductive.",
    "If at any point you feel uncomfortable or unclear about the boundaries of our relationship, you are encouraged to raise this in session.",
    "Please understand that your counselor is ethically obligated to maintain firm professional boundaries, and any behavior that may be perceived as sexually suggestive or provocative by you, the client, may lead to termination of the counseling relationship and referral to another counselor (after appropriate discussion with you, the client).",
]
SEC = "10. Therapeutic Relationship & Professional Boundaries (Confidentiality Addendum)"


def page10(fillable):
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=(612, H))
    fields = []
    y = H - 72
    c.setFillColor(NAVY); c.setFont("Head", 12)
    for line in TITLE:
        c.drawString(L, y - 10, line); y -= 18
    c.setStrokeColor(GOLD); c.setLineWidth(1.5); c.line(L, y + 2, R, y + 2)
    y -= 16
    c.setFillColor(Color(0, 0, 0))
    def para(text, x, w, font="Car", size=10.5, lead=15.5):
        nonlocal y
        c.setFont(font, size)
        for ln in simpleSplit(text, font, size, w):
            c.drawString(x, y, ln); y -= lead
    para(INTRO, L, R - L)
    y -= 6
    c.setFont("CarI", 10.5); c.drawString(L, y, "Please initial each item:"); y -= 18
    for i, t in enumerate(POINTS, 1):
        c.setFont("Car", 10.5)
        c.drawString(L + 8, y, "______")
        if fillable:
            fields.append((f"s9_boundaries_item{i}", "initials", f"Initials, item {i}", L + 8, y - 3, L + 38, y + 11))
        para(t, L + 46, R - L - 46)
        y -= 5
    y -= 10
    rows = [
        ("Client (or parent/guardian) signature: ", 215, "signature", "Date: ", 75),
        ("Printed name: ", 230, "text", "Initials: ", 32),
    ]
    names = [("s9_boundaries_signature", "Client (or parent/guardian) signature (type full name to sign, or sign by hand when printed)", "s9_boundaries_date", "Date (signature)", "date"),
             ("s9_boundaries_printed_name", "Printed name", "s9_boundaries_initials", "Initials", "initials")]
    c.setStrokeColor(Color(0, 0, 0)); c.setLineWidth(0.6)
    for (lab, w1, t1, lab2, w2), (n1, l1, n2, l2, t2) in zip(rows, names):
        c.setFont("Car", 10.5)
        x = L; c.drawString(x, y, lab); x += pdfmetrics.stringWidth(lab, "Car", 10.5)
        c.line(x, y - 2, x + w1, y - 2)
        if fillable: fields.append((n1, t1, l1, x, y - 3, x + w1, y + 11))
        x += w1 + 18; c.drawString(x, y, lab2); x += pdfmetrics.stringWidth(lab2, "Car", 10.5)
        c.line(x, y - 2, x + w2 * (2.3 if w2 < 40 else 1), y - 2)
        if fillable: fields.append((n2, t2, l2, x, y - 3, x + w2 * (2.3 if w2 < 40 else 1), y + 11))
        y -= 22
    y -= 14
    c.setStrokeColor(GOLD); c.setLineWidth(0.9); c.line(L, y + 12, R, y + 12)
    c.setFillColor(NAVY); c.setFont("CarI", 10.5)
    c.drawCentredString(306, y - 2, "Thank you. We look forward to meeting you.")
    c.setFillColor(GREY)
    c.setFont("CarI", 8); c.drawString(201, H - 755, "Draft – review with your state rules/attorney before use")
    c.setFont("Car", 8); c.drawString(390, H - 755, "Page 10")
    if fillable:
        for name, typ, label, x0, y0, x1, y1 in fields:
            c.acroForm.textfield(name=name, tooltip=label, x=x0, y=y0, width=x1 - x0, height=y1 - y0,
                                 borderWidth=0, fillColor=Color(0.93, 0.95, 1), fontName="Helvetica", fontSize=10)
    c.showPage(); c.save()
    return buf.getvalue(), fields


def cover_thank_you():
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=(612, H))
    c.setFillColor(white); c.setStrokeColor(white)
    c.rect(50, H - 612, 512, 26, stroke=0, fill=1)
    c.showPage(); c.save()
    return PdfReader(io.BytesIO(buf.getvalue())).pages[0]


def build(name, fillable):
    w = PdfWriter(clone_from=str(SRC / name))
    w.pages[8].merge_page(cover_thank_you())
    data, fields = page10(fillable)
    w.append(PdfReader(io.BytesIO(data)))
    if fillable:
        w.set_need_appearances_writer(True)
    with open(OUT / name, "wb") as f:
        w.write(f)
    return fields


def main():
    build("New-Client-Packet.pdf", False)
    fields = build("New-Client-Packet-fillable.pdf", True)
    m = json.loads((SRC / "packet-fillable-field-map.json").read_text())
    m["pages"] = 10
    for name, typ, label, x0, y0, x1, y1 in fields:
        m["fields"].append({"name": name, "type": typ, "page": 10, "label": label, "section": SEC,
                            "rect": [round(x0, 1), round(H - y1, 1), round(x1, 1), round(H - y0, 1)]})
    m["field_count"] = len(m["fields"])
    (OUT / "packet-fillable-field-map.json").write_text(json.dumps(m, indent=1))


if __name__ == "__main__":
    main()
