export type SourceType = "text" | "pdf" | "image" | "audio" | "video" | "all";

export interface SourceReference {
  source_file: string;
  source_type: string;
  chunk_index: number;
  content_preview: string;
  score: number;
  timestamp: string;
}

export interface Message {
  id: string;
  role: "user" | "assistant";
  content: string;
  sources?: SourceReference[];
  isStreaming?: boolean;
}

export interface QueryRequest {
  question: string;
  source_type?: string;
  top_k?: number;
}

export interface QueryResponse {
  answer: string;
  sources: SourceReference[];
  question: string;
}

export interface TextIngestRequest {
  text: string;
  source_name?: string;
}

export interface IngestResponse {
  success: boolean;
  message: string;
  chunks_ingested: number;
  source_file: string;
  source_type: string;
}

export interface IngestedFile {
  source_file: string;
  source_type: string;
  chunks: number;
  timestamp: string;
}

export interface IngestedFilesResponse {
  files: IngestedFile[];
  total: number;
}

export interface HealthResponse {
  status: string;
  timestamp: string;
}

export interface IngestionStatus {
  filename: string;
  status: "idle" | "uploading" | "success" | "error";
  message?: string;
  chunks?: number;
}
