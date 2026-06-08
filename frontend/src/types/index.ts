export interface Source {
  file: string;
  year: number;
  company: string;
  section: string;
  student: string;
  package: string | null;
  score: number;
}

export interface QueryResponse {
  answer: string;
  sources: Source[];
  responseTimeMs: number;
}

export interface QueryRequest {
  question: string;
  company?: string;
  aspect?: string;
  topK?: number;
}