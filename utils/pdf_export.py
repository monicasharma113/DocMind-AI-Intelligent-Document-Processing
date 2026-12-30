import html
import io
from datetime import datetime
from typing import Any, Dict, List

from reportlab.lib.pagesizes import letter
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer
from reportlab.lib.styles import getSampleStyleSheet


def export_chat_to_pdf_bytes(
    chat_title: str,
    messages: List[Dict[str, Any]],
) -> bytes:
    """
    Produces a PDF containing the given chat messages.
    """
    buffer = io.BytesIO()
    styles = getSampleStyleSheet()
    doc = SimpleDocTemplate(buffer, pagesize=letter, leftMargin=54, rightMargin=54, topMargin=54, bottomMargin=54)

    elements = []
    elements.append(Paragraph(f"<b>{html.escape(chat_title)}</b>", styles["Title"]))
    elements.append(Paragraph(f"Exported: {html.escape(datetime.utcnow().isoformat())} UTC", styles["BodyText"]))
    elements.append(Spacer(1, 14))

    for m in messages:
        role = m.get("role", "unknown").capitalize()
        content = m.get("content", "")
        safe_content = html.escape(content).replace("\n", "<br/>")
        elements.append(Paragraph(f"<b>{role}</b>", styles["Heading3"]))
        elements.append(Paragraph(safe_content, styles["BodyText"]))
        elements.append(Spacer(1, 16))

    doc.build(elements)
    buffer.seek(0)
    return buffer.read()

