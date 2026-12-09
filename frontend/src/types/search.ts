
export interface SearchRequest {
  query: string;
  top_k?: number;
  min_similarity?: number;
  document_id?: number | null;
}

export interface SearchResult {
  chunk_id: number;
  document_id: number;
  filename: string;
  chunk_index: number;
  page_number: number | null;
  content: string;
  similarity_score: number;
}

export interface SearchResponse {
  query: string;
  total_results: number;
  search_time_ms: number;
  embedding_model: string;
  results: SearchResult[];
}
