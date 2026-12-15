from pathlib import Path
from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer

ROOT = Path(__file__).resolve().parents[1]


def make_pdf(filename: str, title: str, sections: list[tuple[str, str]]):
    out = ROOT / "docs" / filename
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="WLTitle", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=25, leading=30, textColor=HexColor("#164f37"), alignment=TA_CENTER, spaceAfter=24))
    styles.add(ParagraphStyle(name="WLHeading", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=15, leading=19, textColor=HexColor("#16704c"), spaceBefore=16, spaceAfter=7))
    styles.add(ParagraphStyle(name="WLBody", parent=styles["BodyText"], fontName="Helvetica", fontSize=10, leading=15, textColor=HexColor("#26352f"), spaceAfter=9))
    def footer(canvas, doc):
        canvas.saveState(); canvas.setFont("Helvetica", 8); canvas.setFillColor(HexColor("#6c7f74")); canvas.drawString(20*mm, 12*mm, "WasteLens AI | Local-first e-waste intelligence"); canvas.drawRightString(190*mm, 12*mm, f"Page {doc.page}"); canvas.restoreState()
    doc = SimpleDocTemplate(str(out), pagesize=A4, rightMargin=20*mm, leftMargin=20*mm, topMargin=18*mm, bottomMargin=20*mm)
    story = [Spacer(1, 18*mm), Paragraph(title, styles["WLTitle"]), Paragraph("Implementation documentation | Version 1.0", styles["WLBody"]), Spacer(1, 10*mm)]
    for heading, body in sections:
        story.extend([Paragraph(heading, styles["WLHeading"]), Paragraph(body.replace("&", "&amp;"), styles["WLBody"])])
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    return out


sections = [("Purpose", "WasteLens AI is a local-first platform for identifying electronic waste, recording condition evidence, and choosing transparent recovery pathways."), ("Architecture", "A React and Vite frontend calls a FastAPI service. SQLAlchemy persists assessments, components, feedback and rate cards in SQLite. Images are stored locally. The AI layer loads a WasteLens-specific MobileNetV3 checkpoint only when one exists."), ("Hybrid AI strategy", "MobileNetV3 is a general ImageNet backbone, not an e-waste classifier. The product therefore reports manual fallback until licensed e-waste images are used for transfer learning and held-out evaluation. Future specialised models cover components and condition."), ("Operations", "Run setup.bat, then start_all.bat. The API exposes health, AI status, prediction, feedback, assessment, inventory, analytics, CSV and rate-card routes. FastAPI interactive documentation is available at /docs."), ("Limitations", "No dataset, checkpoint, production accuracy or fabricated pricing is bundled. Confidence is a model score and not guaranteed real-world accuracy. Normal photos do not automatically verify damage or operational condition.")]
report_sections = [("Abstract", "WasteLens AI supports e-waste collectors, repair shops and recyclers with evidence-led assessment and recovery recommendations."), ("Problem statement", "E-waste decisions are often inconsistent and lack traceability. A local tool can preserve user evidence while avoiding unsupported claims."), ("System design", "The MVP combines a responsive dashboard, REST API, SQLite, local image storage and an extensible computer-vision service."), ("Algorithms", "Transparent recommendation rules use explicitly entered condition, operation and age. The model pipeline uses transfer learning and records model identity, timestamp and confidence."), ("Evaluation", "The repository includes validation, training and evaluation entry points. Accuracy, precision, recall, F1 and confusion matrices must be generated from a real held-out dataset before production claims."), ("Future scope", "Add licensed data, source-aware splitting, calibration, a fine-tuned checkpoint, component detection, damage assessment, authentication and audited market-rate sources."), ("References", "PyTorch and Torchvision provide the open-source model ecosystem. Dataset operators must record each image source and licence before training.")]
if __name__ == "__main__":
    make_pdf("WasteLens_AI_Build_Guide.pdf", "WasteLens AI Build Guide", sections)
    make_pdf("WasteLens_AI_Project_Report.pdf", "WasteLens AI Project Report", report_sections)
    print("Generated documentation PDFs")
