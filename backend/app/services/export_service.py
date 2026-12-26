import os
import csv
import io
from typing import Dict, Any, List, Optional
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from app.core.config import settings

class ExportService:
    def __init__(self, storage_dir: Optional[str] = None):
        self.storage_dir = storage_dir or os.path.join(settings.STORAGE_DIR, "reports")
        os.makedirs(self.storage_dir, exist_ok=True)

    def generate_pdf_report(self, report_data: Dict[str, Any], output_path: str) -> str:
        """Generate a scientific intelligence PDF report using ReportLab."""
        doc = SimpleDocTemplate(
            output_path,
            pagesize=letter,
            rightMargin=54,
            leftMargin=54,
            topMargin=54,
            bottomMargin=54
        )

        styles = getSampleStyleSheet()
        # Custom dark/scientific styling
        title_style = ParagraphStyle(
            'ReportTitle',
            parent=styles['Heading1'],
            fontSize=22,
            leading=26,
            textColor=colors.HexColor('#101411'),
            spaceAfter=8
        )
        subtitle_style = ParagraphStyle(
            'ReportSubtitle',
            parent=styles['Normal'],
            fontSize=11,
            leading=15,
            textColor=colors.HexColor('#68736B'),
            spaceAfter=14
        )
        h2_style = ParagraphStyle(
            'SectionHeader',
            parent=styles['Heading2'],
            fontSize=14,
            leading=18,
            textColor=colors.HexColor('#1A211B'),
            spaceBefore=14,
            spaceAfter=6
        )
        body_style = ParagraphStyle(
            'ReportBody',
            parent=styles['Normal'],
            fontSize=10,
            leading=14,
            textColor=colors.HexColor('#283229'),
            spaceAfter=6
        )

        elements = []

        # Header Title
        title = report_data.get("title", "JATAYU Research Intelligence Report")
        elements.append(Paragraph(title, title_style))
        elements.append(Paragraph(f"Platform: JATAYU &bull; Tagline: Discover. Analyze. Innovate. &bull; Date: {report_data.get('date', 'Current')}", subtitle_style))
        elements.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#B7F34A'), spaceBefore=4, spaceAfter=14))

        # Executive Summary
        elements.append(Paragraph("1. Executive Summary", h2_style))
        summary_text = report_data.get("executive_summary", "Autonomous scientific analysis of retrieved academic literature.")
        elements.append(Paragraph(summary_text, body_style))

        # Research Scope & Methodology
        elements.append(Paragraph("2. Scope & Retrieval Methodology", h2_style))
        scope_text = (
            f"<b>Domain:</b> {report_data.get('domain', 'N/A')}<br/>"
            f"<b>Total Papers Analyzed:</b> {report_data.get('papers_count', 0)}<br/>"
            f"<b>Sources Queried:</b> OpenAlex, arXiv, Crossref, Semantic Scholar, PubMed<br/>"
            f"<b>Gaps Identified:</b> {len(report_data.get('gaps', []))}<br/>"
            f"<b>Opportunities Formulated:</b> {len(report_data.get('opportunities', []))}"
        )
        elements.append(Paragraph(scope_text, body_style))

        # Identified Research Gaps
        gaps = report_data.get("gaps", [])
        if gaps:
            elements.append(Paragraph("3. Identified Research Gaps", h2_style))
            for i, gap in enumerate(gaps, 1):
                gap_para = (
                    f"<b>3.{i} {gap.get('title')}</b> [{gap.get('category')}]<br/>"
                    f"<i>Impact: {gap.get('research_impact', 'High')} &bull; Confidence: {int(gap.get('confidence_level', 0.85)*100)}%</i><br/>"
                    f"{gap.get('description')}<br/>"
                    f"<b>Evidence from Literature:</b> {gap.get('evidence_from_limitations', 'Identified across retrieved peer literature.')}"
                )
                elements.append(Paragraph(gap_para, body_style))
                elements.append(Spacer(1, 6))

        # Formulated Research Opportunities
        opps = report_data.get("opportunities", [])
        if opps:
            elements.append(Paragraph("4. Actionable Research Opportunities", h2_style))
            for i, opp in enumerate(opps, 1):
                opp_para = (
                    f"<b>4.{i} {opp.get('title')}</b><br/>"
                    f"<i>Tier: {opp.get('implementation_level', 'Intermediate').title()} &bull; Overall Score: {int(opp.get('overall_score', 0.8)*100)}% &bull; Novelty: {opp.get('novelty_status', 'Strongly Differentiated').replace('_', ' ').title()}</i><br/>"
                    f"<b>Problem:</b> {opp.get('research_problem')}<br/>"
                    f"<b>Novelty Hypothesis:</b> {opp.get('novelty_hypothesis')}<br/>"
                    f"<b>Suggested Methodology:</b> {opp.get('suggested_methodology')}<br/>"
                    f"<b>Timeline:</b> {opp.get('estimated_timeline_months', 6)} months"
                )
                elements.append(Paragraph(opp_para, body_style))
                elements.append(Spacer(1, 6))

        # References
        papers = report_data.get("papers", [])
        if papers:
            elements.append(Paragraph("5. Literature References", h2_style))
            for i, paper in enumerate(papers[:20], 1):
                authors_raw = paper.get("authors") or []
                authors_str = ", ".join([a.get("name", "") if isinstance(a, dict) else str(a) for a in authors_raw[:3]])
                if len(authors_raw) > 3:
                    authors_str += " et al."
                ref_line = f"[{i}] {authors_str} \"{paper.get('title')}\", <i>{paper.get('venue') or 'Journal/Conference'}</i>, {paper.get('publication_year')}. DOI: {paper.get('doi') or 'N/A'}"
                elements.append(Paragraph(ref_line, body_style))

        doc.build(elements)
        return output_path

    def generate_docx_report(self, report_data: Dict[str, Any], output_path: str) -> str:
        """Generate a formatted Microsoft Word DOCX document."""
        doc = Document()
        doc.add_heading(report_data.get("title", "JATAYU Research Intelligence Report"), 0)

        # Meta
        p = doc.add_paragraph()
        p.add_run("Platform: ").bold = True
        p.add_run("JATAYU - Journal Analysis, Tracking, and Academic Yield Utility\n")
        p.add_run("Tagline: ").bold = True
        p.add_run("Discover. Analyze. Innovate.\n")
        p.add_run(f"Generated: {report_data.get('date', 'Current')}\n")

        # Executive Summary
        doc.add_heading("1. Executive Summary", level=1)
        doc.add_paragraph(report_data.get("executive_summary", "Autonomous scientific synthesis."))

        # Scope
        doc.add_heading("2. Research Scope & Methodology", level=1)
        p = doc.add_paragraph()
        p.add_run(f"Domain: {report_data.get('domain', 'N/A')}\n")
        p.add_run(f"Total Papers Analyzed: {report_data.get('papers_count', 0)}\n")
        p.add_run("Academic Sources: OpenAlex, arXiv, Crossref, Semantic Scholar, PubMed\n")

        # Research Gaps
        doc.add_heading("3. Evidence-Backed Research Gaps", level=1)
        for i, gap in enumerate(report_data.get("gaps") or [], 1):
            doc.add_heading(f"3.{i} {gap.get('title') or 'Research Gap'}", level=2)
            p = doc.add_paragraph()
            conf_pct = int(float(gap.get('confidence_level') or 0.85) * 100)
            p.add_run(f"Category: {gap.get('category')} | Impact: {gap.get('research_impact')} | Confidence: {conf_pct}%\n").italic = True
            p.add_run(f"Description: {gap.get('description')}\n")
            p.add_run(f"Evidence from Literature: {gap.get('evidence_from_limitations')}\n")

        # Opportunities
        doc.add_heading("4. Actionable Research Opportunities", level=1)
        for i, opp in enumerate(report_data.get("opportunities") or [], 1):
            doc.add_heading(f"4.{i} {opp.get('title') or 'Research Opportunity'}", level=2)
            p = doc.add_paragraph()
            feas_pct = int(float(opp.get('feasibility_score') or 0.8) * 100)
            p.add_run(f"Tier: {opp.get('implementation_level') or 'Intermediate'} | Complexity: {opp.get('implementation_complexity')} | Feasibility: {feas_pct}%\n").italic = True
            p.add_run(f"Problem: {opp.get('research_problem')}\n")
            p.add_run(f"Novelty Hypothesis: {opp.get('novelty_hypothesis')}\n")
            p.add_run(f"Suggested Methodology: {opp.get('suggested_methodology')}\n")
            p.add_run(f"Estimated Timeline: {opp.get('estimated_timeline_months') or 6} months\n")

        # References
        doc.add_heading("5. References", level=1)
        for i, paper in enumerate((report_data.get("papers") or [])[:30], 1):
            authors_raw = paper.get("authors") or []
            authors_str = ", ".join([a.get("name", "") if isinstance(a, dict) else str(a) for a in authors_raw[:3]])
            doc.add_paragraph(f"[{i}] {authors_str}, \"{paper.get('title')}\", {paper.get('venue') or 'Journal'}, {paper.get('publication_year')}. DOI: {paper.get('doi') or 'N/A'}")

        doc.save(output_path)
        return output_path

    def generate_bibtex(self, papers: List[Dict[str, Any]]) -> str:
        """Export papers as formatted BibTeX entries."""
        bibtex_entries = []
        for i, paper in enumerate(papers, 1):
            authors = paper.get("authors") or []
            first_name = (authors[0].get("name", "Unknown") if isinstance(authors[0], dict) else str(authors[0])) if authors else "Author"
            first_author = first_name.split()[-1] if first_name.strip() else "Author"
            year = paper.get("publication_year") or "2024"
            key = f"{first_author.lower()}{year}_{i}"
            
            author_names = " and ".join([a.get("name", "") if isinstance(a, dict) else str(a) for a in authors]) if authors else "Unknown"
            title = paper.get("title", "").replace("{", "").replace("}", "")
            venue = paper.get("venue") or "Scholarly Publication"
            doi = paper.get("doi") or ""

            entry = f"""@article{{{key},
  author    = {{{author_names}}},
  title     = {{{title}}},
  journal   = {{{venue}}},
  year      = {{{year}}},
  doi       = {{{doi}}},
  publisher = {{{paper.get('primary_source', 'Academic Press')}}}
}}"""
            bibtex_entries.append(entry)

        return "\n\n".join(bibtex_entries)

    def generate_literature_matrix_csv(self, papers: List[Dict[str, Any]]) -> str:
        """Export literature comparison matrix as CSV."""
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow([
            "Title", "Authors", "Year", "Venue", "Citations", "Source", "DOI",
            "Open Access", "Research Methodology", "Proposed Model", "Dataset",
            "Evaluation Metrics", "Major Limitations", "Future Work"
        ])

        for p in papers:
            authors_raw = p.get("authors") or []
            authors = ", ".join([a.get("name", "") if isinstance(a, dict) else str(a) for a in authors_raw[:3]])
            analysis = p.get("analysis") or {}
            metrics_raw = analysis.get("evaluation_metrics") or []
            limits_raw = analysis.get("limitations") or []
            future_raw = analysis.get("future_work") or []
            metrics = ", ".join(str(x) for x in metrics_raw if x is not None) if isinstance(metrics_raw, list) else str(metrics_raw)
            limitations = " | ".join(str(x) for x in limits_raw if x is not None) if isinstance(limits_raw, list) else str(limits_raw)
            future_work = " | ".join(str(x) for x in future_raw if x is not None) if isinstance(future_raw, list) else str(future_raw)

            writer.writerow([
                p.get("title", ""),
                authors,
                p.get("publication_year", ""),
                p.get("venue", ""),
                p.get("citation_count", 0),
                p.get("primary_source", ""),
                p.get("doi", ""),
                "Yes" if p.get("is_open_access") else "No",
                analysis.get("research_methodology", ""),
                analysis.get("proposed_model", ""),
                analysis.get("dataset", ""),
                metrics,
                limitations,
                future_work
            ])

        return output.getvalue()

