const BASE_URL = process.env.NEXT_PUBLIC_API_URL;

export async function queryPlacementData(req: import("@/types").QueryRequest) {
  const res = await fetch(`${BASE_URL}/query`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      question: req.question,
      company: req.company || null,
      aspect: req.aspect || null,
      top_k: req.topK || 5,
    }),
  });

  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.message || "Query failed");
  }

  return res.json() as Promise<import("@/types").QueryResponse>;
}

export async function checkHealth() {
  const res = await fetch(`${BASE_URL}/health`);
  return res.json();
}