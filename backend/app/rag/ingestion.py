"""One-time (or scheduled) ingestion of seed data into the vector store."""
from __future__ import annotations

import json
from pathlib import Path

from app.rag.chunker import load_and_chunk_seed
from app.rag.vector_store import get_vector_store


def main(seed_dir: str = "data/seed", output_dir: str = "data/chunks"):
    print("Loading and chunking seed data (one business object per chunk)...")
    chunks = load_and_chunk_seed(seed_dir)

    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    # Write chunks for auditability
    for chunk in chunks:
        with open(out_path / f"{chunk['id']}.json", "w") as f:
            json.dump(chunk, f, indent=2)

    print(f"Generated {len(chunks)} chunks.")

    store = get_vector_store()
    print(f"Upserting into {type(store).__name__} ...")
    store.upsert(chunks)
    print("Ingestion complete.")


if __name__ == "__main__":
    main()
