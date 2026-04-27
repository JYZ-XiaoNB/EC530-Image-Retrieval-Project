from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "demo_assets"
sys.path.insert(0, str(ROOT))

from src.image_retrieval_system.services import build_local_system


def main() -> None:
    before = ASSETS / "before_image_submitted.png"
    after = ASSETS / "after_annotation_stored.png"
    comparison = ASSETS / "before_after_comparison.png"

    upload, query, store, index, broker = build_local_system()

    print("STEP 1: User uploads one image")
    print(f"Uploaded file: {before}")
    print()

    upload.submit_image("img_1042", "images/street_1042.jpg", "video_demo")

    print("STEP 2: Event flow produced by the system")
    for item in broker.published:
        print(f"- {item.event.topic.value}")
    print()

    print("STEP 3: Annotation stored in the document DB service")
    print(json.dumps(store.get("img_1042"), indent=2))
    print()

    print("STEP 4: Embedding indexed by the vector index service")
    print(json.dumps({"indexed_image_ids": sorted(index.vectors)}, indent=2))
    print()

    print("STEP 5: Search result by text topic")
    print(json.dumps(query.search_by_text("street car person", top_k=3), indent=2))
    print()

    print("VISUAL FILES FOR THE VIDEO")
    print(f"Before upload image: {before}")
    print(f"After annotation image: {after}")
    print(f"Side-by-side comparison: {comparison}")


if __name__ == "__main__":
    main()
