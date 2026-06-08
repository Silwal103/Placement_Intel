import sys
import re
from pathlib import Path
from pdf_parser import parse_all_pdfs
from chunker import chunk_document
from vector_store import VectorStore

def extract_year_from_folder(folder_name: str) -> int | None:
    """
    Matches folder names like:
    - 2024-25
    - 2023-24
    - 2024
    """
    match = re.search(r'(20\d{2})', folder_name)
    return int(match.group(1)) if match else None

def ingest_all(data_root: str, store_path: str):
    data_path = Path(data_root)
    all_chunks = []
    
    # Find all year folders
    year_folders = [f for f in data_path.iterdir() if f.is_dir()]
    
    if not year_folders:
        # No subfolders — treat data_root itself as a single folder
        # Ask user for year
        year_input = input("No year folders found. Enter year for these PDFs (e.g. 2024): ").strip()
        year = int(year_input) if year_input.isdigit() else None
        docs = parse_all_pdfs(str(data_path), year=year)
        for doc in docs:
            all_chunks.extend(chunk_document(doc))
    else:
        print(f"Found {len(year_folders)} year folders: {[f.name for f in year_folders]}")
        
        for folder in sorted(year_folders):
            year = extract_year_from_folder(folder.name)
            print(f"\n--- Processing {folder.name} (year={year}) ---")
            
            docs = parse_all_pdfs(str(folder), year=year)
            folder_chunks = []
            for doc in docs:
                chunks = chunk_document(doc)
                folder_chunks.extend(chunks)
            
            print(f"  → {len(docs)} PDFs, {len(folder_chunks)} chunks")
            all_chunks.extend(folder_chunks)
    
    print(f"\nTotal chunks across all years: {len(all_chunks)}")
    
    # Build and save index
    store = VectorStore(store_path)
    store.build(all_chunks)
    store.save()
    
    print("\nIngestion complete.")

if __name__ == "__main__":
    ingest_all(
        data_root="../data/raw",
        store_path="../data/processed/faiss_index"
    )

