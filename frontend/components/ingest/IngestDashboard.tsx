"use client";

import { useEffect } from "react";
import FileUploader from "./FileUploader";
import TextInput from "./TextInput";
import IngestionStatus from "./IngestionStatus";
import IngestedFiles from "./IngestedFiles";
import { useIngest } from "@/hooks/useIngest";

export default function IngestDashboard() {
  const {
    statuses,
    ingestedFiles,
    loadingFiles,
    ingestFiles,
    ingestRawText,
    refreshIngestedFiles,
    clearStatuses,
  } = useIngest();

  const isUploading = statuses.some((s) => s.status === "uploading");

  useEffect(() => {
    refreshIngestedFiles();
  }, [refreshIngestedFiles]);

  return (
    <div className="max-w-2xl mx-auto px-4 py-6 space-y-6">
      <FileUploader onFiles={ingestFiles} disabled={isUploading} />
      <TextInput onSubmit={ingestRawText} disabled={isUploading} />
      <IngestionStatus statuses={statuses} onClear={clearStatuses} />
      <IngestedFiles
        files={ingestedFiles}
        loading={loadingFiles}
        onRefresh={refreshIngestedFiles}
      />
    </div>
  );
}
