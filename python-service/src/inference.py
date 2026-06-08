import os
import time
from dotenv import load_dotenv
from google import genai
from google.genai import errors as genai_errors
from google.genai import types
from vector_store import VectorStore

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# Singleton — load once, reuse across queries (answers your question #2)
_store = None

def get_store() -> VectorStore:
    global _store
    if _store is None:
        _store = VectorStore("../../data/processed/faiss_index")
        _store.load()
    return _store

SYSTEM_PROMPT = """You are a placement intelligence assistant for VESIT's Information Technology department.
You help students prepare for campus placements by answering questions based on real placement experiences shared by seniors.

Your role is to:
- Provide detailed, actionable advice based on the provided context
- Synthesize information from multiple experiences when relevant
- Be specific about rounds, question types, packages, and preparation tips
- Reference specific students' experiences with their names and years
- Give practical preparation advice and insights
- If information is limited, clearly state what's known and suggest general best practices
- Always structure answers under the requested sections below when possible
- Avoid verbose introductions and keep responses focused on the requested aspect
- Be encouraging and realistic about placement preparation"""

def format_context(chunks: list[dict]) -> str:
    parts = []
    for i, chunk in enumerate(chunks):
        parts.append(
            f"--- Context {i+1} (source: {chunk['source']}, year: {chunk['year']}, section: {chunk.get('section_label')}, score={chunk['score']:.3f}) ---\n{chunk['text']}"
        )
    return "\n\n".join(parts)

def build_fallback_answer(question: str, chunks: list[dict], error: str | None = None) -> str:
    if error:
        lines = [
            "The AI model could not generate a response due to an error:",
            error,
            "",
            "Here are the most relevant details extracted from senior experiences:",
            f"Question: {question}",
            ""
        ]
    else:
        lines = [
            "The AI model is temporarily unavailable, so here are the most relevant details extracted from senior experiences:",
            f"Question: {question}",
            ""
        ]
    for i, chunk in enumerate(chunks, start=1):
        snippet = chunk['text'].replace('\n', ' ').strip()[:350]
        lines.append(f"Source {i}: {chunk['source']} ({chunk['year']}) - {snippet}...")
    lines.append("")
    lines.append("Use these excerpts to answer under these headings: Interview rounds; Technical topics and questions; Package & role; Senior tips.")
    return "\n\n".join(lines)

def is_retryable_genai_error(exc: Exception) -> bool:
    status = getattr(exc, 'status_code', None)
    if status in {429, 503, 504}:
        return True
    message = str(exc).lower()
    return any(token in message for token in ['503', '429', '504', 'unavailable', 'rate limit'])


def build_prompt(question: str, aspect: str | None, chunks: list[dict]) -> str:
    heading = aspect or "Answer"
    package_role_instruction = ""
    if aspect and aspect.strip().lower() in {"package & role", "package and role", "package", "role"}:
        package_role_instruction = (
            "If available, include exact package, CTC, total compensation, salary details, "
            "and role information from the provided excerpts."
        )

    return f"""Based on the following placement experience excerpts from VESIT seniors:

{format_context(chunks)}

Question: {question}

Answer only the requested aspect: {heading}.
{package_role_instruction}
Use markdown with a single top-level heading exactly like this:
## {heading}
Keep the answer concise, focused, and directly relevant to the requested aspect.
Use bullet points or short paragraphs.
Do not add any extra introduction, summary, or filler.
If the requested aspect is not available in the provided context, say: No data available for this aspect.

Answer:"""


def query(question: str, company_filter: str = None, aspect: str | None = None, top_k: int = 5) -> dict:
    print(f"DEBUG: Query received - question: '{question}', company_filter: '{company_filter}', top_k: {top_k}")
    store = get_store()
    chunks = store.search(question, top_k=top_k, company_filter=company_filter)
    print(f"DEBUG: Retrieved {len(chunks)} chunks")
    for i, chunk in enumerate(chunks[:3]):  # Log first 3 chunks
        print(f"DEBUG: Chunk {i}: company='{chunk.get('company')}', score={chunk.get('score'):.3f}, text[:100]='{chunk.get('text', '')[:100]}...'")

    if not chunks:
        return {"answer": "No relevant placement data found.", "sources": []}

    context = format_context(chunks)

    prompt = build_prompt(question, aspect, chunks)

    response = None
    for attempt in range(1, 4):
        try:
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT,
                    temperature=0.2,
                    max_output_tokens=2048,
                )
            )
            break
        except (genai_errors.APIError, genai_errors.ServerError, genai_errors.ClientError) as exc:
            status = getattr(exc, 'status_code', None)
            print(f"WARNING: AI request failed (attempt {attempt}) with status={status}: {exc}")
            if attempt < 3 and is_retryable_genai_error(exc):
                wait = attempt * 2
                print(f"INFO: Retrying AI request in {wait}s...")
                time.sleep(wait)
                continue
            print("ERROR: AI service failed after retries.")
            return {
                "answer": build_fallback_answer(question, chunks, error=str(exc)),
                "sources": [
                    {
                        "file": c["source"],
                        "year": c["year"],
                        "company": c["company"],
                        "section": c.get("section_label"),
                        "student": c.get("student_name"),
                        "package": c.get("package"),
                        "score": c["score"]
                    }
                    for c in chunks
                ]
            }

    if response is None:
        return {
            "answer": build_fallback_answer(question, chunks, error="Unexpected AI service failure."),
            "sources": [
                {
                    "file": c["source"],
                    "year": c["year"],
                    "company": c["company"],
                    "section": c.get("section_label"),
                    "student": c.get("student_name"),
                    "package": c.get("package"),
                    "score": c["score"]
                }
                for c in chunks
            ]
        }

    return {
        "answer": response.text,
        "sources": [
            {
                "file": c["source"],
                "year": c["year"],
                "company": c["company"],
                "section": c.get("section_label"),
                "student": c.get("student_name"),
                "package": c.get("package"),
                "score": c["score"]
            }
            for c in chunks
        ]
    }


if __name__ == "__main__":
    questions = [
        "What technical topics were asked in the Deloitte interview?",
        "What was the package offered by Deloitte?",
        "How many rounds does Deloitte have and what are they?",
        "What tips do seniors give for the communication round?"
    ]

    for q in questions:
        print(f"\n{'='*60}")
        print(f"Q: {q}")
        result = query(q)
        print(f"A: {result['answer']}")
        print(f"Sources: {[s['file'] + ' > ' + str(s.get('section')) for s in result['sources']]}")