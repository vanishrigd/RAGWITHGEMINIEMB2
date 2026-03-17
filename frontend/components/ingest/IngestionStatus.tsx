import type { IngestionStatus } from "@/lib/types";

interface Props {
  statuses: IngestionStatus[];
  onClear: () => void;
}

const STATUS_STYLE: Record<string, string> = {
  uploading: "text-yellow-400",
  success: "text-green-400",
  error: "text-red-400",
  idle: "text-gray-400",
};

const STATUS_ICON: Record<string, string> = {
  uploading: "⏳",
  success: "✅",
  error: "❌",
  idle: "⚪",
};

export default function IngestionStatus({ statuses, onClear }: Props) {
  if (statuses.length === 0) return null;

  return (
    <div className="bg-gray-800 rounded-xl border border-gray-700 p-4">
      <div className="flex items-center justify-between mb-3">
        <h3 className="text-white font-medium">Upload Status</h3>
        <button
          onClick={onClear}
          className="text-gray-500 hover:text-gray-300 text-xs transition-colors"
          aria-label="Clear status list"
        >
          Clear
        </button>
      </div>
      <ul className="space-y-2">
        {statuses.map((s) => (
          <li key={s.filename} className="flex items-start gap-3 text-sm">
            <span className="mt-0.5">{STATUS_ICON[s.status]}</span>
            <div className="flex-1 min-w-0">
              <p className="text-gray-300 truncate" title={s.filename}>{s.filename}</p>
              <p className={`text-xs ${STATUS_STYLE[s.status]}`}>
                {s.status === "uploading" && "Uploading & ingesting…"}
                {s.status === "success" && `${s.message}${s.chunks !== undefined ? ` (${s.chunks} chunks)` : ""}`}
                {s.status === "error" && s.message}
              </p>
            </div>
          </li>
        ))}
      </ul>
    </div>
  );
}
