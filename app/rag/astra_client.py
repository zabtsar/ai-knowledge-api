
import os
from dotenv import load_dotenv
from astrapy import DataAPIClient

load_dotenv()

ASTRA_DB_APPLICATION_TOKEN = os.getenv("ASTRA_DB_APPLICATION_TOKEN")
ASTRA_DB_API_ENDPOINT = os.getenv("ASTRA_DB_API_ENDPOINT")
ASTRA_DB_KEYSPACE = os.getenv("ASTRA_DB_KEYSPACE")


def get_astra_database():
    """Membuat koneksi ke Astra DB."""

    if not ASTRA_DB_APPLICATION_TOKEN:
        raise ValueError("ASTRA_DB_APPLICATION_TOKEN belum diatur.")

    if not ASTRA_DB_API_ENDPOINT:
        raise ValueError("ASTRA_DB_API_ENDPOINT belum diatur.")

    if not ASTRA_DB_KEYSPACE:
        raise ValueError("ASTRA_DB_KEYSPACE belum diatur.")

    client = DataAPIClient(token=ASTRA_DB_APPLICATION_TOKEN)

    database = client.get_database(
        ASTRA_DB_API_ENDPOINT,
        keyspace=ASTRA_DB_KEYSPACE
    )

    return database
