
from io import BytesIO
from datetime import datetime
from decimal import Decimal
from xml.sax.saxutils import escape

import pandas as pd

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter


def _clean_value(value):
    """Convert database and pandas values into report-friendly values."""
    if value is None:
        return ""

    try:
        if pd.isna(value):
            return ""
    except (TypeError, ValueError):
        pass

    if isinstance(value, Decimal):
        return float(value)

    if isinstance(value, pd.Timestamp):
        return value.to_pydatetime()

    if hasattr(value, "item"):
        try:
            return value.item()
        except (ValueError, TypeError):
            pass

    return value


def generate_pdf_report(question, sql, df, insights=None):
    """Generate a PDF report and return it as bytes."""

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        rightMargin=15 * mm,
        leftMargin=15 * mm,
        topMargin=15 * mm,
        bottomMargin=15 * mm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        alignment=TA_CENTER,
        fontSize=20,
        spaceAfter=15
    )

    normal_style = styles["BodyText"]

    story = []

    story.append(Paragraph("QueryMindAI - Business Analytics Report", title_style))
    story.append(Paragraph(
        f"Generated on: {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}",
        normal_style
    ))
    story.append(Spacer(1, 12))

    story.append(Paragraph("<b>Business Question</b>", styles["Heading2"]))
    story.append(Paragraph(escape(str(question)), normal_style))
    story.append(Spacer(1, 10))

    story.append(Paragraph("<b>Generated SQL Query</b>", styles["Heading2"]))
    story.append(Paragraph(
        escape(str(sql or "SQL query not available")).replace("\n", "<br/>"),
        normal_style
    ))
    story.append(Spacer(1, 12))

    story.append(Paragraph("<b>Query Results</b>", styles["Heading2"]))

    if df is not None and not df.empty:
        max_columns = 8
        max_rows = 100

        report_df = df.iloc[:max_rows, :max_columns]

        table_data = [
            [Paragraph(escape(str(column)), styles["BodyText"])
             for column in report_df.columns]
        ]

        for row in report_df.itertuples(index=False, name=None):
            table_data.append([
                Paragraph(
                    escape(str(_clean_value(value))),
                    ParagraphStyle(
                        "TableCell",
                        parent=styles["BodyText"],
                        fontSize=7
                    )
                )
                for value in row
            ])

        available_width = landscape(A4)[0] - 30 * mm
        column_width = available_width / max(len(report_df.columns), 1)

        result_table = Table(
            table_data,
            colWidths=[column_width] * len(report_df.columns),
            repeatRows=1
        )

        result_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#243B53")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1),
             [colors.white, colors.HexColor("#F1F5F9")]),
            ("FONTSIZE", (0, 0), (-1, -1), 7),
            ("PADDING", (0, 0), (-1, -1), 5)
        ]))

        story.append(result_table)

        if len(df) > max_rows or len(df.columns) > max_columns:
            story.append(Spacer(1, 8))
            story.append(Paragraph(
                "Note: The PDF displays up to 100 rows and 8 columns. "
                "Download the Excel report for the complete results.",
                normal_style
            ))
    else:
        story.append(Paragraph("No records were returned.", normal_style))

    if insights:
        story.append(Spacer(1, 15))
        story.append(Paragraph("<b>AI Business Insights</b>", styles["Heading2"]))

        for line in str(insights).splitlines():
            if line.strip():
                story.append(Paragraph(escape(line), normal_style))
                story.append(Spacer(1, 4))

    document.build(story)

    buffer.seek(0)
    return buffer.getvalue()


def generate_excel_report(question, sql, df, insights=None):
    """Generate an Excel workbook and return it as bytes."""

    workbook = Workbook()

    summary_sheet = workbook.active
    summary_sheet.title = "Report Summary"

    summary_sheet["A1"] = "QueryMindAI - Business Analytics Report"
    summary_sheet["A1"].font = Font(size=16, bold=True)

    summary_sheet["A3"] = "Generated On"
    summary_sheet["B3"] = datetime.now().strftime("%d-%m-%Y %H:%M:%S")

    summary_sheet["A4"] = "Business Question"
    summary_sheet["B4"] = str(question)

    summary_sheet["A6"] = "Generated SQL"
    summary_sheet["B6"] = str(sql or "SQL query not available")

    summary_sheet["A8"] = "AI Business Insights"
    summary_sheet["B8"] = str(insights or "No AI insights available.")

    summary_sheet.column_dimensions["A"].width = 25
    summary_sheet.column_dimensions["B"].width = 100

    for row in summary_sheet.iter_rows():
        for cell in row:
            cell.alignment = Alignment(
                vertical="top",
                wrap_text=True
            )

    summary_sheet.freeze_panes = "A3"

    results_sheet = workbook.create_sheet("Query Results")

    if df is not None and not df.empty:
        headers = [str(column) for column in df.columns]
        results_sheet.append(headers)

        for cell in results_sheet[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(
                fill_type="solid",
                fgColor="243B53"
            )
            cell.alignment = Alignment(
                horizontal="center",
                vertical="center"
            )

        for row in df.itertuples(index=False, name=None):
            cleaned_row = [_clean_value(value) for value in row]
            results_sheet.append(cleaned_row)

        results_sheet.freeze_panes = "A2"
        results_sheet.auto_filter.ref = results_sheet.dimensions

        for column_cells in results_sheet.columns:
            column_letter = get_column_letter(column_cells[0].column)

            max_length = max(
                len(str(cell.value or ""))
                for cell in column_cells
            )

            results_sheet.column_dimensions[column_letter].width = min(
                max(max_length + 2, 12),
                35
            )

        for row in results_sheet.iter_rows(min_row=2):
            for cell in row:
                cell.alignment = Alignment(
                    vertical="top",
                    wrap_text=True
                )

    else:
        results_sheet["A1"] = "No records were returned."

    buffer = BytesIO()
    workbook.save(buffer)
    buffer.seek(0)

    return buffer.getvalue()

 
from io import BytesIO
from datetime import datetime
from xml.sax.saxutils import escape

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter


def generate_pdf_report(question, sql, df, insights=None):
    """Generate a PDF report containing query details and results."""

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        rightMargin=15 * mm,
        leftMargin=15 * mm,
        topMargin=15 * mm,
        bottomMargin=15 * mm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        alignment=TA_CENTER,
        textColor=colors.HexColor("#174A7E"),
        spaceAfter=15
    )

    body_style = styles["BodyText"]
    small_style = ParagraphStyle(
        "Small",
        parent=body_style,
        fontSize=7,
        leading=9,
        wordWrap="CJK"
    )

    story = []

    story.append(Paragraph("DEEPu AI - Analytics Report", title_style))
    story.append(Paragraph(
        f"Generated: {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}",
        body_style
    ))
    story.append(Spacer(1, 12))

    story.append(Paragraph("<b>Question</b>", styles["Heading2"]))
    story.append(Paragraph(escape(str(question)), body_style))
    story.append(Spacer(1, 10))

    story.append(Paragraph("<b>Generated SQL</b>", styles["Heading2"]))
    safe_sql = escape(str(sql)).replace("\n", "<br/>")
    story.append(Paragraph(safe_sql, small_style))
    story.append(Spacer(1, 12))

    story.append(Paragraph("<b>Query Results</b>", styles["Heading2"]))

    if df is not None and not df.empty:
        # Limit PDF output to keep wide reports readable.
        pdf_df = df.iloc[:100, :10]

        headers = [Paragraph(escape(str(col)), small_style)
                   for col in pdf_df.columns]

        rows = [headers]

        for row in pdf_df.itertuples(index=False, name=None):
            rows.append([
                Paragraph(
                    escape("" if pd.isna(value) else str(value)),
                    small_style
                )
                for value in row
            ])

        table = Table(rows, repeatRows=1)

        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#174A7E")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
            ("FONTSIZE", (0, 0), (-1, -1), 7),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1),
             [colors.white, colors.HexColor("#EAF1F8")]),
        ]))

        story.append(table)

        if len(df) > 100 or len(df.columns) > 10:
            story.append(Spacer(1, 8))
            story.append(Paragraph(
                "Note: PDF displays a maximum of 100 rows and 10 columns.",
                small_style
            ))
    else:
        story.append(Paragraph("No query results available.", body_style))

    if insights:
        story.append(Spacer(1, 15))
        story.append(Paragraph("<b>AI Insights</b>", styles["Heading2"]))

        for line in str(insights).splitlines():
            if line.strip():
                story.append(Paragraph(escape(line), body_style))
                story.append(Spacer(1, 4))

    document.build(story)

    buffer.seek(0)
    return buffer.getvalue()


def generate_excel_report(question, sql, df, insights=None):
    """Generate an Excel workbook containing query details and results."""

    workbook = Workbook()

    summary = workbook.active
    summary.title = "Report Summary"

    summary.append(["DEEPu AI - Analytics Report"])
    summary.append(["Generated", datetime.now().strftime("%d-%m-%Y %H:%M:%S")])
    summary.append(["Question", str(question)])
    summary.append(["Generated SQL", str(sql)])
    summary.append(["AI Insights", str(insights or "No insights available")])

    summary["A1"].font = Font(size=16, bold=True, color="174A7E")

    for row in summary.iter_rows():
        for cell in row:
            cell.alignment = Alignment(
                vertical="top",
                wrap_text=True
            )

    summary.column_dimensions["A"].width = 20
    summary.column_dimensions["B"].width = 90

    results = workbook.create_sheet("Query Results")

    if df is not None and not df.empty:
        results.append([str(column) for column in df.columns])

        for row in df.itertuples(index=False, name=None):
            excel_row = []

            for value in row:
                if pd.isna(value):
                    excel_value = None
                elif isinstance(value, pd.Timestamp):
                    excel_value = value.to_pydatetime()
                elif hasattr(value, "item"):
                    excel_value = value.item()
                else:
                    excel_value = value

                excel_row.append(excel_value)

            results.append(excel_row)

        for cell in results[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(
                "solid",
                fgColor="174A7E"
            )
            cell.alignment = Alignment(wrap_text=True)

        results.freeze_panes = "A2"
        results.auto_filter.ref = results.dimensions

        for column_cells in results.columns:
            column_letter = get_column_letter(column_cells[0].column)

            max_length = max(
                len(str(cell.value or ""))
                for cell in column_cells
            )

            results.column_dimensions[column_letter].width = min(
                max(max_length + 2, 12),
                35
            )

    else:
        results.append(["No query results available"])

    buffer = BytesIO()
    workbook.save(buffer)
    buffer.seek(0)

    return buffer.getvalue()
