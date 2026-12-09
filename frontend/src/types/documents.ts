
export type DocumentStatus =
  | "pending"
  | "processing"
  | "completed"
  | "failed";

export interface KnowledgeDocument {
  id: number;
  organization_id: number;
  uploaded_by: number;
  filename: string;
  content_type: string;
  file_size: number;
  status: DocumentStatus;
  page_count: number | null;
  created_at: string;
  updated_at: string;
}

export interface DocumentListResponse {
  total: number;
  documents: KnowledgeDocument[];
}

export interface DocumentUploadResponse {
  message: string;
  document: KnowledgeDocument;
}

export interface DocumentProcessResponse {
  message: string;
  document: KnowledgeDocument;
  character_count: number;
}

export interface ChunkGenerationResponse {
  message: string;
  document_id: number;
  total_chunks: number;
  chunk_size: number;
  chunk_overlap: number;
}

export interface EmbeddingGenerationResponse {
  message: string;
  document_id: number;
  total_chunks: number;
  generated_embeddings: number;
  skipped_chunks: number;
  model: string;
  dimensions: number;
}

export interface EmbeddingStatus {
  document_id: number;
  total_chunks: number;
  embedded_chunks: number;
  pending_chunks: number;
  progress_percentage: number;
  is_ready: boolean;
}

export interface DocumentDeleteResponse {
  message: string;
  document_id: number;
}

export interface ManagedDocument extends KnowledgeDocument {
  embedding: EmbeddingStatus | null;
}

export type PipelineStage =
  | "idle"
  | "uploading"
  | "extracting"
  | "chunking"
  | "embedding"
  | "completed"
  | "failed";
