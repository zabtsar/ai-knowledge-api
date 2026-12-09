
from app.rag.astra_client import get_astra_database


def create_collection():
    database = get_astra_database()

    collection_name = "penelitian_db"

    existing_collections = database.list_collection_names()

    if collection_name in existing_collections:
        print(f"Collection '{collection_name}' sudah tersedia.")
    else:
        database.create_collection(
            collection_name,
            definition={
                "vector": {
                    "dimension": 768,
                    "metric": "cosine"
                }
            }
        )
        print(f"Collection '{collection_name}' berhasil dibuat!")

    print("Daftar collections:", database.list_collection_names())


if __name__ == "__main__":
    create_collection()
