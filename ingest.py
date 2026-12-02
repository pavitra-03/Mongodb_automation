import os
import random
from datetime import datetime, timezone
import certifi
from faker import Faker
from pymongo import MongoClient

fake = Faker()
MONGO_URI = os.getenv("MONGO_URI")


def run_mock_ingestion():
    if not MONGO_URI:
        raise ValueError("Error: MONGO_URI environment variable is missing.")

    client = MongoClient(
        MONGO_URI,
        tls=True,
        tlsCAFile=certifi.where(),
    )

    try:
        print("Connecting to MongoDB Atlas...")
        client.admin.command("ping")

        db = client["SecurityDB"]
        collection = db["logs"]

        products = [
            "SentinelOne",
            "Cisco Duo",
            "Okta",
            "Splunk",
            "Microsoft 365 Defender",
        ]
        severities = ["low", "medium", "high", "critical"]
        statuses = ["open", "closed", "resolved", "investigating"]

        run_timestamp = datetime.now(timezone.utc)
        mock_records = [
            {
                "product": random.choice(products),
                "severity": random.choice(severities),
                "status": random.choice(statuses),
                "source_ip": fake.ipv4(),
                "user": fake.user_name(),
                "timestamp": run_timestamp,
            }
            for _ in range(5)
        ]

        print("Ingesting records into SecurityDB.logs...")
        result = collection.insert_many(mock_records)
        print(f"SUCCESS! Ingested {len(result.inserted_ids)} records at {run_timestamp}.")
    finally:
        client.close()


if __name__ == "__main__":
    run_mock_ingestion()
