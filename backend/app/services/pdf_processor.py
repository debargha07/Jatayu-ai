import os
import re
import uuid
import httpx
import fitz  # PyMuPDF
from typing import List, Dict, Any, Optional, Tuple
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

class PDFProcessor:
    def __init__(self, storage_dir: Optional[str] = None):
        self.storage_dir = storage_dir or os.path.join(settings.STORAGE_DIR, "papers")
        os.makedirs(self.storage_dir, exist_ok=True)

    async def download_open_access_pdf(self, pdf_url: str, paper_id: str) -> Optional[str]:
        """Download open access PDF if legally accessible and within size limits."""
        if not pdf_url:
            return None

        # Basic URL validation
        if not (pdf_url.startswith("http://") or pdf_url.startswith("https://")):
            return None

        file_name = f"{paper_id}_{uuid.uuid4().hex[:8]}.pdf"
        target_path = os.path.join(self.storage_dir, file_name)

        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) JatayuAcademicResearch/1.0",
            "Accept": "application/pdf,text/html;q=0.9,*/*;q=0.8"
        }

        try:
            async with httpx.AsyncClient(timeout=20.0, follow_redirects=True) as client:
                response = await client.get(pdf_url, headers=headers)
                if response.status_code == 200:
                    content_type = response.headers.get("content-type", "").lower()
                    # Check if actual PDF binary (magic bytes %PDF)
                    content = response.content
                    if len(content) > settings.UPLOAD_MAX_BYTES:
                        logger.warning(f"PDF exceeds maximum size limit ({len(content)} bytes)")
                        return None
                    if content.startswith(b"%PDF") or "pdf" in content_type:
                        with open(target_path, "wb") as f:
                            f.write(content)
                        return target_path
                    else:
                        logger.info(f"Target URL is not a direct PDF binary: {pdf_url}")
                else:
                    logger.warning(f"Failed to fetch PDF from {pdf_url}, status: {response.status_code}")
        except Exception as e:
            logger.error(f"Error downloading PDF from {pdf_url}: {e}")

        return None

    def extract_text_and_sections(self, pdf_path: str) -> Dict[str, Any]:
        """Extract text, sections, and metadata from local PDF using PyMuPDF."""
        if not os.path.exists(pdf_path):
            return {"error": "File not found", "extracted_text": "", "sections": [], "is_ocr_needed": False}

        extracted_text = ""
        sections: List[Dict[str, Any]] = []
        page_texts: List[str] = []

        try:
            doc = fitz.open(pdf_path)
            total_pages = len(doc)
            total_char_count = 0

            # Regex patterns for standard scientific paper sections
            section_pattern = re.compile(
                r'^(?:\d+[\.\s]+)?(abstract|introduction|background|related\s+work|literature\s+review|'
                r'methodology|methods|proposed\s+method|architecture|system\s+model|'
                r'experimental\s+setup|experiments|results|discussion|limitations|'
                r'conclusion|future\s+work|references)\b',
                re.IGNORECASE | re.MULTILINE
            )

            current_section = "Front Matter"
            current_section_lines = []
            current_section_page = 1

            for page_num in range(total_pages):
                page = doc.load_page(page_num)
                text = page.get_text("text")
                total_char_count += len(text.strip())
                page_texts.append(text)
                extracted_text += f"\n--- Page {page_num + 1} ---\n" + text

                lines = text.split("\n")
                for line in lines:
                    stripped = line.strip()
                    if not stripped:
                        continue

                    match = section_pattern.match(stripped)
                    # Heading heuristic: matches regex, relatively short line (< 60 chars)
                    if match and len(stripped) < 60:
                        if current_section_lines:
                            sections.append({
                                "section_name": current_section,
                                "content": "\n".join(current_section_lines).strip(),
                                "page_number": current_section_page
                            })
                            current_section_lines = []
                        current_section = match.group(0).title()
                        current_section_page = page_num + 1
                    else:
                        current_section_lines.append(stripped)

            if current_section_lines:
                sections.append({
                    "section_name": current_section,
                    "content": "\n".join(current_section_lines).strip(),
                    "page_number": current_section_page
                })

            doc.close()

            # Detect if OCR is needed (e.g., scanned PDF with almost no text)
            is_ocr_needed = total_pages > 0 and (total_char_count / total_pages) < 80

            return {
                "total_pages": total_pages,
                "total_characters": total_char_count,
                "is_ocr_needed": is_ocr_needed,
                "extracted_text": extracted_text,
                "sections": sections,
                "page_texts": page_texts
            }
        except Exception as e:
            logger.error(f"Error processing PDF {pdf_path}: {e}")
            return {
                "error": str(e),
                "extracted_text": "",
                "sections": [],
                "is_ocr_needed": False
            }

    def chunk_document(
        self,
        sections: List[Dict[str, Any]],
        chunk_size: int = 1000,
        chunk_overlap: int = 150
    ) -> List[Dict[str, Any]]:
        """Split document sections into overlapping chunks for semantic indexing and RAG."""
        chunks = []
        chunk_index = 0

        for sec in sections:
            sec_name = sec.get("section_name", "Body")
            page_no = sec.get("page_number", 1)
            content = sec.get("content", "")

            words = content.split()
            if not words:
                continue

            i = 0
            while i < len(words):
                chunk_words = words[i:i + chunk_size]
                chunk_str = " ".join(chunk_words)
                chunks.append({
                    "chunk_index": chunk_index,
                    "section_name": sec_name,
                    "page_number": page_no,
                    "content": chunk_str,
                    "token_count": len(chunk_words)
                })
                chunk_index += 1
                i += (chunk_size - chunk_overlap)

        return chunks

