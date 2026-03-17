import type { Message } from "@/lib/types";
import StreamingText from "./StreamingText";
import SourceCard from "./SourceCard";

interface Props {
  message: Message;
}

export default function MessageBubble({ message }: Props) {
  const isUser = message.role === "user";

  return (
    <div className={`flex flex-col ${isUser ? "items-end" : "items-start"} gap-2 mb-4`}>
      <div
        className={`max-w-[80%] rounded-2xl px-4 py-3 text-sm leading-relaxed ${
          isUser
            ? "bg-blue-600 text-white rounded-br-sm"
            : "bg-gray-700 text-gray-100 rounded-bl-sm"
        }`}
      >
        {isUser ? (
          <span className="whitespace-pre-wrap break-words">{message.content}</span>
        ) : (
          <StreamingText
            content={message.content || (message.isStreaming ? "" : "…")}
            isStreaming={message.isStreaming ?? false}
          />
        )}
      </div>
      {!isUser && message.sources && message.sources.length > 0 && (
        <div className="max-w-[80%] w-full">
          <p className="text-gray-500 text-xs mb-2 ml-1">Sources</p>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
            {message.sources.map((src, i) => (
              <SourceCard key={`${src.source_file}-${i}`} source={src} index={i} />
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
