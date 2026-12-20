
import os

from reportlab.lib import colors
from reportlab.lib.pagesizes import A5
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)


def generate_receipt(bill, order, output_folder="receipts"):

    os.makedirs(output_folder, exist_ok=True)

    filename = f"{bill['Bill_ID']}.pdf"
    filepath = os.path.join(output_folder, filename)

    document = SimpleDocTemplate(
        filepath,
        pagesize=A5,
        rightMargin=12 * mm,
        leftMargin=12 * mm,
        topMargin=12 * mm,
        bottomMargin=12 * mm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReceiptTitle",
        parent=styles["Title"],
        fontSize=20,
        textColor=colors.HexColor("#d62828"),
        alignment=1
    )

    elements = []

    elements.append(Paragraph("RESTAURANT RECEIPT", title_style))
    elements.append(Spacer(1, 8 * mm))

    elements.append(Paragraph(
        f"<b>Bill ID:</b> {bill['Bill_ID']}", styles["Normal"]
    ))

    elements.append(Paragraph(
        f"<b>Order ID:</b> {order['Order_ID']}", styles["Normal"]
    ))

    elements.append(Paragraph(
        f"<b>Customer:</b> {order.get('Customer_Name', 'Customer')}",
        styles["Normal"]
    ))

    elements.append(Paragraph(
        f"<b>Date:</b> {bill['Bill_Date']}", styles["Normal"]
    ))

    elements.append(Spacer(1, 6 * mm))

    table_data = [["Item", "Qty", "Price", "Total"]]

    for item in order.get("Items", []):
        table_data.append([
            item["Item_Name"],
            str(item["Quantity"]),
            f"Rs. {item['Unit_Price']:.2f}",
            f"Rs. {item['Total']:.2f}"
        ])

    items_table = Table(
        table_data,
        colWidths=[55 * mm, 12 * mm, 22 * mm, 25 * mm]
    )

    items_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#d62828")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 5),
        ("ALIGN", (1, 1), (-1, -1), "CENTER"),
    ]))

    elements.append(items_table)
    elements.append(Spacer(1, 7 * mm))

    summary = [
        ["Subtotal", f"Rs. {bill['Subtotal']:.2f}"],
        ["Discount", f"Rs. {bill['Discount']:.2f}"],
        ["Tax", f"Rs. {bill['Tax']:.2f}"],
        [
            f"Delivery ({bill.get('Delivery_Distance_KM', 0):.2f} km)",
            f"Rs. {bill.get('Delivery_Charge', 0):.2f}"
        ],
        ["Grand Total", f"Rs. {bill['Grand_Total']:.2f}"],
        ["Payment", bill["Payment_Method"]]
    ]

    summary_table = Table(
        summary,
        colWidths=[65 * mm, 45 * mm]
    )

    summary_table.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 5),
        ("FONTNAME", (0, 4), (-1, 4), "Helvetica-Bold"),
        ("TEXTCOLOR", (0, 4), (-1, 4), colors.HexColor("#d62828")),
    ]))

    elements.append(summary_table)
    elements.append(Spacer(1, 8 * mm))

    elements.append(Paragraph(
        "Thank you for visiting!",
        styles["Heading2"]
    ))

    document.build(elements)

    return filepath
