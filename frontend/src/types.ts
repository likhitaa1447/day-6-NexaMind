export type ConversationMode = "general" | "document" | "hybrid";

export interface SourceCitation {
  document_id: string;
  document_name: string;
  page_number: number | null;
  chunk_index: number;
  score: number;
  excerpt: string;
}

export interface Message {
  id: string;
  role: "user" | "assistant";
  content: string;
  sources?: SourceCitation[];
}
