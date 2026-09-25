"use client";

import { useEffect, useState, useRef } from "react";
import { 
  FileText, 
  Upload, 
  Trash2, 
  Layers, 
  CheckCircle2, 
  AlertCircle, 
  Loader2,
  FileSpreadsheet,
  FileCode,
  File
} from "lucide-react";
import { DocumentItem } from "@/types";
import { formatDate } from "@/lib/utils";

export function KnowledgeView() {
  const [documents, setDocuments] = useState<DocumentItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement | null>(null);

  const loadDocuments = async () => {
    try {
      const res = await fetch("/api/documents");
      if (res.ok) {
        const data = await res.json();
        setDocuments(data);
      }
    } catch (err: any) {
      setError("Failed to fetch documents");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadDocuments();
  }, []);

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setUploading(true);
    setError(null);
    const formData = new FormData();
    formData.append("file", file);

    try {
      const res = await fetch("/api/documents/upload", {
        method: "POST",
        body: formData,
      });
      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail || "Upload failed");
      }
      await loadDocuments();
    } catch (err: any) {
      setError(err.message || "Failed to upload document");
    } finally {
      setUploading(false);
      if (fileInputRef.current) fileInputRef.current.value = "";
    }
  };

  const handleDelete = async (docId: string) => {
    try {
      await fetch(`/api/documents/${docId}`, { method: "DELETE" });
      setDocuments((prev) => prev.filter((d) => d.id !== docId));
    } catch (err) {
      console.error("Delete failed", err);
    }
  };

  const getFormatIcon = (filename: string) => {
    const lower = filename.toLowerCase();
    if (lower.endsWith(".csv")) return FileSpreadsheet;
    if (lower.endsWith(".json")) return FileCode;
    return FileText;
  };

  return (
    <div className="max-w-6xl mx-auto w-full py-3 sm:py-6 space-y-5 sm:space-y-8">
      <div>
        <h2 className="text-xl sm:text-2xl font-bold text-white tracking-tight">RAGForge Knowledge Center</h2>
        <p className="text-zinc-400 text-xs mt-1">
          Upload and index institutional documents, financial filings, and datasets for grounded semantic retrieval.
        </p>
      </div>

      {/* Upload Dropzone */}
      <div className="glass-panel p-5 sm:p-8 rounded-2xl border-dashed border-surface-border text-center space-y-4">
        <div className="w-12 h-12 rounded-xl bg-indigo-500/10 border border-indigo-500/20 text-indigo-400 mx-auto flex items-center justify-center">
          <Upload className="w-6 h-6" />
        </div>
        <div>
          <h4 className="text-sm font-semibold text-white mb-1">Upload New Document to Knowledge Base</h4>
          <p className="text-xs text-zinc-400">
            Supported formats: PDF, DOCX, TXT, Markdown, CSV, JSON (Up to 25MB)
          </p>
        </div>
        <div>
          <input
            type="file"
            ref={fileInputRef}
            onChange={handleFileUpload}
            className="hidden"
            accept=".pdf,.docx,.txt,.md,.csv,.json"
          />
          <button
            onClick={() => fileInputRef.current?.click()}
            disabled={uploading}
            className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white text-xs font-medium transition shadow-md shadow-indigo-600/20"
          >
            {uploading ? (
              <>
                <Loader2 className="w-4 h-4 animate-spin" />
                <span>Indexing Document...</span>
              </>
            ) : (
              <>
                <Upload className="w-4 h-4" />
                <span>Select Document</span>
              </>
            )}
          </button>
        </div>
        {error && (
          <div className="p-3 rounded-lg bg-rose-500/10 border border-rose-500/20 text-rose-400 text-xs inline-block">
            {error}
          </div>
        )}
      </div>

      {/* Indexed Documents Table */}
      <div className="glass-panel p-4 sm:p-6 rounded-2xl space-y-4">
        <div className="flex items-center justify-between pb-3 border-b border-surface-border">
          <h3 className="text-sm font-semibold text-white">Indexed Documents</h3>
          <span className="text-xs font-mono text-zinc-400">{documents.length} files</span>
        </div>

        {documents.length > 0 ? (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="text-zinc-500 font-mono text-[10px] uppercase border-b border-surface-border">
                  <th className="pb-3 font-semibold">Document</th>
                  <th className="pb-3 font-semibold">Format</th>
                  <th className="pb-3 font-semibold">Size</th>
                  <th className="pb-3 font-semibold">Status</th>
                  <th className="pb-3 font-semibold">Uploaded</th>
                  <th className="pb-3 font-semibold text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-surface-border/60">
                {documents.map((doc) => {
                  const Icon = getFormatIcon(doc.original_filename);
                  return (
                    <tr key={doc.id} className="hover:bg-surface-100/40 transition">
                      <td className="py-3 pr-4 flex items-center gap-2.5 font-medium text-white">
                        <Icon className="w-4 h-4 text-indigo-400 flex-shrink-0" />
                        <span className="truncate max-w-xs">{doc.original_filename}</span>
                      </td>
                      <td className="py-3 text-zinc-400 uppercase font-mono text-[10px]">
                        {doc.original_filename.split(".").pop()}
                      </td>
                      <td className="py-3 text-zinc-400 font-mono text-[10px]">
                        {(doc.file_size_bytes / 1024).toFixed(1)} KB
                      </td>
                      <td className="py-3">
                        <span className="text-[10px] font-mono px-2 py-0.5 rounded-full bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                          {doc.status}
                        </span>
                      </td>
                      <td className="py-3 text-zinc-500 font-mono text-[10px]">
                        {formatDate(doc.created_at)}
                      </td>
                      <td className="py-3 text-right">
                        <button
                          onClick={() => handleDelete(doc.id)}
                          className="text-zinc-500 hover:text-rose-400 transition p-1"
                        >
                          <Trash2 className="w-4 h-4" />
                        </button>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="py-8 text-center text-xs text-zinc-500">
            No documents indexed yet. Upload a file above to enable RAGForge semantic retrieval.
          </div>
        )}
      </div>
    </div>
  );
}
