import type { SourceReference } from "@/lib/types";

interface Props {
  source: SourceReference;
  index: number;
}

const TYPE_ICONS: Record<string, string> = {
  text: "📝",
  pdf: "📄",
  image: "🖼️",
  audio: "🎵",
  video: "🎥",
};

export default function SourceCard({ source, index }: Props) {
  return (
    <div className="bg-gray-800 border border-gray-600 rounded-lg p-3 text-xs">
      <div className="flex items-center justify-between mb-1">
        <span className="flex items-center gap-1 text-gray-300 font-medium">
          <span>{TYPE_ICONS[source.source_type] ?? "📎"}</span>
          <span className="truncate max-w-[140px]" title={source.source_file}>
            {source.source_file}
          </span>
        </span>
        <span className="text-green-400 font-mono">
          {(source.score * 100).toFixed(1)}%
        </span>
      </div>
      <div className="text-gray-400 text-xs capitalize mb-1">{source.source_type} · chunk {source.chunk_index}</div>
      {source.content_preview && (
        <p className="text-gray-500 truncate">{source.content_preview}</p>
      )}
    </div>
  );
}
