
export interface Conversation {
  id: number;
  organization_id: number;
  user_id: number;
  title: string;
  created_at: string;
  updated_at: string;
}

export interface ConversationListResponse {
  total: number;
  conversations: Conversation[];
}

export interface CitationSource {
  source_id: string;
  chunk_id: number;
  document_id: number;
  filename: string;
  page_number: number | null;
  chunk_index: number;
  content: string;
  similarity_score: number;
  excerpt: string;
  file_url: string;
  page_url: string | null;
}

export interface ChatMessage {
  id: number;
  conversation_id: number;
  role: "user" | "assistant";
  content: string;
  sources: CitationSource[];
  response_metadata: Record<string, unknown>;
  created_at: string;
}

export interface MessageListResponse {
  conversation_id: number;
  total: number;
  messages: ChatMessage[];
}

export interface ChatRequest {
  question: string;
  top_k?: number;
  min_similarity?: number;
  document_id?: number | null;
}

export interface ChatResponse {
  conversation_id: number;
  user_message_id: number;
  assistant_message_id: number;
  question: string;
  answer: string;
  model: string;
  sources: CitationSource[];
  total_sources: number;
  retrieved_sources: number;
  context_sources: number;
  has_context: boolean;
  citations_valid: boolean;
  citation_count: number;
  prompt_tokens: number;
  completion_tokens: number;
  total_tokens: number;
  retrieval_time_ms: number;
  generation_time_ms: number;
  total_time_ms: number;
}

export interface StreamStatus {
  stage?: string;
  status?: string;
  message?: string;
  retrieved_sources?: number;
  context_sources?: number;
}

export interface StreamToken {
  content: string;
  provisional?: boolean;
}

export interface StreamError {
  status_code?: number;
  message: string;
}

export interface StreamCallbacks {
  onStatus: (data: StreamStatus) => void;
  onToken: (data: StreamToken) => void;
  onDone: (data: ChatResponse) => void;
}
