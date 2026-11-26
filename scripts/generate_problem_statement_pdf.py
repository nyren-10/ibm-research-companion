"""Generate official Problem Statement No. 7 PDF."""

from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

def generate_pdf(output_path="Problem_Statement_No_7_Research_Agent.pdf"):
    doc = SimpleDocTemplate(
        output_path,
        pagesize=letter,
        rightMargin=54,
        leftMargin=54,
        topMargin=54,
        bottomMargin=54
    )
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        'MainTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=18,
        leading=22,
        textColor=colors.HexColor('#0f172a'),
        spaceAfter=14
    )

    h2_style = ParagraphStyle(
        'SectionHeading',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=14,
        leading=18,
        textColor=colors.HexColor('#1d4ed8'),
        spaceBefore=10,
        spaceAfter=8
    )

    body_style = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=11,
        leading=16,
        textColor=colors.HexColor('#334155'),
        spaceAfter=10
    )

    bullet_style = ParagraphStyle(
        'Bullet',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10.5,
        leading=15,
        textColor=colors.HexColor('#1e293b'),
        leftIndent=15,
        spaceAfter=6
    )

    story = []

    story.append(Paragraph("Problem Statement No.7: Research Agent", title_style))
    story.append(Spacer(1, 8))

    story.append(Paragraph("The Challenge", h2_style))
    story.append(Paragraph(
        "Researchers, students, and professionals often deal with scattered academic papers, technical articles, "
        "and experimental data spread across multiple platforms. Filtering relevant knowledge, summarizing insights, "
        "and keeping track of the latest developments is time-consuming and inefficient. The challenge is not just to "
        "collect references but to <b>synthesize, analyze, and generate actionable research insights in real time</b>.",
        body_style
    ))
    story.append(Spacer(1, 8))

    story.append(Paragraph("The Objective", h2_style))
    story.append(Paragraph(
        "Build an agentic AI application that acts as an intelligent research companion. The solution should:",
        body_style
    ))

    objectives = [
        "<b>1. Fuse Academic Sources:</b> Aggregate data from research papers, journals, preprints, and knowledge repositories, then synthesize them into clear, concise literature reviews.",
        "<b>2. Enable Multimodal Research Input:</b> Accept user queries, notes, charts, or even PDFs, and convert them into structured insights, references, and summaries.",
        "<b>3. Create a Predictive & Agentic Layer:</b> Highlight emerging trends, detect citation gaps, and predict promising directions for future research in a given domain.",
        "<b>4. Visualize Research Insights:</b> Provide an interactive dashboard with topic clusters, citation maps, sentiment/trend analysis, and concise knowledge graphs."
    ]
    for obj in objectives:
        story.append(Paragraph(obj, bullet_style))

    story.append(Spacer(1, 12))
    story.append(Paragraph("Tech Stack (Mandatory)", h2_style))
    story.append(Paragraph("• <b>IBM Bob + IBM Cloud + IBM Granite</b>", bullet_style))

    doc.build(story)
    print(f"Generated {output_path} successfully.")

if __name__ == "__main__":
    generate_pdf()
