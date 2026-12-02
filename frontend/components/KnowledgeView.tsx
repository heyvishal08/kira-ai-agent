"use client";

import { useEffect, useRef, useState } from "react";
import { FileCode, FileSpreadsheet, FileText, Loader2, Trash2, Upload } from "lucide-react";
import { DocumentItem } from "@/types";
import { cn, formatRelative } from "@/lib/utils";
import { Badge, Button, Card, CardHeader, EmptyState, ErrorBanner, PageHeader } from "@/components/ui";
import { TaskRowSkeleton } from "@/components/TaskRow";

const ACCEPT = ".pdf,.docx,.txt,.md,.csv,.json";

function formatBytes(b: number) {
  if (b < 1024) return `${b} B`;
  if (b < 1024 * 1024) return `${(b / 1024).toFixed(1)} KB`;
  return `${(b / 1024 / 1024).toFixed(1)} MB`;
}

function iconFor(name: string) {
  const n = name.toLowerCase();
  if (n.endsWith(".csv")) return FileSpreadsheet;
  if (n.endsWith(".json")) return FileCode;
  return FileText;
}

export function KnowledgeView() {
  const [documents, setDocuments] = useState<DocumentItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [dragging, setDragging] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const inputRef = useRef<HTMLInputElement | null>(null);

  const load = async () => {
    try {
      const res = await fetch("/api/documents");
      if (res.ok) setDocuments(await res.json());
    } catch {
      setError("Couldn’t load documents.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const upload = async (file?: File) => {
    if (!file) return;
    setUploading(true);
    setError(null);
    const form = new FormData();
    form.append("file", file);
    try {
      const res = await fetch("/api/documents/upload", { method: "POST", body: form });
      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || "Upload failed");
      }
      await load();
    } catch (err: any) {
      setError(err.message || "Upload failed");
    } finally {
      setUploading(false);
      if (inputRef.current) inputRef.current.value = "";
    }
  };

  const remove = async (id: string) => {
    try {
      await fetch(`/api/documents/${id}`, { method: "DELETE" });
      setDocuments((prev) => prev.filter((d) => d.id !== id));
    } catch (err) {
      console.error("Delete failed", err);
    }
  };

  return (
    <div className="space-y-8 animate-fade-in">
      <PageHeader
        title="Documents"
        description="Upload files KIRA can search when answering. Answers cite the exact passage and page they came from."
      />

      <input
        ref={inputRef}
        type="file"
        accept={ACCEPT}
        className="hidden"
        onChange={(e) => upload(e.target.files?.[0])}
      />

      <div
        onDragOver={(e) => {
          e.preventDefault();
          setDragging(true);
        }}
        onDragLeave={() => setDragging(false)}
        onDrop={(e) => {
          e.preventDefault();
          setDragging(false);
          upload(e.dataTransfer.files?.[0]);
        }}
        className={cn(
          "rounded-xl border border-dashed px-6 py-10 text-center transition-colors",
          dragging ? "border-indigo-500/60 bg-indigo-500/5" : "border-zinc-700/70 bg-surface-50/50"
        )}
      >
        <div className="w-10 h-10 mx-auto rounded-full bg-surface-200 border border-surface-border flex items-center justify-center text-zinc-400">
          {uploading ? <Loader2 className="w-5 h-5 animate-spin" /> : <Upload className="w-5 h-5" />}
        </div>
        <p className="mt-4 text-sm text-zinc-200">
          {uploading ? "Indexing your document…" : "Drag a file here, or"}
          {!uploading && (
            <button onClick={() => inputRef.current?.click()} className="ml-1 text-indigo-300 hover:text-indigo-200 font-medium">
              browse
            </button>
          )}
        </p>
        <p className="mt-1 text-xs text-zinc-500">PDF, DOCX, TXT, Markdown, CSV or JSON · up to 25 MB</p>
      </div>

      {error && <ErrorBanner message={error} onDismiss={() => setError(null)} />}

      <Card>
        <CardHeader
          title="Indexed documents"
          action={<span className="text-xs text-zinc-500">{documents.length} files</span>}
        />
        {loading ? (
          <TaskRowSkeleton rows={3} />
        ) : documents.length === 0 ? (
          <EmptyState
            icon={FileText}
            title="No documents yet"
            description="Upload a file above and KIRA will be able to answer questions about it."
            action={
              <Button size="sm" icon={Upload} onClick={() => inputRef.current?.click()}>
                Upload a file
              </Button>
            }
          />
        ) : (
          <ul className="divide-y divide-surface-border-subtle">
            {documents.map((doc) => {
              const Icon = iconFor(doc.original_filename);
              const ext = doc.original_filename.split(".").pop()?.toUpperCase();
              return (
                <li key={doc.id} className="group flex items-center gap-4 px-5 py-3.5">
                  <div className="w-8 h-8 rounded-md bg-surface-200 flex items-center justify-center text-zinc-400 flex-shrink-0">
                    <Icon className="w-4 h-4" />
                  </div>
                  <div className="min-w-0 flex-1">
                    <p className="text-sm text-zinc-100 truncate">{doc.original_filename}</p>
                    <p className="text-xs text-zinc-500 mt-0.5">
                      {ext} · {formatBytes(doc.file_size_bytes)} · {doc.chunk_count} chunks · {formatRelative(doc.created_at)}
                    </p>
                  </div>
                  <Badge tone={doc.status?.toUpperCase() === "FAILED" ? "red" : "green"} className="capitalize">
                    {doc.status?.toLowerCase()}
                  </Badge>
                  <button
                    onClick={() => remove(doc.id)}
                    className="p-1.5 rounded-md text-zinc-600 hover:text-rose-400 hover:bg-rose-500/10 transition-colors"
                    aria-label={`Delete ${doc.original_filename}`}
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </li>
              );
            })}
          </ul>
        )}
      </Card>
    </div>
  );
}
