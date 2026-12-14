import { FileText, Link2, Layers3 } from "lucide-react";
import type { SourceCitation } from "../types";

interface DocumentItem {
  id: string;
  name: string;
  page_count: number;
  chunk_count: number;
}

interface Props {
  documents: DocumentItem[];
  sources: SourceCitation[];
  mode: string;
  open: boolean;
  onClose: () => void;
}

export function ContextPanel({ documents, sources, mode, open, onClose }: Props) {
  return (
    <aside className={`context-panel ${open ? "open" : ""}`}>
      <div className="context-header">
        <div>
          <span className="eyebrow">Context</span>
          <h3>Knowledge view</h3>
        </div>
        <button className="panel-close" onClick={onClose}>×</button>
      </div>

      <section>
        <div className="section-heading"><Layers3 size={15} /> Session context</div>
        <div className="context-card">
          <span>Active mode</span>
          <strong>{mode}</strong>
          <span>Documents</span>
          <strong>{documents.length}</strong>
        </div>
      </section>

      <section>
        <div className="section-heading"><FileText size={15} /> Uploaded documents</div>
        {documents.length === 0 ? (
          <p className="empty-copy">Upload PDF or DOCX files to ground answers.</p>
        ) : documents.map((document) => (
          <div className="document-row" key={document.id}>
            <div className="file-icon"><FileText size={16} /></div>
            <div className="document-meta">
              <strong>{document.name}</strong>
              <span>{document.page_count} pages · {document.chunk_count} chunks</span>
            </div>
          </div>
        ))}
      </section>

      <section>
        <div className="section-heading"><Link2 size={15} /> Retrieved sources</div>
        {sources.length === 0 ? (
          <p className="empty-copy">Relevant citations will appear here.</p>
        ) : sources.map((source, index) => (
          <div className="source-card" key={`${source.document_id}-${source.chunk_index}`}>
            <div className="source-top">
              <strong>{index + 1}. {source.document_name}</strong>
              <span>{Math.round(source.score * 100)}%</span>
            </div>
            <p>{source.excerpt}</p>
            <small>Page {source.page_number ?? "N/A"} · Chunk {source.chunk_index + 1}</small>
          </div>
        ))}
      </section>
    </aside>
  );
}
