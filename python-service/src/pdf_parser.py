import fitz  # PyMuPDF
import re
from pathlib import Path
from dataclasses import dataclass
from typing import Optional

@dataclass
class ParsedDocument:
    filename: str
    year: Optional[int]
    raw_text: str
    page_count: int

def extract_year_from_filename(filename: str) -> Optional[int]:
    """Placement PDFs are often named like '2022-23_placements.pdf'"""
    match = re.search(r'20(\d{2})', filename)
    if match:
        return int("20" + match.group(1))
    return None

def parse_pdf(pdf_path: str, year: Optional[int] = None) -> ParsedDocument:
    path = Path(pdf_path)
    doc = fitz.open(pdf_path)
    
    full_text = []
    for page_num, page in enumerate(doc):
        text = page.get_text("text")
        if text.strip():
            full_text.append(f"[PAGE {page_num + 1}]\n{text}")
    
    doc.close()
    
    return ParsedDocument(
        filename=path.name,
        year=year,  # passed in, not extracted from filename
        raw_text="\n\n".join(full_text),
        page_count=len(full_text)
    )

def parse_all_pdfs(data_dir: str, year: Optional[int] = None) -> list[ParsedDocument]:
    data_path = Path(data_dir)
    pdf_files = list(data_path.rglob("*.pdf"))
    
    print(f"Found {len(pdf_files)} PDFs in {data_dir} (year={year})")
    documents = []
    
    for pdf_file in pdf_files:
        print(f"Parsing: {pdf_file.name}")
        try:
            doc = parse_pdf(str(pdf_file), year=year)
            documents.append(doc)
            print(f"  ✓ {doc.page_count} pages")
        except Exception as e:
            print(f"  ✗ Failed: {e}")
    
    return documents

# Quick test — run this file directly to check it works
if __name__ == "__main__":
    # Put 1-2 PDFs in data/raw/ first, then run:
    docs = parse_all_pdfs("../data/raw")
    if docs:
        print(f"\nSample text from first doc:\n{docs[0].raw_text[:500]}")
