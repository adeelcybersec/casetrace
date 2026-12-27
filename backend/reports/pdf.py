"""Make the PDF of an approved report. ReportLab's standard fonts show Latin letters only."""

import io
from html import escape

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

from evidence.models import DigitalFile

from .models import Report

STYLES = getSampleStyleSheet()


def paragraph(text: str, style: str = "BodyText") -> Paragraph:
    # ReportLab reads tags such as <b>, so the text of a person must be escaped.
    return Paragraph(escape(text).replace("\n", "<br/>"), STYLES[style])


def evidence_lines(report: Report) -> list[str]:
    lines = []
    for exhibit in report.case.exhibits.order_by("created_at"):
        lines.append(
            f"{exhibit.number}: {exhibit.make_model}, serial number {exhibit.serial_number}"
        )
        for file in exhibit.files.order_by("created_at"):
            typed = file.kind == DigitalFile.Kind.OUTSIDE
            source = " (typed by a person, not calculated by CaseTrace)" if typed else ""
            lines.append(f"{file.number}: {file.name}, SHA-256 {file.sha256}{source}")
    return lines


def report_pdf(report: Report, reviewer, approved_at) -> bytes:
    case = report.case
    parts = [
        paragraph(f"Report on case {case.number}", "Title"),
        paragraph(f"{case.title}. Version {report.version}."),
        paragraph(f"Authority: {case.authority}"),
        paragraph(f"Written by {report.author.name}. Approved by {reviewer.name}."),
        paragraph(f"Approved on {approved_at:%d %B %Y, %H:%M} UTC."),
    ]
    sections = [("Summary", [report.summary]), ("Method", [report.method])]
    for finding in report.findings.all():
        evidence = f" Evidence: {finding.exhibit.number}." if finding.exhibit else ""
        sections.append((f"Finding {finding.position}", [finding.text + evidence]))
    sections += [("Limits", [report.limits]), ("Evidence", evidence_lines(report))]
    for heading, texts in sections:
        parts += [Spacer(1, 8), paragraph(heading, "Heading2"), *map(paragraph, texts)]
    output = io.BytesIO()
    SimpleDocTemplate(output, pagesize=A4, title=f"{case.number} report").build(parts)
    return output.getvalue()
