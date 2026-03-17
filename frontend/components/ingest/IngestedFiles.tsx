import type { IngestedFile } from "@/lib/types";

interface Props {
  files: IngestedFile[];
  loading: boolean;
  onRefresh: () => void;
}

const TYPE_ICONS: Record<string, string> = {
  text: "📝",
  pdf: "📄",
  image: "🖼️",
  audio: "🎵",
  video: "🎥",
};

export default function IngestedFiles({ files, loading, onRefresh }: Props) {
  return (
    <div className="bg-gray-800 rounded-xl border border-gray-700 p-4">
      <div className="flex items-center justify-between mb-3">
        <h3 className="text-white font-medium">Ingested Files ({files.length})</h3>
        <button
          onClick={onRefresh}
          disabled={loading}
          className="text-gray-500 hover:text-gray-300 text-xs transition-colors disabled:opacity-50"
          aria-label="Refresh ingested files list"
        >
          {loading ? "Loading…" : "↻ Refresh"}
        </button>
      </div>
      {files.length === 0 ? (
        <p className="text-gray-500 text-sm text-center py-4">No files ingested yet.</p>
      ) : (
        <ul className="space-y-2 max-h-72 overflow-y-auto">
          {files.map((f) => (
            <li key={`${f.source_file}-${f.source_type}`} className="flex items-center gap-3 text-sm border-b border-gray-700 pb-2 last:border-0">
              <span className="text-lg">{TYPE_ICONS[f.source_type] ?? "📎"}</span>
              <div className="flex-1 min-w-0">
                <p className="text-gray-300 truncate" title={f.source_file}>{f.source_file}</p>
                <p className="text-gray-500 text-xs">
                  {f.source_type} · {f.chunks} chunks · {new Date(f.timestamp).toLocaleDateString()}
                </p>
              </div>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
