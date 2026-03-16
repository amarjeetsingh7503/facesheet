import json
from datetime import datetime

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle,
    Paragraph,
    Spacer
)
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors

from pypdf import PdfReader, PdfWriter


# -----------------------------
# CLIENT CONFIGURATION
# -----------------------------

CLIENT_INFO = {
    "company_name": "Google",
    "address": "Sector 44, Gurgaon, India",
    "email": "contact@google.com",
    "phone": "+91 9876543210",
    "logo": "logo.png"
}

# Branding colors
BRAND = {
    "primary": colors.HexColor("#4285F4"),   # Google blue
    "secondary": colors.HexColor("#F1F6FE"),
    "text_dark": colors.HexColor("#333333")
}

styles = getSampleStyleSheet()


# -----------------------------
# FLATTEN JSON
# -----------------------------

def flatten_json(data, parent_key=""):

    items = []

    for k, v in data.items():

        new_key = f"{parent_key}.{k}" if parent_key else k

        if isinstance(v, dict):
            items.extend(flatten_json(v, new_key))

        elif isinstance(v, list):
            items.append((new_key, ", ".join(map(str, v))))

        else:
            items.append((new_key, str(v)))

    return items


# -----------------------------
# HEADER
# -----------------------------

def draw_header(canvas, doc):

    canvas.saveState()

    width, height = A4

    # Generated Date (TOP RIGHT)
    date = datetime.now().strftime("%d %b %Y")

    canvas.setFont("Helvetica", 8)
    canvas.drawRightString(width - 40, height - 30, f"Generated on {date}")

    # Logo
    logo = CLIENT_INFO.get("logo")
    if logo:
        canvas.drawImage(
            logo,
            40,
            height - 90,
            width=90,
            height=40,
            preserveAspectRatio=True,
            mask='auto'
        )

    # Company Info
    canvas.setFont("Helvetica-Bold", 14)
    canvas.drawString(140, height - 60, CLIENT_INFO["company_name"])

    canvas.setFont("Helvetica", 10)
    canvas.drawString(140, height - 75, CLIENT_INFO["address"])

    canvas.drawString(
        140,
        height - 90,
        f'{CLIENT_INFO["email"]} | {CLIENT_INFO["phone"]}'
    )

    # Brand Divider
    canvas.setStrokeColor(BRAND["primary"])
    canvas.setLineWidth(2)
    canvas.line(40, height - 105, width - 40, height - 105)

    canvas.restoreState()


# -----------------------------
# FOOTER
# -----------------------------

def draw_footer(canvas, doc):

    canvas.saveState()

    width, height = A4
    page_num = canvas.getPageNumber()

    # Footer line
    canvas.setStrokeColor(BRAND["primary"])
    canvas.setLineWidth(1)
    canvas.line(40, 35, width - 40, 35)

    canvas.setFont("Helvetica", 9)
    canvas.drawRightString(width - 40, 20, f"Page {page_num}")

    canvas.restoreState()


# -----------------------------
# CREATE TABLE PAGE
# -----------------------------

def create_table_pdf(data, output_pdf):

    elements = []

    title = Paragraph(
        f"<font color='{BRAND['primary']}'><b>Candidate Details</b></font>",
        styles["Title"]
    )

    elements.append(title)
    elements.append(Spacer(1, 20))

    rows = [["Field", "Value"]]

    flat_data = flatten_json(data)

    for key, value in flat_data:

        key_p = Paragraph(f"<b>{key}</b>", styles["Normal"])
        value_p = Paragraph(value, styles["Normal"])

        rows.append([key_p, value_p])

    table = Table(
        rows,
        colWidths=[2.2 * inch, 4.8 * inch],
        repeatRows=1
    )

    table.setStyle(TableStyle([

        # Header
        ("BACKGROUND", (0,0), (-1,0), BRAND["primary"]),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),

        # Grid
        ("GRID", (0,0), (-1,-1), 0.4, colors.grey),

        # Alignment
        ("VALIGN", (0,0), (-1,-1), "TOP"),

        # Padding
        ("LEFTPADDING", (0,0), (-1,-1), 8),
        ("RIGHTPADDING", (0,0), (-1,-1), 8),
        ("TOPPADDING", (0,0), (-1,-1), 6),
        ("BOTTOMPADDING", (0,0), (-1,-1), 6),

        # Zebra rows
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [
            colors.white,
            BRAND["secondary"]
        ])

    ]))

    elements.append(table)

    pdf = SimpleDocTemplate(
        output_pdf,
        pagesize=A4,
        leftMargin=40,
        rightMargin=40,
        topMargin=120,
        bottomMargin=50
    )

    pdf.build(
        elements,
        onFirstPage=draw_header,
        onLaterPages=draw_footer
    )


# -----------------------------
# MERGE PDFs
# -----------------------------

def merge_pdfs(table_pdf, original_pdf, final_pdf):

    writer = PdfWriter()

    table_reader = PdfReader(table_pdf)
    original_reader = PdfReader(original_pdf)

    for page in table_reader.pages:
        writer.add_page(page)

    for page in original_reader.pages:
        writer.add_page(page)

    with open(final_pdf, "wb") as f:
        writer.write(f)


# -----------------------------
# MAIN
# -----------------------------

def main():

    with open("data.json") as f:
        data = json.load(f)

    table_pdf = "table_page.pdf"

    create_table_pdf(data, table_pdf)

    merge_pdfs(
        table_pdf,
        "input.pdf",
        "output/final_output_color.pdf"
    )

    print("✅ PDF Generated Successfully")


if __name__ == "__main__":
    main()