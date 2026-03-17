import Header from "@/components/layout/Header";
import IngestDashboard from "@/components/ingest/IngestDashboard";

export default function IngestPage() {
  return (
    <>
      <Header title="Ingest Data" />
      <div className="flex-1 overflow-y-auto">
        <IngestDashboard />
      </div>
    </>
  );
}
