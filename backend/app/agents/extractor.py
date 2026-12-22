import asyncio
import os
from typing import Dict, Any, List
from app.agents.base import BaseAgent
from app.services.pdf_processor import PDFProcessor
import logging

logger = logging.getLogger(__name__)

class PaperRetrievalAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            agent_id="agent_4_extractor",
            name="Paper Retrieval and Extraction Agent",
            description="Downloads accessible open-access PDFs, extracts structured scientific sections, and falls back gracefully to abstract-level indexing."
        )
        self.processor = PDFProcessor()

    async def execute(self, project_id: str, context: Dict[str, Any]) -> Dict[str, Any]:
        papers = context.get("papers", [])
        processed_papers = []

        sem = asyncio.Semaphore(5)

        async def _process_one(p: Dict[str, Any]) -> Dict[str, Any]:
            pdf_url = p.get("pdf_url")
            paper_id = p.get("id") or p.get("doi") or p.get("title", "")[:20]

            # Try downloading PDF if open access link exists
            local_pdf_path = None
            if pdf_url and p.get("is_open_access"):
                try:
                    async with sem:
                        local_pdf_path = await self.processor.download_open_access_pdf(pdf_url, str(paper_id))
                except Exception as e:
                    logger.warning(f"Could not retrieve PDF for paper {paper_id}: {e}")

            # Extract full text or fallback to abstract
            if local_pdf_path and os.path.exists(local_pdf_path):
                extraction = self.processor.extract_text_and_sections(local_pdf_path)
                sections = extraction.get("sections", [])
                chunks = self.processor.chunk_document(sections)

                p["is_full_text_available"] = True
                p["local_pdf_path"] = local_pdf_path
                p["full_text_extraction_status"] = "extracted"
                p["full_text_extracted"] = extraction.get("extracted_text", "")[:10000]  # store excerpt in DB
                p["sections"] = sections
                p["chunks"] = chunks
            else:
                p["is_full_text_available"] = False
                p["full_text_extraction_status"] = "abstract_only"
                # Create a single chunk from abstract
                p["chunks"] = [{
                    "chunk_index": 0,
                    "section_name": "Abstract",
                    "page_number": 1,
                    "content": p.get("abstract") or "No abstract provided in source metadata.",
                    "token_count": len((p.get("abstract") or "").split())
                }]

            return p

        processed_papers = list(await asyncio.gather(*[_process_one(p) for p in papers]))

        return {
            "status": "success",
            "agent_id": self.agent_id,
            "full_text_retrieved_count": sum(1 for p in processed_papers if p.get("is_full_text_available")),
            "abstract_only_count": sum(1 for p in processed_papers if not p.get("is_full_text_available")),
            "papers": processed_papers
        }

