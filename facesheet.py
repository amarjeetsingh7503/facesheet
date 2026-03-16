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
    "logo": "logo.png"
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

    # Generated Date (Top Right)
    date = datetime.now().strftime("%d %b %Y")

    canvas.setFont("Helvetica", 8)
    canvas.drawRightString(width - 40, height - 30, f"Generated on {date}")

    # Logo
    logo = CLIENT_INFO.get("logo")
    if logo:
        canvas.drawImage(
            logo,
            480,
            height - 90,
            width=90,
            height=40,
            preserveAspectRatio=True,
            mask='auto'
        )

    # Divider Line
    canvas.setStrokeColor(colors.black)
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

    canvas.setStrokeColor(colors.black)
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
        "<b>Candidate Details</b>",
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

        ("BACKGROUND", (0,0), (-1,0), colors.lightgrey),
        ("GRID", (0,0), (-1,-1), 0.4, colors.grey),

        ("VALIGN", (0,0), (-1,-1), "TOP"),

        ("LEFTPADDING", (0,0), (-1,-1), 8),
        ("RIGHTPADDING", (0,0), (-1,-1), 8),
        ("TOPPADDING", (0,0), (-1,-1), 6),
        ("BOTTOMPADDING", (0,0), (-1,-1), 6)

    ]))

    elements.append(table)

    pdf = SimpleDocTemplate(
        output_pdf,
        pagesize=A4,
        leftMargin=40,
        rightMargin=40,
        topMargin=140,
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
        "output/final_output.pdf"
    )

    print("✅ PDF Generated Successfully")


if __name__ == "__main__":
    main()