from app.models.document import ChunkMetadata


def format_citation(metadata: ChunkMetadata) -> str:
    parts = [metadata.document_name]
    if metadata.figure_id:
        parts.append(f"{metadata.figure_id} caption")
    elif metadata.table_id:
        parts.append(metadata.table_id)
    if metadata.page_number:
        parts.append(f"p. {metadata.page_number}")
    return "[" + ", ".join(parts) + "]"
