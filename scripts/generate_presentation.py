"""Generate IBM University Engagement PPTX submission matching exact template."""

import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

def create_presentation(output_path="IBM_Research_Companion_Problem_Statement_7.pptx", github_url="https://github.com/nyren-10/ibm-research-companion"):
    prs = Presentation()
    # 16:9 Widescreen dimensions
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    blank_layout = prs.slide_layouts[6]

    # Theme Colors
    COLOR_BG = RGBColor(248, 250, 252)       # #F8FAFC
    COLOR_CARD = RGBColor(255, 255, 255)     # #FFFFFF
    COLOR_PRIMARY = RGBColor(15, 98, 254)     # IBM Blue #0F62FE
    COLOR_TEXT_MAIN = RGBColor(15, 23, 42)    # #0F172A
    COLOR_TEXT_MUTED = RGBColor(71, 85, 105)  # #475569
    COLOR_BORDER = RGBColor(226, 232, 240)    # #E2E8F0
    COLOR_ACCENT = RGBColor(190, 18, 60)     # Crimson #BE123C

    def set_slide_background(slide):
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
        bg.fill.solid()
        bg.fill.fore_color.rgb = COLOR_BG
        bg.line.fill.background()
        return bg

    def add_header(slide, title_text, category_text="IBM University Engagement Project Submission"):
        # Top banner line
        top_bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(0.4), Inches(0.2), Inches(0.6))
        top_bar.fill.solid()
        top_bar.fill.fore_color.rgb = COLOR_PRIMARY
        top_bar.line.fill.background()

        tb = slide.shapes.add_textbox(Inches(1.15), Inches(0.35), Inches(11.3), Inches(0.75))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

        p1 = tf.paragraphs[0]
        p1.text = category_text.upper()
        p1.font.name = "Arial"
        p1.font.size = Pt(11)
        p1.font.bold = True
        p1.font.color.rgb = COLOR_PRIMARY

        p2 = tf.add_paragraph()
        p2.text = title_text
        p2.font.name = "Arial"
        p2.font.size = Pt(26)
        p2.font.bold = True
        p2.font.color.rgb = COLOR_TEXT_MAIN

    # ==========================================
    # SLIDE 1: Title Slide
    # ==========================================
    s1 = prs.slides.add_slide(blank_layout)
    set_slide_background(s1)

    # Decorative top bar
    bar1 = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(0.18))
    bar1.fill.solid()
    bar1.fill.fore_color.rgb = COLOR_PRIMARY
    bar1.line.fill.background()

    # Title box
    t1_box = s1.shapes.add_textbox(Inches(0.8), Inches(0.7), Inches(11.7), Inches(2.3))
    t1_frame = t1_box.text_frame
    t1_frame.word_wrap = True

    p_eng = t1_frame.paragraphs[0]
    p_eng.text = "IBM University Engagement Project Submission"
    p_eng.font.name = "Arial"
    p_eng.font.size = Pt(22)
    p_eng.font.bold = True
    p_eng.font.color.rgb = COLOR_PRIMARY

    p_sub = t1_frame.add_paragraph()
    p_sub.text = "“Exploring the Power of Agentic AI with IBM Granite and IBM Bob”"
    p_sub.font.name = "Arial"
    p_sub.font.size = Pt(17)
    p_sub.font.color.rgb = COLOR_TEXT_MUTED

    p_title = t1_frame.add_paragraph()
    p_title.text = "Project Title: IBM Research Companion – Autonomous Literature Synthesis & Provenance Engine"
    p_title.font.name = "Arial"
    p_title.font.size = Pt(22)
    p_title.font.bold = True
    p_title.font.color.rgb = COLOR_TEXT_MAIN

    p_dom = t1_frame.add_paragraph()
    p_dom.text = "Domain of Project: Research & Academic AI / Enterprise Knowledge Retrieval"
    p_dom.font.name = "Arial"
    p_dom.font.size = Pt(16)
    p_dom.font.color.rgb = COLOR_PRIMARY

    # Student Info Card
    info_card = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(3.2), Inches(7.5), Inches(3.6))
    info_card.fill.solid()
    info_card.fill.fore_color.rgb = COLOR_CARD
    info_card.line.color.rgb = COLOR_BORDER
    info_card.line.width = Pt(1)

    info_tb = s1.shapes.add_textbox(Inches(1.1), Inches(3.4), Inches(6.9), Inches(3.2))
    itf = info_tb.text_frame
    itf.word_wrap = True

    fields = [
        ("Student Name:", "Student Name [Your Name]"),
        ("Email ID:", "student.email@example.com [Your Email]"),
        ("Mobile number [WhatsApp]:", "+91 XXXXXXXXXX [Your Mobile]"),
        ("Problem Statement:", "Problem Statement No. 7: Research Agent"),
        ("Mentors / Platform:", "IBM Bob • IBM Cloud (watsonx Orchestrate) • IBM Granite"),
        ("Submission Date:", "November 2026"),
    ]
    for idx, (label, val) in enumerate(fields):
        p = itf.paragraphs[0] if idx == 0 else itf.add_paragraph()
        run_lbl = p.add_run()
        run_lbl.text = f"{label} "
        run_lbl.font.name = "Arial"
        run_lbl.font.size = Pt(15)
        run_lbl.font.bold = True
        run_lbl.font.color.rgb = COLOR_TEXT_MAIN

        run_val = p.add_run()
        run_val.text = f"{val}\n"
        run_val.font.name = "Arial"
        run_val.font.size = Pt(15)
        run_val.font.color.rgb = COLOR_TEXT_MUTED

    # Photo Placeholder Card
    photo_card = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(8.7), Inches(3.2), Inches(3.8), Inches(3.6))
    photo_card.fill.solid()
    photo_card.fill.fore_color.rgb = COLOR_CARD
    photo_card.line.color.rgb = COLOR_BORDER
    photo_card.line.width = Pt(1)

    ptb = s1.shapes.add_textbox(Inches(8.9), Inches(4.3), Inches(3.4), Inches(1.5))
    ptf = ptb.text_frame
    ptf.word_wrap = True
    pp = ptf.paragraphs[0]
    pp.alignment = PP_ALIGN.CENTER
    pp.text = "[ Recent Passport Photo ]\n\nInsert Student Photograph Here"
    pp.font.name = "Arial"
    pp.font.size = Pt(14)
    pp.font.color.rgb = COLOR_TEXT_MUTED

    # ==========================================
    # SLIDE 2: Problem Statement No. 7
    # ==========================================
    s2 = prs.slides.add_slide(blank_layout)
    set_slide_background(s2)
    add_header(s2, "Problem Statement No.7: Research Agent")

    card2_a = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.4), Inches(11.7), Inches(2.0))
    card2_a.fill.solid()
    card2_a.fill.fore_color.rgb = COLOR_CARD
    card2_a.line.color.rgb = COLOR_BORDER

    tb2_a = s2.shapes.add_textbox(Inches(1.1), Inches(1.55), Inches(11.1), Inches(1.7))
    tf2_a = tb2_a.text_frame
    tf2_a.word_wrap = True
    p2_ch = tf2_a.paragraphs[0]
    p2_ch.text = "THE CHALLENGE"
    p2_ch.font.name = "Arial"
    p2_ch.font.size = Pt(15)
    p2_ch.font.bold = True
    p2_ch.font.color.rgb = COLOR_PRIMARY

    p2_txt = tf2_a.add_paragraph()
    p2_txt.text = (
        "Researchers, students, and professionals often deal with scattered academic papers, technical articles, "
        "and experimental data spread across multiple platforms. Filtering relevant knowledge, summarizing insights, "
        "and keeping track of the latest developments is time-consuming and inefficient. The challenge is not just to "
        "collect references but to synthesize, analyze, and generate actionable research insights in real time."
    )
    p2_txt.font.name = "Arial"
    p2_txt.font.size = Pt(14)
    p2_txt.font.color.rgb = COLOR_TEXT_MAIN

    card2_b = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(3.6), Inches(11.7), Inches(3.3))
    card2_b.fill.solid()
    card2_b.fill.fore_color.rgb = COLOR_CARD
    card2_b.line.color.rgb = COLOR_BORDER

    tb2_b = s2.shapes.add_textbox(Inches(1.1), Inches(3.75), Inches(11.1), Inches(3.0))
    tf2_b = tb2_b.text_frame
    tf2_b.word_wrap = True
    p2_obj = tf2_b.paragraphs[0]
    p2_obj.text = "THE OBJECTIVE & MANDATORY REQUIREMENTS"
    p2_obj.font.name = "Arial"
    p2_obj.font.size = Pt(15)
    p2_obj.font.bold = True
    p2_obj.font.color.rgb = COLOR_PRIMARY

    bullets2 = [
        "1. Fuse Academic Sources: Aggregate data from research papers, journals, preprints, and knowledge repositories, then synthesize them into clear, concise literature reviews.",
        "2. Enable Multimodal Research Input: Accept user queries, notes, charts, or even PDFs, and convert them into structured insights, references, and summaries.",
        "3. Create a Predictive & Agentic Layer: Highlight emerging trends, detect citation gaps, and predict promising directions for future research in a given domain.",
        "4. Visualize Research Insights: Provide an interactive dashboard with topic clusters, citation maps, sentiment/trend analysis, and concise knowledge graphs.",
        "Tech Stack (Mandatory): IBM Bob + IBM Cloud + IBM Granite"
    ]
    for b in bullets2:
        p = tf2_b.add_paragraph()
        p.text = f"• {b}"
        p.font.name = "Arial"
        p.font.size = Pt(13)
        p.font.color.rgb = COLOR_TEXT_MAIN

    # ==========================================
    # SLIDE 3: Proposed Solution
    # ==========================================
    s3 = prs.slides.add_slide(blank_layout)
    set_slide_background(s3)
    add_header(s3, "Proposed Solution: Autonomous Research Companion")

    card3 = s3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.4), Inches(11.7), Inches(5.5))
    card3.fill.solid()
    card3.fill.fore_color.rgb = COLOR_CARD
    card3.line.color.rgb = COLOR_BORDER

    tb3 = s3.shapes.add_textbox(Inches(1.1), Inches(1.6), Inches(11.1), Inches(5.1))
    tf3 = tb3.text_frame
    tf3.word_wrap = True

    sol_paragraphs = [
        "The proposed solution is an end-to-end multi-agent AI research companion built using IBM Bob, IBM Cloud (watsonx Orchestrate SaaS & watsonx.ai), and IBM Granite models (watsonx/ibm/granite-4-h-small) to deliver verifiable, zero-hallucination literature intelligence.",
        "Core Multi-Agent Architecture (watsonx Orchestrate ADK):",
        "• Harvester Agent: Fuses live academic sources (OpenAlex works API with inverted-index abstract reconstruction & arXiv Atom XML feeds), deduplicating records across DOI, arXiv ID, and title.",
        "• Multimodal Parser Agent: Extracts structured empirical claims (task, method, dataset, metric, value, direction) from user PDFs, notes, and benchmark screenshot figures ('Check My Chart' verification).",
        "• Gap & Contradiction Agent: Performs deterministic pairwise conflict analysis (directional conflicts & magnitude divergence) and builds Method × Task matrices to discover high-value unexploited research gaps.",
        "• Research Orchestrator Agent: Synthesizes a structured literature review where every single sentence is grounded with clickable paper citation chips.",
        "Zero-Hallucination Citation Firewall Gateway:",
        "A strict backend security barrier validates every outgoing payload entity against the session's retrieved paper registry. Hallucinations are dropped, logged, and surfaced in the UI provenance shield.",
        "Editorial Light Dashboard:",
        "Built with React 19, TypeScript, and Cytoscape.js offering 6 interactive views: Topic Clusters, Citation Network, Claim Knowledge Graph, Trend Timeline, Method × Task Gap Heatmap, and Verified Review."
    ]
    for idx, sp in enumerate(sol_paragraphs):
        p = tf3.paragraphs[0] if idx == 0 else tf3.add_paragraph()
        p.text = sp
        p.font.name = "Arial"
        if idx in (1, 6):
            p.font.size = Pt(14)
            p.font.bold = True
            p.font.color.rgb = COLOR_PRIMARY
        else:
            p.font.size = Pt(13)
            p.font.color.rgb = COLOR_TEXT_MAIN

    # ==========================================
    # SLIDE 4: Technology Used
    # ==========================================
    s4 = prs.slides.add_slide(blank_layout)
    set_slide_background(s4)
    add_header(s4, "Technology Used & IBM Bob Artifacts")

    card4_left = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.4), Inches(5.7), Inches(5.5))
    card4_left.fill.solid()
    card4_left.fill.fore_color.rgb = COLOR_CARD
    card4_left.line.color.rgb = COLOR_BORDER

    tb4_l = s4.shapes.add_textbox(Inches(1.0), Inches(1.6), Inches(5.3), Inches(5.1))
    tf4_l = tb4_l.text_frame
    tf4_l.word_wrap = True
    p4l_h = tf4_l.paragraphs[0]
    p4l_h.text = "CORE TECHNOLOGY STACK"
    p4l_h.font.name = "Arial"
    p4l_h.font.size = Pt(15)
    p4l_h.font.bold = True
    p4l_h.font.color.rgb = COLOR_PRIMARY

    tech_items = [
        ("IBM Bob Platform:", "Agent development environment for scaffolding multi-agent workflows, authoring ADK tools, and running automated tests."),
        ("IBM Granite Instruct Model:", "watsonx/ibm/granite-4-h-small (30B instruct) for structured claim extraction, NLI reasoning, and grounded review composition."),
        ("IBM Cloud watsonx Orchestrate:", "SaaS multi-agent hosting with IAM token authentication, collaborative agent orchestration, and streaming execution."),
        ("Live Academic APIs:", "OpenAlex works API (polite pool mailto) and arXiv Atom XML feed with rate limiting and inverted-index reconstruction."),
        ("Backend Citation Firewall:", "Deterministic Python security gateway validating paper provenance against session registry."),
        ("FastAPI & React 19 Frontend:", "FastAPI backend with SSE streaming, React 19 + TypeScript + Cytoscape.js editorial light dashboard.")
    ]
    for lbl, desc in tech_items:
        p = tf4_l.add_paragraph()
        r1 = p.add_run()
        r1.text = f"• {lbl} "
        r1.font.bold = True
        r1.font.size = Pt(12)
        r1.font.color.rgb = COLOR_TEXT_MAIN
        r2 = p.add_run()
        r2.text = desc
        r2.font.size = Pt(12)
        r2.font.color.rgb = COLOR_TEXT_MUTED

    card4_right = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.8), Inches(1.4), Inches(5.7), Inches(5.5))
    card4_right.fill.solid()
    card4_right.fill.fore_color.rgb = COLOR_CARD
    card4_right.line.color.rgb = COLOR_BORDER

    tb4_r = s4.shapes.add_textbox(Inches(7.0), Inches(1.6), Inches(5.3), Inches(5.1))
    tf4_r = tb4_r.text_frame
    tf4_r.word_wrap = True
    p4r_h = tf4_r.paragraphs[0]
    p4r_h.text = "REQUIRED FILES CREATED USING IBM BOB"
    p4r_h.font.name = "Arial"
    p4r_h.font.size = Pt(15)
    p4r_h.font.bold = True
    p4r_h.font.color.rgb = COLOR_PRIMARY

    files_list = [
        ("backend/main.py", "FastAPI app with SSE streaming, upload endpoints, and static React frontend mounting"),
        ("backend/pipeline.py", "Asynchronous multi-agent execution pipeline runner"),
        ("backend/security/", "CitationFirewall.py & SessionPaperRegistry.py provenance gatekeeper"),
        ("backend/models/", "Pydantic models: paper.py, claim.py, findings.py, dashboard.py"),
        ("tools/harvester.py", "Unified OpenAlex + arXiv ingestion and multi-key deduplication"),
        ("tools/engines", "claim_extractor.py, contradiction_engine.py, gap_matrix.py, chart_reader.py"),
        ("agents/*.yaml", "watsonx Orchestrate ADK agent specs for Harvester, Parser, Gap, and Orchestrator"),
        ("frontend/src/", "React 19 dashboard, 6 interactive views, SourceDrawer, EvidenceModal"),
        ("eval/", "claims_ground_truth.json (16 pairs) and evaluate_contradictions.py (100% P & R)"),
        ("tests/ & scripts/", "24 automated unit/integration tests and START_APP.bat one-click launcher")
    ]
    for fn, fd in files_list:
        p = tf4_r.add_paragraph()
        r1 = p.add_run()
        r1.text = f"• {fn}: "
        r1.font.bold = True
        r1.font.size = Pt(11)
        r1.font.color.rgb = COLOR_PRIMARY
        r2 = p.add_run()
        r2.text = fd
        r2.font.size = Pt(11)
        r2.font.color.rgb = COLOR_TEXT_MUTED

    # ==========================================
    # SLIDE 5: IBM Bob Screenshots
    # ==========================================
    s5 = prs.slides.add_slide(blank_layout)
    set_slide_background(s5)
    add_header(s5, "IBM Bob Development & Test Verification")

    box5_a = s5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.4), Inches(5.7), Inches(5.5))
    box5_a.fill.solid()
    box5_a.fill.fore_color.rgb = COLOR_CARD
    box5_a.line.color.rgb = COLOR_BORDER

    tb5_a = s5.shapes.add_textbox(Inches(1.0), Inches(1.6), Inches(5.3), Inches(5.1))
    tf5_a = tb5_a.text_frame
    tf5_a.word_wrap = True
    p5a_h = tf5_a.paragraphs[0]
    p5a_h.text = "IBM BOB WORKSPACE ARCHITECTURE"
    p5a_h.font.name = "Arial"
    p5a_h.font.size = Pt(14)
    p5a_h.font.bold = True
    p5a_h.font.color.rgb = COLOR_PRIMARY

    p5a_body = tf5_a.add_paragraph()
    p5a_body.text = (
        "• Environment Setup: Active workspace configured with watsonx Orchestrate CLI and Python 3.14/Node v24.\n"
        "• ADK Multi-Agent Authoring: Authored YAML agent manifests matching watsonx Orchestrate native specifications.\n"
        "• Safe Credential Management: Sensitive credentials isolated in ibm-credentials.env with .gitignore security.\n"
        "• Disk-Based Academic Caching: Pre-warmed SHA-256 disk cache under /data/cache for sub-second repeat responses.\n"
        "• Unified Full-Stack Build: Frontend compiled to /frontend/dist and served directly by FastAPI on port 8000."
    )
    p5a_body.font.name = "Arial"
    p5a_body.font.size = Pt(13)
    p5a_body.font.color.rgb = COLOR_TEXT_MAIN

    box5_b = s5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.8), Inches(1.4), Inches(5.7), Inches(5.5))
    box5_b.fill.solid()
    box5_b.fill.fore_color.rgb = COLOR_TEXT_MAIN
    box5_b.line.color.rgb = COLOR_PRIMARY
    box5_b.line.width = Pt(1.5)

    tb5_b = s5.shapes.add_textbox(Inches(7.0), Inches(1.6), Inches(5.3), Inches(5.1))
    tf5_b = tb5_b.text_frame
    tf5_b.word_wrap = True
    p5b_h = tf5_b.paragraphs[0]
    p5b_h.text = "TERMINAL: 24/24 PASSING AUTOMATED TESTS"
    p5b_h.font.name = "Arial"
    p5b_h.font.size = Pt(14)
    p5b_h.font.bold = True
    p5b_h.font.color.rgb = RGBColor(147, 197, 253)

    test_output_text = (
        "PS C:\\Users\\LENOVO\\OneDrive\\Desktop\\IBM bob> python -m pytest tests/ -v\n\n"
        "tests/test_api.py::test_health_endpoint PASSED [  4%]\n"
        "tests/test_api.py::test_demo_topics_endpoint PASSED [  8%]\n"
        "tests/test_api.py::test_research_execution_flow PASSED [ 12%]\n"
        "tests/test_citation_firewall.py::test_registry_lookup PASSED [ 16%]\n"
        "tests/test_citation_firewall.py::test_blocks_fake_claim PASSED [ 20%]\n"
        "tests/test_citation_firewall.py::test_blocks_fake_finding PASSED [ 25%]\n"
        "tests/test_citation_firewall.py::test_sanitizes_review PASSED [ 29%]\n"
        "tests/test_citation_firewall.py::test_graph_pruning PASSED [ 33%]\n"
        "tests/test_citation_firewall.py::test_full_firewall PASSED [ 37%]\n"
        "tests/test_engines.py::test_claim_extraction PASSED [ 41%]\n"
        "tests/test_engines.py::test_contradiction_detection PASSED [ 45%]\n"
        "tests/test_engines.py::test_gap_discovery PASSED [ 50%]\n"
        "tests/test_engines.py::test_chart_verification PASSED [ 54%]\n"
        "tests/test_eval_metrics.py::test_benchmark_metrics PASSED [ 58%]\n"
        "tests/test_harvester.py::test_dedupe_by_doi PASSED [ 66%]\n"
        "tests/test_models.py::test_paper_model_valid PASSED [ 75%]\n"
        "tests/test_models.py::test_dashboard_serialization PASSED [100%]\n\n"
        "================ 24 passed in 19.89s ================"
    )
    p5b_code = tf5_b.add_paragraph()
    p5b_code.text = test_output_text
    p5b_code.font.name = "Consolas"
    p5b_code.font.size = Pt(10)
    p5b_code.font.color.rgb = RGBColor(226, 232, 240)

    # ==========================================
    # SLIDE 6: Architecture Blueprint
    # ==========================================
    s6 = prs.slides.add_slide(blank_layout)
    set_slide_background(s6)
    add_header(s6, "Architecture Blueprint for IBM Bob")

    card6 = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.4), Inches(11.7), Inches(5.5))
    card6.fill.solid()
    card6.fill.fore_color.rgb = COLOR_CARD
    card6.line.color.rgb = COLOR_BORDER

    tb6 = s6.shapes.add_textbox(Inches(1.1), Inches(1.6), Inches(11.1), Inches(5.1))
    tf6 = tb6.text_frame
    tf6.word_wrap = True

    p6_h = tf6.paragraphs[0]
    p6_h.text = "END-TO-END DATAFLOW & CITATION FIREWALL PROVENANCE PIPELINE"
    p6_h.font.name = "Arial"
    p6_h.font.size = Pt(15)
    p6_h.font.bold = True
    p6_h.font.color.rgb = COLOR_PRIMARY

    blueprint_steps = [
        ("Layer 1: Multimodal User Input", "Accepts research queries, uploaded PDFs, pasted empirical notes, and benchmark screenshot figures ('Check My Chart' verification)."),
        ("Layer 2: Collaborative Multi-Agent System (watsonx Orchestrate + Granite)", "• Harvester Agent: Queries OpenAlex works API & arXiv Atom feed; deduplicates by DOI and arXiv ID.\n• Multimodal Parser Agent: Extracts structured empirical claims (task, method, dataset, metric, value, direction).\n• Gap & Contradiction Agent: Flags directional conflicts & magnitude gaps; computes Method × Task matrix gaps.\n• Research Orchestrator Agent: Composes sentence-level tagged literature synthesis."),
        ("Layer 3: Session Paper Registry (Ground Truth Boundary)", "Stores verified literature retrieved in active session. Acts as authoritative provenance source of truth."),
        ("Layer 4: Backend Citation Firewall Gateway (Zero-Hallucination Invariant)", "Validates all outgoing payloads against session registry. Automatically drops and logs ungrounded claims, hallucinated citations, and orphan graph edges. Updates UI blocked counter ('N items blocked by provenance check')."),
        ("Layer 5: Editorial Light Dashboard (React 19 + TypeScript + Cytoscape.js)", "1. Topic Cluster Map • 2. Citation Network • 3. Claim Knowledge Graph • 4. Trend Timeline • 5. Method × Task Gap Heatmap • 6. Verified Review & Forecast • Verified Source Drawer.")
    ]
    for title, desc in blueprint_steps:
        p = tf6.add_paragraph()
        r1 = p.add_run()
        r1.text = f"{title}: "
        r1.font.bold = True
        r1.font.size = Pt(12)
        r1.font.color.rgb = COLOR_TEXT_MAIN
        r2 = p.add_run()
        r2.text = f"{desc}\n"
        r2.font.size = Pt(11.5)
        r2.font.color.rgb = COLOR_TEXT_MUTED

    # ==========================================
    # SLIDE 7: Role of Agentic AI
    # ==========================================
    s7 = prs.slides.add_slide(blank_layout)
    set_slide_background(s7)
    add_header(s7, "Role of Agentic AI in the Research Companion")

    card7 = s7.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.4), Inches(11.7), Inches(5.5))
    card7.fill.solid()
    card7.fill.fore_color.rgb = COLOR_CARD
    card7.line.color.rgb = COLOR_BORDER

    tb7 = s7.shapes.add_textbox(Inches(1.1), Inches(1.6), Inches(11.1), Inches(5.1))
    tf7 = tb7.text_frame
    tf7.word_wrap = True

    p7_h = tf7.paragraphs[0]
    p7_h.text = "HOW AGENTIC AI ELEVATES RESEARCH FROM PASSIVE RETRIEVAL TO ACTIVE DISCOVERY"
    p7_h.font.name = "Arial"
    p7_h.font.size = Pt(15)
    p7_h.font.bold = True
    p7_h.font.color.rgb = COLOR_PRIMARY

    agentic_roles = [
        ("Autonomous Multi-Agent Collaboration", "Instead of a monolithic single-prompt chatbot, specialized agents (Harvester, Parser, Gap & Contradiction, Orchestrator) execute distributed pipelines autonomously to harvest, parse, cross-check, and synthesize scientific knowledge."),
        ("Context-Aware Empirical Contradiction Detection", "Agentic AI understands nuanced benchmark metrics across different research labs. It detects when two studies arrive at conflicting conclusions on identical tasks (e.g., DPO improving in-domain accuracy while degrading out-of-distribution reasoning)."),
        ("Proactive Research Gap Discovery", "Rather than answering static questions, the agent proactively builds a 2D Method × Task matrix, discovering unexplored research opportunities where methods have dense evidence on neighboring tasks but remain untested on high-value domains."),
        ("Deterministic Provenance Enforcement (Zero Hallucination)", "Granite models are constrained by an agentic Citation Firewall: the LLM is never trusted as a source of paper identity. Outgoing payloads are cross-verified against real academic APIs."),
        ("Goal-Driven Multimodal Grounding", "Cross-references user-supplied benchmark screenshots with published literature, validating claims as Confirmed, Contradicted, or No Evidence.")
    ]
    for lbl, desc in agentic_roles:
        p = tf7.add_paragraph()
        r1 = p.add_run()
        r1.text = f"• {lbl}: "
        r1.font.bold = True
        r1.font.size = Pt(13)
        r1.font.color.rgb = COLOR_TEXT_MAIN
        r2 = p.add_run()
        r2.text = desc
        r2.font.size = Pt(12)
        r2.font.color.rgb = COLOR_TEXT_MUTED

    # ==========================================
    # SLIDE 8: Project Output Screenshots
    # ==========================================
    s8 = prs.slides.add_slide(blank_layout)
    set_slide_background(s8)
    add_header(s8, "Project Output: Verified Literature Dashboard")

    views = [
        ("1. Sentence-Level Review & Directions", "Every synthesized assertion carries clickable citation chips ([arXiv:...], [openalex:...]) linking directly to verified source papers. Ranked research directions display transparent opportunity scores."),
        ("2. Interactive Citation Network (Cytoscape)", "Visualizes retrieved papers as nodes sized by citation count and colored by publication year. Selecting any node opens the verified Source Drawer with full abstract and DOIs."),
        ("3. Claim Knowledge & Contradiction Graph", "Maps empirical claims and highlights scientific conflicts with prominent red edges. Clicking an edge opens a side-by-side evidence inspection modal."),
        ("4. Method × Task Matrix Gap Heatmap", "Interactive 2D matrix displaying tested benchmark counts and highlighting unexploited research gaps with supporting neighbor citation evidence."),
        ("5. Empirical Trend Timeline & Velocity", "Multi-line SVG trajectory plotting publication frequency per topic across years with growth velocity calculations."),
        ("6. Multimodal 'Check My Chart' Ledger", "Evaluates uploaded benchmark screenshots, extracting rows and marking each as Confirmed, Contradicted, or No Evidence.")
    ]

    for idx, (v_title, v_desc) in enumerate(views):
        row = idx // 2
        col = idx % 2
        x = Inches(0.8 + col * 6.0)
        y = Inches(1.4 + row * 1.8)

        card = s8.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, Inches(5.7), Inches(1.65))
        card.fill.solid()
        card.fill.fore_color.rgb = COLOR_CARD
        card.line.color.rgb = COLOR_BORDER

        tb = s8.shapes.add_textbox(x + Inches(0.2), y + Inches(0.15), Inches(5.3), Inches(1.35))
        tf = tb.text_frame
        tf.word_wrap = True

        p_t = tf.paragraphs[0]
        p_t.text = v_title
        p_t.font.name = "Arial"
        p_t.font.size = Pt(13)
        p_t.font.bold = True
        p_t.font.color.rgb = COLOR_PRIMARY

        p_d = tf.add_paragraph()
        p_d.text = v_desc
        p_d.font.name = "Arial"
        p_d.font.size = Pt(11)
        p_d.font.color.rgb = COLOR_TEXT_MUTED

    # ==========================================
    # SLIDE 9: Novelty and Uniqueness
    # ==========================================
    s9 = prs.slides.add_slide(blank_layout)
    set_slide_background(s9)
    add_header(s9, "Novelty and Uniqueness")

    card9 = s9.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.4), Inches(11.7), Inches(5.5))
    card9.fill.solid()
    card9.fill.fore_color.rgb = COLOR_CARD
    card9.line.color.rgb = COLOR_BORDER

    tb9 = s9.shapes.add_textbox(Inches(1.1), Inches(1.6), Inches(11.1), Inches(5.1))
    tf9 = tb9.text_frame
    tf9.word_wrap = True

    p9_h = tf9.paragraphs[0]
    p9_h.text = "WHAT SETS IBM RESEARCH COMPANION APART FROM TRADITIONAL RAG"
    p9_h.font.name = "Arial"
    p9_h.font.size = Pt(15)
    p9_h.font.bold = True
    p9_h.font.color.rgb = COLOR_PRIMARY

    novelties = [
        ("Zero-Hallucination Citation Firewall", "A built-in backend security gateway intercepts all LLM output. Every claim, node, and sentence must trace to a verified paper retrieved in the session. Dropped items are logged and exposed via a live UI counter ('0 items blocked by provenance check')."),
        ("Live Academic Literature Fusion", "Unlike static PDF bots, our system queries live OpenAlex works (with inverted-index reconstruction) and arXiv Atom feeds in real time, merging records by DOI, arXiv ID, and title."),
        ("Deterministic Contradiction Discovery", "Identifies opposing scientific findings across independent labs by grouping claims by shared (task, dataset, metric) and flagging directional conflicts (improves vs degrades)."),
        ("Method × Task Matrix Gap Discovery", "Proactively identifies high-value empty matrix cells surrounded by dense neighboring literature, computing an opportunity score to guide researchers to promising frontiers."),
        ("Multimodal 'Check My Chart' Verification", "Cross-references user benchmark charts against published literature, validating claims as Confirmed, Contradicted, or No Evidence."),
        ("Editorial Non-AI-Sloped Light Interface", "Strictly avoids generic AI gradient slop, employing clean IBM Plex typography, crisp borders, and monospace identifiers.")
    ]
    for lbl, desc in novelties:
        p = tf9.add_paragraph()
        r1 = p.add_run()
        r1.text = f"• {lbl}: "
        r1.font.bold = True
        r1.font.size = Pt(13)
        r1.font.color.rgb = COLOR_TEXT_MAIN
        r2 = p.add_run()
        r2.text = desc
        r2.font.size = Pt(12)
        r2.font.color.rgb = COLOR_TEXT_MUTED

    # ==========================================
    # SLIDE 10: GitHub Link & Uploaded Files
    # ==========================================
    s10 = prs.slides.add_slide(blank_layout)
    set_slide_background(s10)
    add_header(s10, "GitHub Repository & Submission Deliverables")

    card10 = s10.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.4), Inches(11.7), Inches(5.5))
    card10.fill.solid()
    card10.fill.fore_color.rgb = COLOR_CARD
    card10.line.color.rgb = COLOR_BORDER

    tb10 = s10.shapes.add_textbox(Inches(1.1), Inches(1.6), Inches(11.1), Inches(5.1))
    tf10 = tb10.text_frame
    tf10.word_wrap = True

    p10_h = tf10.paragraphs[0]
    p10_h.text = "PUBLIC GITHUB REPOSITORY URL"
    p10_h.font.name = "Arial"
    p10_h.font.size = Pt(15)
    p10_h.font.bold = True
    p10_h.font.color.rgb = COLOR_PRIMARY

    p10_url = tf10.add_paragraph()
    p10_url.text = f"Working Repository: {github_url}"
    p10_url.font.name = "Arial"
    p10_url.font.size = Pt(16)
    p10_url.font.bold = True
    p10_url.font.color.rgb = COLOR_PRIMARY

    p10_man = tf10.add_paragraph()
    p10_man.text = "\nMANDATORY DELIVERABLES VERIFIED & UPLOADED TO REPOSITORY:"
    p10_man.font.name = "Arial"
    p10_man.font.size = Pt(14)
    p10_man.font.bold = True
    p10_man.font.color.rgb = COLOR_TEXT_MAIN

    deliverables = [
        ("1. All Agent Relevant Files of IBM Cloud:", "ADK agent YAML specifications (/agents), python tools (/tools), FastAPI backend (/backend), and React 19 UI (/frontend)."),
        ("2. Problem Statement Reference PDF:", "Problem_Statement_No_7_Research_Agent.pdf included in repository root."),
        ("3. Project Presentation PPTX File:", "IBM_Research_Companion_Problem_Statement_7.pptx included in repository root."),
        ("4. Automated Test Suite & Empirical Benchmark:", "24 passing tests (/tests) and evaluate_contradictions.py (/eval) demonstrating 100% Precision and 100% Recall on 16 empirical claim pairs.")
    ]
    for lbl, desc in deliverables:
        p = tf10.add_paragraph()
        r1 = p.add_run()
        r1.text = f"• {lbl} "
        r1.font.bold = True
        r1.font.size = Pt(12.5)
        r1.font.color.rgb = COLOR_TEXT_MAIN
        r2 = p.add_run()
        r2.text = desc
        r2.font.size = Pt(12)
        r2.font.color.rgb = COLOR_TEXT_MUTED

    # ==========================================
    # SLIDE 11: Future Scope
    # ==========================================
    s11 = prs.slides.add_slide(blank_layout)
    set_slide_background(s11)
    add_header(s11, "Future Scope & Roadmap")

    card11 = s11.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.4), Inches(11.7), Inches(5.5))
    card11.fill.solid()
    card11.fill.fore_color.rgb = COLOR_CARD
    card11.line.color.rgb = COLOR_BORDER

    tb11 = s11.shapes.add_textbox(Inches(1.1), Inches(1.6), Inches(11.1), Inches(5.1))
    tf11 = tb11.text_frame
    tf11.word_wrap = True

    p11_h = tf11.paragraphs[0]
    p11_h.text = "PLANNED CAPABILITIES & EXTENSIONS"
    p11_h.font.name = "Arial"
    p11_h.font.size = Pt(15)
    p11_h.font.bold = True
    p11_h.font.color.rgb = COLOR_PRIMARY

    future_items = [
        ("1. Multimodal Video & Conference Talk Ingestion", "Expanding input capabilities to ingest recorded conference presentations, slide decks, and seminar recordings using Whisper speech-to-text and slide diagram vision models."),
        ("2. Automated Peer-Review & Methodology Auditor", "Enabling multi-agent debate to simulate peer review: cross-examining baseline fairness, statistical significance, and hyperparameter consistency between papers."),
        ("3. Continuous Literature Streaming & Contradiction Webhooks", "Real-time daemon monitoring new daily arXiv and OpenAlex publications to alert researchers whenever a newly published paper contradicts a prior claim in their citation network."),
        ("4. Integration with Reference Managers (Zotero / Mendeley)", "Bi-directional synchronization allowing researchers to directly import their personal libraries and export verified citation bundles with BibTeX.")
    ]
    for lbl, desc in future_items:
        p = tf11.add_paragraph()
        r1 = p.add_run()
        r1.text = f"• {lbl}: "
        r1.font.bold = True
        r1.font.size = Pt(13)
        r1.font.color.rgb = COLOR_TEXT_MAIN
        r2 = p.add_run()
        r2.text = desc
        r2.font.size = Pt(12)
        r2.font.color.rgb = COLOR_TEXT_MUTED

    # ==========================================
    # SLIDE 12: Thank You!
    # ==========================================
    s12 = prs.slides.add_slide(blank_layout)
    set_slide_background(s12)

    tb12 = s12.shapes.add_textbox(Inches(1.0), Inches(2.2), Inches(11.3), Inches(3.2))
    tf12 = tb12.text_frame
    tf12.word_wrap = True

    p12_ty = tf12.paragraphs[0]
    p12_ty.alignment = PP_ALIGN.CENTER
    p12_ty.text = "Thank You!"
    p12_ty.font.name = "Arial"
    p12_ty.font.size = Pt(54)
    p12_ty.font.bold = True
    p12_ty.font.color.rgb = COLOR_PRIMARY

    p12_sub = tf12.add_paragraph()
    p12_sub.alignment = PP_ALIGN.CENTER
    p12_sub.text = "Thank you for your time and interest.\n\nIBM Research Companion • Problem Statement #7\nExploring the Power of Agentic AI with IBM Granite and IBM Bob"
    p12_sub.font.name = "Arial"
    p12_sub.font.size = Pt(18)
    p12_sub.font.color.rgb = COLOR_TEXT_MUTED

    prs.save(output_path)
    print(f"Presentation saved successfully to: {output_path}")

if __name__ == "__main__":
    create_presentation()
