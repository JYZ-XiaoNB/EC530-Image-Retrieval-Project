from __future__ import annotations

from .services import build_local_system


def main() -> None:
    upload, query, store, index, _broker = build_local_system()

    upload.submit_image("img_1042", "images/street_1042.jpg", "camera_A")
    upload.submit_image("img_1043", "images/cat_costume_1043.jpg", "camera_B")
    upload.submit_image("img_1044", "images/hospital_1044.jpg", "camera_C")

    print("Stored annotations:")
    for document in store.all():
        print(document)

    print("\nIndexed vectors:", sorted(index.vectors))
    print("\nText query results:")
    print(query.search_by_text("street car person", top_k=3))
    print("\nImage query results:")
    print(query.search_by_image("img_1042", top_k=3))


if __name__ == "__main__":
    main()
