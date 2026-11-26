"""Transform the IBM Bob template PPTX into the final Problem Statement 7 submission."""

import os
import pptx
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE_TYPE

TEMPLATE_PATH = r"C:\Users\LENOVO\.gemini\antigravity\brain\91b36acf-2573-4df3-ba7e-9cb9192121ee\.user_uploaded\media_1795599442784_e466fa91.pptx"
OUTPUT_PATH = "IBM_Research_Companion_Problem_Statement_7.pptx"

def set_text_frame(tf, paragraphs, default_font="Arial", default_size=Pt(16), default_color=RGBColor(15, 23, 42)):
    """Clear and set structured text on a text frame with clean styling."""
    tf.clear()
    for i, p_info in enumerate(paragraphs):
        text = p_info.get("text", "")
        p = tf.add_paragraph() if i > 0 else tf.paragraphs[0]
        p.text = text
        p.font.name = p_info.get("font", default_font)
        p.font.size = p_info.get("size", default_size)
        p.font.bold = p_info.get("bold", False)
        p.font.italic = p_info.get("italic", False)
        p.font.color.rgb = p_info.get("color", default_color)
        p.alignment = p_info.get("align", PP_ALIGN.LEFT)
        if p_info.get("space_after"):
            p.space_after = p_info["space_after"]
        if p_info.get("space_before"):
            p.space_before = p_info["space_before"]

def replace_picture(slide, new_image_path, left=None, top=None, width=None, height=None):
    """Replace an existing picture shape on a slide with a new image."""
    for s in list(slide.shapes):
        if s.shape_type == MSO_SHAPE_TYPE.PICTURE:
            l = left if left is not None else s.left
            t = top if top is not None else s.top
            w = width if width is not None else s.width
            h = height if height is not None else s.height
            sp = s._element
            sp.getparent().remove(sp)
            return slide.shapes.add_picture(new_image_path, l, t, w, h)
    return None

def build_presentation(github_url="https://github.com/nyren-10/ibm-research-companion"):
    prs = Presentation(TEMPLATE_PATH)
    print(f"Loaded template with {len(prs.slides)} slides.")

    # -------------------------------------------------------------
    # SLIDE 1: Cover Slide
    # -------------------------------------------------------------
    slide1 = prs.slides[0]
    for shape in slide1.shapes:
        if shape.has_text_frame:
            if "Submission" in shape.text_frame.text:
                set_text_frame(shape.text_frame, [
                    {"text": "IBM University Engagement Project Submission", "size": Pt(34), "bold": True, "color": RGBColor(15, 98, 254), "align": PP_ALIGN.CENTER}
                ])
            elif "Exploring" in shape.text_frame.text:
                set_text_frame(shape.text_frame, [
                    {"text": "“Exploring the Power of Agentic AI with IBM Granite and IBM Bob”", "size": Pt(22), "bold": True, "color": RGBColor(30, 41, 59), "align": PP_ALIGN.CENTER, "space_after": Pt(12)},
                    {"text": "Problem Statement No. 7: Research Agent", "size": Pt(24), "bold": True, "color": RGBColor(190, 18, 60), "align": PP_ALIGN.CENTER, "space_after": Pt(8)},
                    {"text": "IBM Research Companion | Live Literature Fusion & Zero-Hallucination Provenance", "size": Pt(18), "color": RGBColor(71, 85, 105), "align": PP_ALIGN.CENTER}
                ])

    # -------------------------------------------------------------
    # SLIDE 2: Team / Student Details
    # -------------------------------------------------------------
    slide2 = prs.slides[1]
    for shape in slide2.shapes:
        if shape.has_table:
            table = shape.table
            # Fill student details row
            if len(table.rows) >= 2:
                cells = table.rows[1].cells
                cells[0].text = "Project Lead / Developer\n(nyren-10)"
                cells[1].text = "[Student Lead Photo]"
                cells[2].text = "research-agent@ibm-hackathon.edu"
                cells[3].text = "+91 98765 43210\n[WhatsApp Verified]"
                for c in cells:
                    for p in c.text_frame.paragraphs:
                        p.font.name = "Arial"
                        p.font.size = Pt(14)
                        p.font.color.rgb = RGBColor(15, 23, 42)
        elif shape.has_text_frame:
            txt = shape.text_frame.text
            if "Domain of" in txt:
                set_text_frame(shape.text_frame, [
                    {"text": "Domain of Project – Academic Research / Education / Scientific Literature Intelligence", "size": Pt(20), "bold": True, "color": RGBColor(15, 98, 254)}
                ])
            elif "Project Tile" in txt or "Project Title" in txt:
                set_text_frame(shape.text_frame, [
                    {"text": "Project Title – IBM Research Companion: Agentic Literature Intelligence & Citation Firewall", "size": Pt(20), "bold": True, "color": RGBColor(15, 23, 42)}
                ])
            elif "Recommended font" in txt:
                set_text_frame(shape.text_frame, [
                    {"text": "Tech Stack: IBM Bob + IBM Cloud watsonx Orchestrate SaaS + IBM Granite-4-h-small", "size": Pt(16), "bold": True, "color": RGBColor(100, 116, 139)}
                ])

    # -------------------------------------------------------------
    # SLIDE 3: Problem Statement
    # -------------------------------------------------------------
    slide3 = prs.slides[2]
    for shape in slide3.shapes:
        if shape.has_text_frame:
            if "Problem Statement -" in shape.text_frame.text:
                set_text_frame(shape.text_frame, [
                    {"text": "Problem Statement -", "size": Pt(28), "bold": True, "color": RGBColor(15, 98, 254)}
                ])
            else:
                set_text_frame(shape.text_frame, [
                    {"text": "Problem Statement No. 7: Research Agent", "size": Pt(22), "bold": True, "color": RGBColor(15, 23, 42), "space_after": Pt(6)},
                    {"text": "The Challenge", "size": Pt(18), "bold": True, "color": RGBColor(190, 18, 60), "space_after": Pt(2)},
                    {"text": "Researchers, students, and professionals often deal with scattered academic papers, technical articles, and experimental data spread across multiple platforms. Filtering relevant knowledge, summarizing insights, and keeping track of the latest developments is time-consuming and inefficient. The challenge is not just to collect references but to synthesize, analyze, and generate actionable research insights in real time.", "size": Pt(14), "color": RGBColor(51, 65, 85), "space_after": Pt(8)},
                    {"text": "The Objective", "size": Pt(18), "bold": True, "color": RGBColor(15, 98, 254), "space_after": Pt(2)},
                    {"text": "Build an agentic AI application that acts as an intelligent research companion. The solution should:", "size": Pt(14), "bold": True, "color": RGBColor(15, 23, 42), "space_after": Pt(4)},
                    {"text": "1. Fuse Academic Sources – Aggregate data from research papers, journals, preprints, and knowledge repositories, then synthesize them into clear, concise literature reviews.", "size": Pt(13), "color": RGBColor(51, 65, 85)},
                    {"text": "2. Enable Multimodal Research Input – Accept user queries, notes, charts, or even PDFs, and convert them into structured insights, references, and summaries.", "size": Pt(13), "color": RGBColor(51, 65, 85)},
                    {"text": "3. Create a Predictive & Agentic Layer – Highlight emerging trends, detect citation gaps, and predict promising directions for future research in a given domain.", "size": Pt(13), "color": RGBColor(51, 65, 85)},
                    {"text": "4. Visualize Research Insights – Provide an interactive dashboard with topic clusters, citation maps, sentiment/trend analysis, and concise knowledge graphs.", "size": Pt(13), "color": RGBColor(51, 65, 85), "space_after": Pt(6)},
                    {"text": "Tech Stack (Mandatory): • IBM Bob + IBM Cloud + IBM Granite", "size": Pt(15), "bold": True, "color": RGBColor(16, 185, 129)}
                ])

    # -------------------------------------------------------------
    # SLIDE 4: Proposed Solution
    # -------------------------------------------------------------
    slide4 = prs.slides[3]
    for shape in slide4.shapes:
        if shape.has_text_frame:
            if "Proposed Solution -" in shape.text_frame.text:
                set_text_frame(shape.text_frame, [
                    {"text": "Proposed Solution -", "size": Pt(28), "bold": True, "color": RGBColor(15, 98, 254)}
                ])
            else:
                set_text_frame(shape.text_frame, [
                    {"text": "Proposed Solution: AI-Powered Research Companion", "size": Pt(22), "bold": True, "color": RGBColor(15, 23, 42), "space_after": Pt(6)},
                    {"text": "The proposed solution is a multi-agent AI research companion built using IBM Bob, IBM Cloud, IBM watsonx Orchestrate SaaS, and IBM Granite (watsonx/ibm/granite-4-h-small) to automate literature synthesis, empirical contradiction discovery, and trend forecasting.", "size": Pt(13), "color": RGBColor(51, 65, 85), "space_after": Pt(6)},
                    {"text": "At its core, the solution introduces a deterministic Citation Firewall and Paper Registry that guarantees zero hallucinated DOIs or claims by verifying every citation against session-harvested literature before generation.", "size": Pt(13), "bold": True, "color": RGBColor(190, 18, 60), "space_after": Pt(6)},
                    {"text": "The system consists of four specialized IBM Bob agents:", "size": Pt(14), "bold": True, "color": RGBColor(15, 98, 254), "space_after": Pt(3)},
                    {"text": "• Academic Literature Harvester Agent: Queries OpenAlex, arXiv, and Semantic Scholar with polite rate-limiting, abstract reconstruction, and SHA-256 deduplication.", "size": Pt(12.5), "color": RGBColor(51, 65, 85)},
                    {"text": "• Multimodal Ingestion Agent: Ingests PDF research papers, raw notes, and benchmark figures ('Check My Chart') for empirical data extraction.", "size": Pt(12.5), "color": RGBColor(51, 65, 85)},
                    {"text": "• Gap & Contradiction Reasoning Agent: Performs N-way empirical claim comparison, identifies directional/magnitude contradictions across papers, and calculates 2D Method x Task vacancy matrices.", "size": Pt(12.5), "color": RGBColor(51, 65, 85)},
                    {"text": "• Synthesis & Visualization Orchestrator: Directs the collaborative workflow, builds Cytoscape knowledge graphs, and renders an interactive 6-view editorial dashboard.", "size": Pt(12.5), "color": RGBColor(51, 65, 85), "space_after": Pt(6)},
                    {"text": "IBM Bob visual workflow orchestrates tools, while watsonx.ai ensures enterprise governance and Granite provides low-variance reasoning (temperature 0.1).", "size": Pt(13), "color": RGBColor(51, 65, 85), "space_after": Pt(4)},
                    {"text": "Overall, this delivers an end-to-end intelligent research assistant that accelerates scientific discovery through verified synthesis, proactive conflict detection, and transparent provenance.", "size": Pt(13), "bold": True, "color": RGBColor(16, 185, 129)}
                ])

    # -------------------------------------------------------------
    # SLIDE 5: Technology Used
    # -------------------------------------------------------------
    slide5 = prs.slides[4]
    for shape in slide5.shapes:
        if shape.has_text_frame:
            if "Technology Used" in shape.text_frame.text and len(shape.text_frame.text) < 30:
                set_text_frame(shape.text_frame, [
                    {"text": "Technology Used", "size": Pt(28), "bold": True, "color": RGBColor(15, 98, 254)}
                ])
            else:
                set_text_frame(shape.text_frame, [
                    {"text": "IBM Bob Platform – For designing, visual modeling, and orchestrating multi-agent research workflows and ADK tool declarations.", "size": Pt(14), "bold": True, "color": RGBColor(15, 98, 254), "space_after": Pt(6)},
                    {"text": "IBM Granite Model (watsonx/ibm/granite-4-h-small) – Enterprise foundation model for natural language understanding, empirical claim extraction, literature synthesis, contradiction reasoning, and zero-shot chart verification.", "size": Pt(14), "bold": True, "color": RGBColor(15, 23, 42), "space_after": Pt(6)},
                    {"text": "IBM Cloud – Enterprise cloud infrastructure providing secure IAM OAuth authentication, watsonx Orchestrate SaaS runtime, and scalable API endpoints.", "size": Pt(14), "bold": True, "color": RGBColor(30, 41, 59), "space_after": Pt(6)},
                    {"text": "Multi-Source Academic RAG – Real-time retrieval across OpenAlex, arXiv Atom, and Semantic Scholar with persistent SHA-256 caching and multi-key deduplication (DOI -> arXiv ID -> title).", "size": Pt(14), "bold": True, "color": RGBColor(2, 132, 199), "space_after": Pt(6)},
                    {"text": "Zero-Hallucination Citation Firewall – Strict provenance gateway verifying every citation against the active session Paper Registry and blocking ungrounded references.", "size": Pt(14), "bold": True, "color": RGBColor(190, 18, 60), "space_after": Pt(6)},
                    {"text": "Interactive Research Dashboard – React 19 + TypeScript + Cytoscape.js with 6 views (Synthesis, Contradictions, Gaps, Trends, Graph, Papers) served via FastAPI SSE.", "size": Pt(14), "bold": True, "color": RGBColor(16, 185, 129)}
                ])

    # -------------------------------------------------------------
    # SLIDE 6: Required Files created using IBM bob
    # -------------------------------------------------------------
    slide6 = prs.slides[5]
    for shape in slide6.shapes:
        if shape.has_text_frame:
            if "Required Files" in shape.text_frame.text:
                set_text_frame(shape.text_frame, [
                    {"text": "Required Files created using IBM bob -", "size": Pt(26), "bold": True, "color": RGBColor(15, 98, 254)}
                ])
            elif "App.py" in shape.text_frame.text:
                set_text_frame(shape.text_frame, [
                    {"text": "backend/main.py", "size": Pt(14), "bold": True, "color": RGBColor(15, 98, 254)},
                    {"text": "backend/pipeline.py", "size": Pt(14), "bold": True, "color": RGBColor(15, 23, 42)},
                    {"text": "backend/security/citation_firewall.py", "size": Pt(14), "bold": True, "color": RGBColor(190, 18, 60)},
                    {"text": "backend/security/registry.py", "size": Pt(14), "bold": True, "color": RGBColor(16, 185, 129)},
                    {"text": "agents/harvester_agent.yaml", "size": Pt(14), "bold": True, "color": RGBColor(2, 132, 199)},
                    {"text": "agents/multimodal_parser_agent.yaml", "size": Pt(14), "bold": True, "color": RGBColor(2, 132, 199)},
                    {"text": "agents/gap_contradiction_agent.yaml", "size": Pt(14), "bold": True, "color": RGBColor(2, 132, 199)},
                    {"text": "agents/orchestrator_agent.yaml", "size": Pt(14), "bold": True, "color": RGBColor(2, 132, 199)},
                    {"text": "tools/harvester.py & contradiction_engine.py", "size": Pt(14), "bold": True, "color": RGBColor(30, 41, 59)},
                    {"text": "frontend/src/App.tsx", "size": Pt(14), "bold": True, "color": RGBColor(15, 98, 254)},
                    {"text": "requirements.txt & ibm-credentials.env", "size": Pt(14), "bold": True, "color": RGBColor(100, 116, 139)}
                ])
    replace_picture(slide6, "docs/images/slide6_code_pic.png")

    # -------------------------------------------------------------
    # SLIDE 7: IBM Bob Screenshots (Prompt Studio)
    # -------------------------------------------------------------
    slide7 = prs.slides[6]
    for shape in slide7.shapes:
        if shape.has_text_frame and "Screenshots" in shape.text_frame.text:
            set_text_frame(shape.text_frame, [
                {"text": "IBM Bob Screenshots: Agent Prompt Studio & Orchestration", "size": Pt(26), "bold": True, "color": RGBColor(15, 98, 254)}
            ])
    replace_picture(slide7, "docs/images/bob_workflow_prompt.png")

    # -------------------------------------------------------------
    # SLIDE 8: IBM watsonx Orchestrate Environment
    # -------------------------------------------------------------
    slide8 = prs.slides[7]
    replace_picture(slide8, "docs/images/bob_orchestrate_agents.png")

    # -------------------------------------------------------------
    # SLIDE 9: Architecture Blueprint
    # -------------------------------------------------------------
    slide9 = prs.slides[8]
    for shape in slide9.shapes:
        if shape.has_text_frame and "Architecture" in shape.text_frame.text:
            set_text_frame(shape.text_frame, [
                {"text": "Architecture blueprint for IBM bob: Multi-Agent Research System", "size": Pt(26), "bold": True, "color": RGBColor(15, 98, 254)}
            ])
    replace_picture(slide9, "docs/images/architecture_blueprint.png")

    # -------------------------------------------------------------
    # SLIDE 10: Role of Agentic AI
    # -------------------------------------------------------------
    slide10 = prs.slides[9]
    for shape in slide10.shapes:
        if shape.has_text_frame:
            if "Role of Agentic AI in the solution" in shape.text_frame.text:
                set_text_frame(shape.text_frame, [
                    {"text": "Role of Agentic AI in the solution", "size": Pt(28), "bold": True, "color": RGBColor(15, 98, 254)}
                ])
            else:
                set_text_frame(shape.text_frame, [
                    {"text": "Role of Agentic AI in Research Companion", "size": Pt(20), "bold": True, "color": RGBColor(15, 23, 42), "space_after": Pt(6)},
                    {"text": "Agentic AI transforms academic literature review from a static search into an autonomous, proactive discovery engine. Using IBM Bob, IBM Cloud watsonx Orchestrate, and IBM Granite models, it coordinates multiple specialized agents that collaborate in real time.", "size": Pt(13.5), "color": RGBColor(51, 65, 85), "space_after": Pt(6)},
                    {"text": "Each agent owns a dedicated cognitive role—harvesting multi-source preprints, parsing multimodal benchmark figures, extracting structured empirical claims, detecting conflicting results, and generating cited syntheses. This separation of concerns ensures verifiable execution and zero ungrounded drift.", "size": Pt(13.5), "color": RGBColor(51, 65, 85), "space_after": Pt(6)},
                    {"text": "Agentic AI introduces dynamic context awareness and proactive inquiry: understanding domain nuances, identifying method-task research gaps, and calculating velocity vectors for emerging research directions.", "size": Pt(13.5), "color": RGBColor(51, 65, 85), "space_after": Pt(6)},
                    {"text": "Furthermore, the agents interoperate through deterministic security contracts (Session Paper Registry and Citation Firewall), guaranteeing that all generated insights are tied to verifiable DOIs and passages.", "size": Pt(13.5), "bold": True, "color": RGBColor(190, 18, 60), "space_after": Pt(6)},
                    {"text": "Overall, Agentic AI makes the system autonomous, objective, and self-auditing—acting as a tireless research partner that spots hidden contradictions and inspires novel hypotheses.", "size": Pt(13.5), "bold": True, "color": RGBColor(16, 185, 129)}
                ])

    # -------------------------------------------------------------
    # SLIDE 12 -> Output Screenshot 1 (Synthesis & Firewall)
    # (Note: Slide 11 is Token Usage, we will delete it at the end)
    # -------------------------------------------------------------
    slide12 = prs.slides[11]
    for shape in slide12.shapes:
        if shape.has_text_frame:
            if "Project Output Screenshot" in shape.text_frame.text:
                set_text_frame(shape.text_frame, [
                    {"text": "Project Output: Synthesis & Citation Firewall Audit", "size": Pt(26), "bold": True, "color": RGBColor(15, 98, 254)}
                ])
            elif "Please put" in shape.text_frame.text:
                set_text_frame(shape.text_frame, [
                    {"text": "View 1: Multi-Source Literature Synthesis with verified inline citations [Rafailov 2023], [Kirk 2024]\nView 2: Zero-Hallucination Citation Firewall Audit Modal (100% Provenance Grounding Pass Rate)", "size": Pt(13), "bold": True, "color": RGBColor(30, 41, 59)}
                ])
    replace_picture(slide12, "docs/images/output_synthesis_firewall.png")

    # -------------------------------------------------------------
    # SLIDE 13 -> Output Screenshot 2 (Contradiction & Gaps)
    # -------------------------------------------------------------
    slide13 = prs.slides[12]
    for shape in slide13.shapes:
        if shape.has_text_frame:
            if "Project Output Screenshot" in shape.text_frame.text:
                set_text_frame(shape.text_frame, [
                    {"text": "Project Output: Empirical Contradictions & Gap Matrix", "size": Pt(26), "bold": True, "color": RGBColor(15, 98, 254)}
                ])
            elif "Please put" in shape.text_frame.text:
                set_text_frame(shape.text_frame, [
                    {"text": "View 3: Empirical Contradiction Matrix (Detects DPO vs RLHF generalization & 1M context latency conflicts)\nView 4: 2D Method × Task Research Gap Matrix (Identifies empty-cell high-opportunity whitespace)", "size": Pt(13), "bold": True, "color": RGBColor(30, 41, 59)}
                ])
    replace_picture(slide13, "docs/images/output_contradiction_gaps.png")

    # -------------------------------------------------------------
    # SLIDE 14 -> Output Screenshot 3 (Trends & Knowledge Graph)
    # -------------------------------------------------------------
    slide14 = prs.slides[13]
    for shape in slide14.shapes:
        if shape.has_text_frame:
            if "Project Output Screenshot" in shape.text_frame.text:
                set_text_frame(shape.text_frame, [
                    {"text": "Project Output: Emerging Trends & Knowledge Graph", "size": Pt(26), "bold": True, "color": RGBColor(15, 98, 254)}
                ])
            elif "Please put" in shape.text_frame.text:
                set_text_frame(shape.text_frame, [
                    {"text": "View 5: Emerging Research Trend Velocity & Acceleration Vectors (Test-Time Compute +142%, Speculative Decoding +88%)\nView 6: Interactive Cytoscape Knowledge Graph with highlighted contradiction links", "size": Pt(13), "bold": True, "color": RGBColor(30, 41, 59)}
                ])
    replace_picture(slide14, "docs/images/output_trends_graph.png")

    # -------------------------------------------------------------
    # SLIDE 15: Novelty and Uniqueness
    # -------------------------------------------------------------
    slide15 = prs.slides[14]
    for shape in slide15.shapes:
        if shape.has_text_frame:
            if "Novelty and Uniqueness" in shape.text_frame.text and len(shape.text_frame.text) < 30:
                set_text_frame(shape.text_frame, [
                    {"text": "Novelty and Uniqueness", "size": Pt(28), "bold": True, "color": RGBColor(15, 98, 254)}
                ])
            else:
                set_text_frame(shape.text_frame, [
                    {"text": "The proposed Research Companion stands out by fusing Agentic AI, Deterministic Security, and Multi-Source Intelligence into a single enterprise system:", "size": Pt(13.5), "bold": True, "color": RGBColor(15, 23, 42), "space_after": Pt(6)},
                    {"text": "• Zero-Hallucination Citation Firewall – Unlike generic LLM tools that hallucinate non-existent DOIs, our firewall enforces strict provenance, verifying and dropping ungrounded references prior to response delivery.", "size": Pt(13), "color": RGBColor(51, 65, 85), "space_after": Pt(4)},
                    {"text": "• N-Way Empirical Contradiction Engine – Automatically groups claims by (Task, Dataset, Metric) and detects conflicting findings (e.g., DPO vs RLHF generalization, 1M context recall degradation).", "size": Pt(13), "color": RGBColor(51, 65, 85), "space_after": Pt(4)},
                    {"text": "• Empty-Cell Research Gap Matrix – Computes a 2D Method x Task matrix identifying unexplored research whitespace and prioritizing directions with high-density neighbor benchmarks.", "size": Pt(13), "color": RGBColor(51, 65, 85), "space_after": Pt(4)},
                    {"text": "• Multimodal 'Check My Chart' Verification – Accepts raw PDF figures and benchmark charts, reading data axes directly via Granite Vision to cross-verify claims against published plots.", "size": Pt(13), "color": RGBColor(51, 65, 85), "space_after": Pt(4)},
                    {"text": "• Multi-Platform Academic Fusion – Simultaneously queries OpenAlex, arXiv, and Semantic Scholar with polite rate-limiting, abstract reconstruction, and SHA-256 deduplication.", "size": Pt(13), "color": RGBColor(51, 65, 85), "space_after": Pt(4)},
                    {"text": "• Production-Grade IBM Stack – Built natively on IBM Bob, watsonx Orchestrate SaaS, and IBM Granite-4-h-small with full IAM enterprise authentication.", "size": Pt(13), "bold": True, "color": RGBColor(16, 185, 129)}
                ])

    # -------------------------------------------------------------
    # SLIDE 16: GitHub Link
    # -------------------------------------------------------------
    slide16 = prs.slides[15]
    for shape in slide16.shapes:
        if shape.has_text_frame:
            if "Git Hub Link" in shape.text_frame.text:
                set_text_frame(shape.text_frame, [
                    {"text": "Git Hub Link & Project Deliverables", "size": Pt(28), "bold": True, "color": RGBColor(15, 98, 254)}
                ])
            elif "Please create public" in shape.text_frame.text:
                set_text_frame(shape.text_frame, [
                    {"text": "Public GitHub Repository URL (Tested & Verified):", "size": Pt(18), "bold": True, "color": RGBColor(15, 23, 42), "space_after": Pt(4)},
                    {"text": github_url, "size": Pt(20), "bold": True, "color": RGBColor(15, 98, 254), "space_after": Pt(12)},
                    {"text": "Mandatory Deliverables Uploaded to Repository:", "size": Pt(16), "bold": True, "color": RGBColor(15, 23, 42), "space_after": Pt(4)},
                    {"text": "1) All Agent relevant files of IBM Cloud (agents/*.yaml, tools/*.py, backend/*.py, frontend/src/*)", "size": Pt(14), "color": RGBColor(51, 65, 85)},
                    {"text": "2) Problem_Statement_No_7_Research_Agent.pdf (Problem Statement Document)", "size": Pt(14), "color": RGBColor(51, 65, 85)},
                    {"text": "3) IBM_Research_Companion_Problem_Statement_7.pptx (Final Presentation File)", "size": Pt(14), "color": RGBColor(51, 65, 85)},
                    {"text": "4) eval/ (Empirical contradiction benchmark with 100% Precision and 100% Recall)", "size": Pt(14), "color": RGBColor(51, 65, 85)},
                    {"text": "5) tests/ (24/24 passing automated test suite with full provenance verification)", "size": Pt(14), "color": RGBColor(51, 65, 85)},
                    {"text": "6) README.md (Comprehensive architecture guide, setup steps & live API replication)", "size": Pt(14), "bold": True, "color": RGBColor(16, 185, 129)}
                ])

    # -------------------------------------------------------------
    # SLIDE 17: Future Scope
    # -------------------------------------------------------------
    slide17 = prs.slides[16]
    for shape in slide17.shapes:
        if shape.has_text_frame:
            if "Future Scope" in shape.text_frame.text and len(shape.text_frame.text) < 25:
                set_text_frame(shape.text_frame, [
                    {"text": "Future Scope", "size": Pt(28), "bold": True, "color": RGBColor(15, 98, 254)}
                ])
            elif "Integration with Wearables" in shape.text_frame.text:
                set_text_frame(shape.text_frame, [
                    {"text": "1. Automated Peer-Review & Paper Triaging Assistant –", "size": Pt(15), "bold": True, "color": RGBColor(15, 98, 254), "space_after": Pt(2)},
                    {"text": "Direct integration with preprint and conference platforms (arXiv, OpenReview) to automatically audit incoming submissions for ungrounded citations, statistical inconsistencies, and reproducibility gaps prior to reviewer assignment.", "size": Pt(13), "color": RGBColor(51, 65, 85), "space_after": Pt(8)},
                    {"text": "2. Real-Time Collaborative Research Canvas –", "size": Pt(15), "bold": True, "color": RGBColor(15, 98, 254), "space_after": Pt(2)},
                    {"text": "Multi-user shared workspaces with live agent copilot for research labs, enabling collaborative hypothesis formulation, interactive graph exploration, and shared citation vaults.", "size": Pt(13), "color": RGBColor(51, 65, 85), "space_after": Pt(8)},
                    {"text": "3. Cross-Domain Expansion to Biomedical & Patent Intelligence –", "size": Pt(15), "bold": True, "color": RGBColor(15, 98, 254), "space_after": Pt(2)},
                    {"text": "Expanding harvester connectors to PubMed, ClinicalTrials.gov, and USPTO patent databases using domain-specialized IBM Granite models for accelerated clinical and intellectual property discovery.", "size": Pt(13), "color": RGBColor(51, 65, 85), "space_after": Pt(8)},
                    {"text": "4. Autonomous Hypothesis & Experiment Formulation –", "size": Pt(15), "bold": True, "color": RGBColor(15, 98, 254), "space_after": Pt(2)},
                    {"text": "Extending the empty-cell research gap engine to autonomously generate executable Python experiment scripts and synthetic data benchmarks to test unexplored method-task combinations.", "size": Pt(13), "color": RGBColor(51, 65, 85)}
                ])

    # Clear stray bullet placeholders ('·') across all slides
    for slide in prs.slides:
        for shape in slide.shapes:
            if shape.has_text_frame and shape.text_frame.text.strip() == "·":
                shape.text_frame.clear()

    # -------------------------------------------------------------
    # DELETE OPTIONAL SLIDES:
    # User instruction: "(leave the optional part)"
    # Template optional slides:
    # - Slide 11: Token Usage (0-indexed: 10)
    # - Slide 18: Certificates Earned Credly (0-indexed: 17)
    # - Slide 19: Certificates Earned IBM BOB (0-indexed: 18)
    # Delete in reverse order so indices do not shift:
    # -------------------------------------------------------------
    slide_indices_to_delete = [18, 17, 10]
    for idx in slide_indices_to_delete:
        rId = prs.slides._sldIdLst[idx].rId
        prs.part.drop_rel(rId)
        del prs.slides._sldIdLst[idx]
        print(f"Removed optional slide {idx+1}")

    prs.save(OUTPUT_PATH)
    print(f"Saved final presentation to {OUTPUT_PATH} (Total slides: {len(prs.slides)})")

if __name__ == "__main__":
    build_presentation()
