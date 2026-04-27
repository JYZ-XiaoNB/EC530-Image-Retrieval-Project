from __future__ import annotations

import argparse
import json

from .services import build_local_system


def main() -> None:
    parser = argparse.ArgumentParser(description="Event-driven image retrieval CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    upload_parser = subparsers.add_parser("upload")
    upload_parser.add_argument("path")
    upload_parser.add_argument("--image-id", required=True)
    upload_parser.add_argument("--source", default="cli")

    text_parser = subparsers.add_parser("search-text")
    text_parser.add_argument("text")
    text_parser.add_argument("--top-k", type=int, default=5)

    image_parser = subparsers.add_parser("search-image")
    image_parser.add_argument("image_id")
    image_parser.add_argument("--top-k", type=int, default=5)

    args = parser.parse_args()
    upload, query, store, _index, _broker = build_local_system()

    # Seed sample data because this CLI uses an in-memory demo system.
    upload.submit_image("img_1042", "images/street_1042.jpg", "camera_A")
    upload.submit_image("img_1043", "images/cat_costume_1043.jpg", "camera_B")

    if args.command == "upload":
        event = upload.submit_image(args.image_id, args.path, args.source)
        print(json.dumps({"published": event.to_dict(), "stored": store.get(args.image_id)}, indent=2))
    elif args.command == "search-text":
        print(json.dumps(query.search_by_text(args.text, args.top_k), indent=2))
    elif args.command == "search-image":
        print(json.dumps(query.search_by_image(args.image_id, args.top_k), indent=2))


if __name__ == "__main__":
    main()
