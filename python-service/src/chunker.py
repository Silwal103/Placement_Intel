import re
from dataclasses import dataclass
from typing import Optional
from pdf_parser import ParsedDocument

@dataclass
class TextChunk:
    chunk_id: str
    source_file: str
    year: Optional[int]
    page_hint: Optional[int]
    text: str
    company_hint: Optional[str] = None
    # New structured metadata fields
    student_name: Optional[str] = None
    package: Optional[str] = None
    position: Optional[str] = None
    section_label: Optional[str] = None  # e.g. "Technical Interview", "Assessment"

KNOWN_COMPANIES = [
    "Accenture", "Arcon", "Barclays", "Capgemini",
    "Cognitus", "Deloitte", "Dolat Capital", "EPS",
    "Equifax", "FinCons", "Impactsure", "ISS", "IVP", "JPMC",
    "Nomura", "Oracle", "Quantiphi Analytics", "RXO", "Saint Gobain",
    "TCS", "OFSS", "CFG", "EY", "IIFL",
    "Go Digital Consulting", "Network Marvels"
]

COMPANY_ALIASES = {
    "COGNITUS CONSULTING": "Cognitus",
    "COGNITUS": "Cognitus",
    "JP MORGAN": "JPMC",
    "J.P. MORGAN": "JPMC",
    "JPMC": "JPMC",
    "TCS DIGITAL": "TCS",
    "TATA CONSULTANCY SERVICES DIGITAL": "TCS",
    "TATA CONSULTANCY SERVICES": "TCS",
    "TCS": "TCS",
    "OFSS": "OFSS",
    "EY": "EY",
    "IIFL": "IIFL",
    "CAPGEMINI": "Capgemini",
    "ARCON": "Arcon",
    "DOLAT CAPITAL": "Dolat Capital",
    "QUANTIPHI ANALYTICS": "Quantiphi Analytics",
    "SAINT GOBAIN": "Saint Gobain",
    "GO DIGITAL CONSULTING": "Go Digital Consulting",
    "NETWORK MARVELS": "Network Marvels",
    "ACCENTURE": "Accenture",
    "BARCLAYS": "Barclays",
    "DELOITTE": "Deloitte",
    "EQUIFAX": "Equifax",
    "IMPACTSURE": "Impactsure"
}


def normalize_text_for_company(text: str) -> str:
    return re.sub(r'[^A-Z0-9 ]+', ' ', text.upper())


def extract_company_from_text(text: str) -> Optional[str]:
    normalized = normalize_text_for_company(text)
    for alias, canonical in sorted(COMPANY_ALIASES.items(), key=lambda item: -len(item[0])):
        if alias in normalized:
            return canonical
    return None


def extract_company_from_filename(filename: str) -> Optional[str]:
    normalized = normalize_text_for_company(filename)
    for alias, canonical in sorted(COMPANY_ALIASES.items(), key=lambda item: -len(item[0])):
        if alias in normalized:
            return canonical
    return None


def extract_company_hint(text: str, filename: Optional[str] = None) -> Optional[str]:
    """
    Extract company name from text, falling back to filename when needed.
    """
    if filename:
        filename_company = extract_company_from_filename(filename)
        if filename_company:
            return filename_company

    return extract_company_from_text(text)

def extract_page_from_marker(text: str) -> Optional[int]:
    match = re.search(r'\[PAGE (\d+)\]', text)
    return int(match.group(1)) if match else None

def extract_metadata_from_header(text: str) -> dict:
    """
    Pull structured fields from the header block of a placement PDF.
    These PDFs follow a consistent format: 'Field: Value' lines.
    """
    metadata = {}

    name_match = re.search(r'Name\s*:\s*(.+)', text)
    if name_match:
        metadata['student_name'] = name_match.group(1).strip()

    package_match = re.search(r'Package offered\s*:\s*(.+)', text)
    if package_match:
        metadata['package'] = package_match.group(1).strip()

    position_match = re.search(r'Position offered\s*:\s*(.+)', text)
    if position_match:
        metadata['position'] = position_match.group(1).strip()

    return metadata

def build_metadata_prefix(meta: dict) -> str:
    """
    Compact prefix injected into every chunk so retrieval carries identity context.
    Example: [Atharva Chavan | Deloitte USI | 2024 | 7.6 LPA | Business Solution Analyst I]
    """
    parts = []
    if meta.get('student_name'):
        parts.append(meta['student_name'])
    if meta.get('company'):
        parts.append(meta['company'])
    if meta.get('year'):
        parts.append(str(meta['year']))
    if meta.get('package'):
        parts.append(meta['package'])
    if meta.get('position'):
        parts.append(meta['position'])
    return f"[{' | '.join(parts)}]\n" if parts else ""

# Section header patterns that appear in placement experience PDFs
SECTION_PATTERNS = re.compile(
    r'(?m)^('
    r'Round\s+\d+[^:\n]*|'          # Round 1: Assessment, Round 2:
    r'Pre-?Placement\s+Talk[^:\n]*|' # Pre-Placement Talk
    r'Recruitment\s+Process[^:\n]*|' # Recruitment Process
    r'About\s+\w[^:\n]*|'            # About Deloitte USI
    r'General\s+Tips[^:\n]*|'        # General Tips
    r'[A-Z]\.\s+\w[^:\n]+Interview[^:\n]*|'  # A. HR Interview, B. Technical Interview
    r'Eligibility[^:\n]*|'
    r'Tips\s*:'                       # Tips:
    r')(\s*[-:]\s*|\s*\n)',
    re.IGNORECASE
)

def split_by_sections(text: str) -> list[tuple[str, str]]:
    """
    Returns list of (section_label, section_content) tuples.
    Preserves the section header as the label.
    """
    # Remove page markers for cleaner splitting (we've already used them)
    clean_text = re.sub(r'\[PAGE \d+\]\n?', '', text)

    matches = list(SECTION_PATTERNS.finditer(clean_text))

    if not matches:
        return [("full_document", clean_text.strip())]

    sections = []

    # Everything before first section header = metadata block
    first_start = matches[0].start()
    if first_start > 50:
        sections.append(("metadata", clean_text[:first_start].strip()))

    for i, match in enumerate(matches):
        label = match.group(1).strip().rstrip(':').strip()
        content_start = match.end()
        content_end = matches[i + 1].start() if i + 1 < len(matches) else len(clean_text)
        content = clean_text[content_start:content_end].strip()

        if len(content) > 30:  # skip near-empty sections
            sections.append((label, content))

    return sections

def chunk_document(doc: ParsedDocument, max_words: int = 300) -> list[TextChunk]:
    sections = split_by_sections(doc.raw_text)

    # Extract metadata from the metadata block (or full text as fallback)
    metadata_text = next((content for label, content in sections if label == "metadata"), doc.raw_text)
    meta = extract_metadata_from_header(metadata_text)
    meta['year'] = doc.year
    meta['company'] = extract_company_hint(doc.raw_text, doc.filename)
    
    print(f"DEBUG chunker: Document {doc.filename}, extracted company: {meta.get('company')}")

    prefix = build_metadata_prefix(meta)

    chunks = []
    for i, (label, content) in enumerate(sections):
        # If a section is very long, split it further on blank lines
        words = content.split()
        if len(words) > max_words:
            sub_blocks = re.split(r'\n{2,}', content)
            buffer = ""
            sub_index = 0
            for block in sub_blocks:
                candidate = (buffer + "\n\n" + block).strip() if buffer else block
                if len(candidate.split()) <= max_words:
                    buffer = candidate
                else:
                    if buffer:
                        chunk_text = prefix + f"[Section: {label}]\n{buffer}"
                        chunks.append(TextChunk(
                            chunk_id=f"{doc.filename}__s{i}_sub{sub_index}",
                            source_file=doc.filename,
                            year=doc.year,
                            page_hint=extract_page_from_marker(doc.raw_text),
                            text=chunk_text,
                            company_hint=meta.get('company'),
                            student_name=meta.get('student_name'),
                            package=meta.get('package'),
                            position=meta.get('position'),
                            section_label=label
                        ))
                        sub_index += 1
                    buffer = block
            if buffer:
                chunk_text = prefix + f"[Section: {label}]\n{buffer}"
                chunks.append(TextChunk(
                    chunk_id=f"{doc.filename}__s{i}_sub{sub_index}",
                    source_file=doc.filename,
                    year=doc.year,
                    page_hint=None,
                    text=chunk_text,
                    company_hint=meta.get('company'),
                    student_name=meta.get('student_name'),
                    package=meta.get('package'),
                    position=meta.get('position'),
                    section_label=label
                ))
        else:
            chunk_text = prefix + f"[Section: {label}]\n{content}"
            chunks.append(TextChunk(
                chunk_id=f"{doc.filename}__s{i}",
                source_file=doc.filename,
                year=doc.year,
                page_hint=None,
                text=chunk_text,
                company_hint=meta.get('company'),
                student_name=meta.get('student_name'),
                package=meta.get('package'),
                position=meta.get('position'),
                section_label=label
            ))

    return chunks


if __name__ == "__main__":
    from pdf_parser import parse_all_pdfs
    docs = parse_all_pdfs("../data/raw")

    for doc in docs:
        chunks = chunk_document(doc)
        print(f"\n{'='*60}")
        print(f"{doc.filename}: {len(chunks)} chunks")
        print('='*60)
        for i, c in enumerate(chunks):
            print(f"\n[Chunk {i}] section='{c.section_label}' | {len(c.text.split())} words")
            print(f"  student={c.student_name} | company={c.company_hint} | package={c.package}")
            print(f"  Text preview: {c.text[:200].replace(chr(10), ' ')}")