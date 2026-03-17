import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timezone

from pinecone import Pinecone, ServerlessSpec

from app.config import settings

logger = logging.getLogger(__name__)

NAMESPACE_MAP = {
    "text": "ns_text",
    "pdf": "ns_pdf",
    "image": "ns_image",
    "audio": "ns_audio",
    "video": "ns_video",
}


def get_pinecone_index():
    """Initialize Pinecone client and return the index, creating it if needed."""
    pc = Pinecone(api_key=settings.pinecone_api_key)
    existing = [idx.name for idx in pc.list_indexes()]
    if settings.pinecone_index_name not in existing:
        logger.info("Creating Pinecone index '%s'", settings.pinecone_index_name)
        pc.create_index(
            name=settings.pinecone_index_name,
            dimension=settings.embedding_dimensions,
            metric="cosine",
            spec=ServerlessSpec(cloud="aws", region="us-east-1"),
        )
    return pc.Index(settings.pinecone_index_name)


# Module-level index
_index = None


def index():
    global _index
    if _index is None:
        _index = get_pinecone_index()
    return _index


async def upsert_vectors(
    vectors: List[List[float]],
    source_type: str,
    source_file: str,
    content_previews: List[str],
    start_chunk_index: int = 0,
) -> int:
    """Upsert vectors into Pinecone in batches of 100."""
    namespace = NAMESPACE_MAP.get(source_type, "ns_text")
    timestamp = datetime.now(timezone.utc).isoformat()
    records = []
    for i, (vec, preview) in enumerate(zip(vectors, content_previews)):
        chunk_idx = start_chunk_index + i
        record_id = f"{source_file}__chunk_{chunk_idx}"
        records.append({
            "id": record_id,
            "values": vec,
            "metadata": {
                "source_type": source_type,
                "source_file": source_file,
                "chunk_index": chunk_idx,
                "content_preview": preview[:200],
                "timestamp": timestamp,
            },
        })

    batch_size = 100
    total_upserted = 0
    idx = index()
    for batch_start in range(0, len(records), batch_size):
        batch = records[batch_start : batch_start + batch_size]
        idx.upsert(vectors=batch, namespace=namespace)
        total_upserted += len(batch)
        logger.info(
            "Upserted batch of %d vectors to namespace '%s' (source=%s)",
            len(batch), namespace, source_file,
        )
    return total_upserted


async def query_vectors(
    query_vector: List[float],
    top_k: int = 5,
    source_type: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """Query Pinecone for similar vectors."""
    idx = index()
    results = []

    namespaces_to_search = (
        [NAMESPACE_MAP[source_type]] if source_type and source_type in NAMESPACE_MAP
        else list(NAMESPACE_MAP.values())
    )

    for ns in namespaces_to_search:
        try:
            resp = idx.query(
                vector=query_vector,
                top_k=top_k,
                namespace=ns,
                include_metadata=True,
            )
            for match in resp.matches:
                results.append({
                    "id": match.id,
                    "score": match.score,
                    "metadata": match.metadata,
                })
        except Exception as e:
            logger.warning("Query failed for namespace '%s': %s", ns, e)

    results.sort(key=lambda x: x["score"], reverse=True)
    return results[:top_k]


async def list_ingested_files() -> List[Dict[str, Any]]:
    """List unique ingested files across all namespaces."""
    idx = index()
    files: Dict[str, Dict[str, Any]] = {}

    for source_type, ns in NAMESPACE_MAP.items():
        try:
            stats = idx.describe_index_stats()
            ns_stats = stats.namespaces.get(ns)
            if ns_stats and ns_stats.vector_count > 0:
                # Fetch a sample to get file names
                resp = idx.query(
                    vector=[0.0] * settings.embedding_dimensions,
                    top_k=100,
                    namespace=ns,
                    include_metadata=True,
                )
                for match in resp.matches:
                    meta = match.metadata or {}
                    sf = meta.get("source_file", "unknown")
                    if sf not in files:
                        files[sf] = {
                            "source_file": sf,
                            "source_type": source_type,
                            "chunks": 0,
                            "timestamp": meta.get("timestamp", ""),
                        }
                    files[sf]["chunks"] += 1
        except Exception as e:
            logger.warning("Could not list files for namespace '%s': %s", ns, e)

    return list(files.values())
