export type DocumentRecord = {
  id: string;
  filename: string;
  status: "uploaded" | "indexing" | "indexed" | "failed";
  page_count: number;
  chunk_count: number;
  figure_count: number;
  table_count: number;
  error?: string | null;
  summary?: PaperSummary | null;
};

export type ChunkMetadata = {
  document_id: string;
  document_name: string;
  page_number?: number | null;
  section_title?: string | null;
  source_type: string;
  figure_id?: string | null;
  table_id?: string | null;
  caption?: string | null;
};

export type EvidenceItem = {
  chunk_id: string;
  text: string;
  score: number;
  citation: string;
  metadata: ChunkMetadata;
};

export type ChatResponse = {
  answer: string;
  citations: string[];
  evidence: EvidenceItem[];
};

export type PaperSummary = {
  material_system: string;
  research_objective: string;
  preparation_method: string;
  characterization_methods: string[];
  key_performance_metrics: string[];
  main_conclusions: string[];
  limitations_or_open_questions: string[];
  citations: string[];
};
