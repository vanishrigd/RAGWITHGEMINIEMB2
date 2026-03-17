"use client";

import { useState, useCallback } from "react";
import type { IngestionStatus, IngestedFile } from "@/lib/types";
import { ingestText, ingestFile, ingestImages, getIngestedFiles } from "@/lib/api";

function getEndpoint(file: File): "pdf" | "audio" | "video" | "image" {
  const ext = file.name.split(".").pop()?.toLowerCase() ?? "";
  if (ext === "pdf") return "pdf";
  if (["mp3", "wav"].includes(ext)) return "audio";
  if (["mp4", "mov"].includes(ext)) return "video";
  return "image";
}

export function useIngest() {
  const [statuses, setStatuses] = useState<IngestionStatus[]>([]);
  const [ingestedFiles, setIngestedFiles] = useState<IngestedFile[]>([]);
  const [loadingFiles, setLoadingFiles] = useState(false);

  const updateStatus = (filename: string, update: Partial<IngestionStatus>) => {
    setStatuses((prev) =>
      prev.map((s) => (s.filename === filename ? { ...s, ...update } : s))
    );
  };

  const ingestFiles = useCallback(async (files: File[]) => {
    const newStatuses: IngestionStatus[] = files.map((f) => ({
      filename: f.name,
      status: "uploading",
    }));
    setStatuses((prev) => [...prev, ...newStatuses]);

    const imageFiles = files.filter((f) => getEndpoint(f) === "image");
    const otherFiles = files.filter((f) => getEndpoint(f) !== "image");

    if (imageFiles.length > 0) {
      const names = imageFiles.map((f) => f.name);
      try {
        const res = await ingestImages(imageFiles);
        names.forEach((name) =>
          updateStatus(name, {
            status: "success",
            message: res.message,
            chunks: res.chunks_ingested,
          })
        );
      } catch (err) {
        names.forEach((name) =>
          updateStatus(name, {
            status: "error",
            message: err instanceof Error ? err.message : "Upload failed",
          })
        );
      }
    }

    for (const file of otherFiles) {
      const ep = getEndpoint(file);
      if (ep === "image") continue; // already handled above
      const endpoint = ep as "pdf" | "audio" | "video";
      try {
        const res = await ingestFile(endpoint, file);
        updateStatus(file.name, {
          status: "success",
          message: res.message,
          chunks: res.chunks_ingested,
        });
      } catch (err) {
        updateStatus(file.name, {
          status: "error",
          message: err instanceof Error ? err.message : "Upload failed",
        });
      }
    }

    await refreshIngestedFiles();
  }, []);

  const ingestRawText = useCallback(async (text: string, sourceName?: string) => {
    const key = sourceName || "text_input";
    setStatuses((prev) => [
      ...prev,
      { filename: key, status: "uploading" },
    ]);
    try {
      const res = await ingestText({ text, source_name: sourceName });
      updateStatus(key, {
        status: "success",
        message: res.message,
        chunks: res.chunks_ingested,
      });
      await refreshIngestedFiles();
    } catch (err) {
      updateStatus(key, {
        status: "error",
        message: err instanceof Error ? err.message : "Ingestion failed",
      });
    }
  }, []);

  const refreshIngestedFiles = useCallback(async () => {
    setLoadingFiles(true);
    try {
      const data = await getIngestedFiles();
      setIngestedFiles(data.files);
    } catch {
      // silently fail
    } finally {
      setLoadingFiles(false);
    }
  }, []);

  const clearStatuses = useCallback(() => setStatuses([]), []);

  return {
    statuses,
    ingestedFiles,
    loadingFiles,
    ingestFiles,
    ingestRawText,
    refreshIngestedFiles,
    clearStatuses,
  };
}
