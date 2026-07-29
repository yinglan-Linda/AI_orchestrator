import re
from pathlib import Path

def search_knowledge(query, file_path="Notebook.md", top_k=3):
    """
    Very simple keyword-based retrieval.
    It reads a text file and returns the most relevant chunks.
    """
    if not Path(file_path).exists():
        return []

    text = Path(file_path).read_text(encoding="utf-8")
    chunks = [chunk.strip() for chunk in re.split(r"\n\s*\n", text) if chunk.strip()]

    query_words = set(re.findall(r"[a-z0-9]+", query.lower()))
    scored = []

    for chunk in chunks:
        chunk_words = set(re.findall(r"[a-z0-9]+", chunk.lower()))
        overlap = len(query_words & chunk_words)
        if overlap > 0:
            scored.append((overlap, chunk))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [chunk for _, chunk in scored[:top_k]]