import os
from datetime import datetime, timedelta, timezone
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

import certifi
from bson import ObjectId
from pymongo import MongoClient


def with_connection_caps(uri: str, max_pool_size: int = 2, max_idle_ms: int = 30000) -> str:
    parts = urlsplit(uri)
    params = dict(parse_qsl(parts.query, keep_blank_values=True))
    params["maxPoolSize"] = str(max_pool_size)
    params["maxIdleTimeMS"] = str(max_idle_ms)
    return urlunsplit((parts.scheme, parts.netloc, parts.path, urlencode(params), parts.fragment))


def build_five_records() -> list[dict]:
    base_time = datetime.now(timezone.utc)
    templates = [
        {
            "product": "Cisco Duo",
            "action": "token_issued",
            "severity": "low",
            "status": "closed",
            "source_ip": "203.0.113.77",
            "user": "kavya.reddy",
            "host": "vpn-edge-02",
            "message": "Device health check passed and session token issued",
        },
        {
            "product": "Okta",
            "action": "auth_login",
            "severity": "medium",
            "status": "open",
            "source_ip": "198.51.100.24",
            "user": "arjun.mehta",
            "host": "idp-gw-01",
            "message": "Multiple MFA prompts observed from new ASN",
        },
        {
            "product": "SentinelOne",
            "action": "privilege_escalation",
            "severity": "high",
            "status": "investigating",
            "source_ip": "10.24.18.92",
            "user": "svc_deploy",
            "host": "app-node-04",
            "message": "Unexpected child process spawned by service account",
        },
        {
            "product": "Microsoft 365 Defender",
            "action": "policy_alert",
            "severity": "critical",
            "status": "open",
            "source_ip": "192.0.2.145",
            "user": "rohan.deshmukh",
            "host": "mail-relay-01",
            "message": "Suspicious inbox forwarding rule created after sign-in",
        },
        {
            "product": "Splunk",
            "action": "auth_login",
            "severity": "medium",
            "status": "resolved",
            "source_ip": "172.16.40.19",
            "user": "ananya.rao",
            "host": "siem-search-02",
            "message": "Successful SSO login after previous failed password attempt",
        },
    ]

    return [
        {
            "_id": ObjectId(),
            "timestamp": base_time + timedelta(seconds=i * 10),
            **tpl,
        }
        for i, tpl in enumerate(templates)
    ]


def main() -> None:
    raw_uri = os.environ.get("MONGO_URI")
    if not raw_uri:
        raise RuntimeError("MONGO_URI environment variable is not set.")

    uri = with_connection_caps(raw_uri, max_pool_size=2, max_idle_ms=30000)
    client = MongoClient(
        uri,
        tls=True,
        tlsCAFile=certifi.where(),
        serverSelectionTimeoutMS=10000,
    )

    try:
        collection = client["SecurityDB"]["logs"]
        docs = build_five_records()
        result = collection.insert_many(docs)
        total_docs = collection.count_documents({})
        print(f"Inserted {len(result.inserted_ids)} records. Total in SecurityDB.logs: {total_docs}")
    finally:
        client.close()


if __name__ == "__main__":
    main()
