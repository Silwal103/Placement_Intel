import faiss
import numpy as np
import pickle
import os
from pathlib import Path
from sentence_transformers import SentenceTransformer
from chunker import TextChunk

# This model is small (90MB), fast, and excellent for retrieval tasks
# It's specifically trained for semantic search
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

class VectorStore:
    def __init__(self, store_path: str):
        self.store_path = Path(store_path)
        self.model = SentenceTransformer(EMBEDDING_MODEL)
        self.index = None
        self.chunks: list[TextChunk] = []  # metadata parallel to FAISS index
        
        print(f"Embedding model loaded: {EMBEDDING_MODEL}")
        print(f"Embedding dimension: {self.model.get_sentence_embedding_dimension()}")
    
    def build(self, chunks: list[TextChunk], batch_size: int = 64):
        """Embed all chunks and build FAISS index."""
        if not chunks:
            print("No chunks to embed. Skipping index build.")
            return
        
        print(f"Building index for {len(chunks)} chunks...")
        
        texts = [chunk.text for chunk in chunks]
        
        # Encode in batches (memory efficient)
        embeddings = self.model.encode(
            texts,
            batch_size=batch_size,
            show_progress_bar=True,
            normalize_embeddings=True  # for cosine similarity
        )
        
        embeddings = np.array(embeddings, dtype=np.float32)
        dim = embeddings.shape[1]
        
        # IndexFlatIP = Inner Product (= cosine sim when normalized)
        # For larger datasets (>100k chunks), switch to IndexIVFFlat
        self.index = faiss.IndexFlatIP(dim)
        self.index.add(embeddings)
        self.chunks = chunks
        
        print(f"Index built. Total vectors: {self.index.ntotal}")
    
    def save(self):
        """Persist index and metadata to disk."""
        self.store_path.mkdir(parents=True, exist_ok=True)
        
        faiss.write_index(self.index, str(self.store_path / "index.faiss"))
        
        with open(self.store_path / "chunks.pkl", "wb") as f:
            pickle.dump(self.chunks, f)
        
        print(f"Saved to {self.store_path}")
    
    def load(self):
        """Load existing index from disk."""
        index_path = self.store_path / "index.faiss"
        chunks_path = self.store_path / "chunks.pkl"
        
        if not index_path.exists():
            raise FileNotFoundError(f"No index found at {index_path}. Run the ingestion pipeline first.")
        
        self.index = faiss.read_index(str(index_path))
        
        with open(chunks_path, "rb") as f:
            self.chunks = pickle.load(f)
        
        print(f"Loaded index with {self.index.ntotal} vectors")
    
    def search(self, query: str, top_k: int = 5, company_filter: str = None) -> list[dict]:
        """Retrieve most relevant chunks for a query."""
        print(f"DEBUG VectorStore: search called with query='{query}', company_filter='{company_filter}', top_k={top_k}")
        
        query_embedding = self.model.encode(
            [query],
            normalize_embeddings=True
        ).astype(np.float32)
        
        # When using a company filter, search a larger candidate set so relevant
        # company-specific chunks are not not missed by the initial top-k results.
        if company_filter and company_filter.strip():
            search_k = min(self.index.ntotal, max(top_k * 10, 50))
        else:
            search_k = top_k
        print(f"DEBUG VectorStore: search_k={search_k}")
        scores, indices = self.index.search(query_embedding, search_k)
        
        results = []
        filtered_count = 0
        for score, idx in zip(scores[0], indices[0]):
            if idx == -1:  # FAISS returns -1 for empty slots
                continue
            
            chunk = self.chunks[idx]
            
            # Optional: filter by company
            if company_filter and company_filter.strip():
                if not chunk.company_hint or not chunk.company_hint.strip():
                    # Skip chunks with no company information when filtering
                    filtered_count += 1
                    continue
                    
                chunk_company = chunk.company_hint.strip()
                filter_company = company_filter.strip()
                # Check if the filter company is contained in the chunk company, or vice versa
                # This handles cases like "TCS" matching "TCS Digital" or "Quantiphi" matching "Quantiphi Analytics"
                if not (
                    filter_company.upper() in chunk_company.upper() or
                    chunk_company.upper() in filter_company.upper()
                ):
                    filtered_count += 1
                    continue
            
            results.append({
                "chunk_id": chunk.chunk_id,
                "text": chunk.text,
                "source": chunk.source_file,
                "year": chunk.year,
                "company": chunk.company_hint,
                "score": float(score),
                "section_label": getattr(chunk, 'section_label', None),
                "student_name": getattr(chunk, 'student_name', None),
                "package": getattr(chunk, 'package', None)
            })
            
            if len(results) >= top_k:
                break
        
        print(f"DEBUG VectorStore: Found {len(results)} results after filtering {filtered_count} chunks")
        if company_filter and not results:
            # If no filtered results were found in the first candidate set, retry
            # against the full index to avoid missing smaller company buckets.
            print("DEBUG VectorStore: no results after company filtering, retrying full index search")
            scores, indices = self.index.search(query_embedding, self.index.ntotal)
            results = []
            filtered_count = 0
            for score, idx in zip(scores[0], indices[0]):
                if idx == -1:
                    continue
                chunk = self.chunks[idx]
                if not chunk.company_hint or not chunk.company_hint.strip():
                    filtered_count += 1
                    continue
                chunk_company = chunk.company_hint.strip()
                filter_company = company_filter.strip()
                if not (
                    filter_company.upper() in chunk_company.upper() or
                    chunk_company.upper() in filter_company.upper()
                ):
                    filtered_count += 1
                    continue
                results.append({
                    "chunk_id": chunk.chunk_id,
                    "text": chunk.text,
                    "source": chunk.source_file,
                    "year": chunk.year,
                    "company": chunk.company_hint,
                    "score": float(score),
                    "section_label": getattr(chunk, 'section_label', None),
                    "student_name": getattr(chunk, 'student_name', None),
                    "package": getattr(chunk, 'package', None)
                })
                if len(results) >= top_k:
                    break
            print(f"DEBUG VectorStore: Fallback found {len(results)} results after filtering {filtered_count} chunks")
        return results


if __name__ == "__main__":
    from pdf_parser import parse_all_pdfs
    from chunker import chunk_document
    
    # Full pipeline test
    docs = parse_all_pdfs("../data/raw")
    
    all_chunks = []
    for doc in docs:
        chunks = chunk_document(doc)
        all_chunks.extend(chunks)
    
    print(f"Total chunks to embed: {len(all_chunks)}")
    
    store = VectorStore("../../data/processed/faiss_index")
    store.build(all_chunks)
    store.save()
    
    # Test retrieval
    print("\n--- Testing retrieval ---")
    results = store.search("What topics does TCS ask in technical interviews?", top_k=3)
    for r in results:
        print(f"\nScore: {r['score']:.3f} | Source: {r['source']} | Year: {r['year']}")
        print(f"Text: {r['text'][:200]}...")