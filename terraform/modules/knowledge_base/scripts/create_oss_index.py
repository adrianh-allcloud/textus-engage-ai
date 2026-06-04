#!/usr/bin/env python3
"""Create the vector index Bedrock Knowledge Bases expect in an AOSS collection.

Invoked by Terraform (null_resource local-exec) after the collection and its
data-access policy exist. Idempotent: an already-existing index is a success.

Uses opensearch-py's AWSV4SignerAuth. A hand-rolled SigV4 signature over a bare
HTTP client is rejected by AOSS with an opaque 403 Forbidden (indistinguishable
from an authorization denial), so we rely on the maintained signer instead.

Requires: opensearch-py (and its `requests` extra). Declared in pyproject's dev
dependencies; ensure `uv sync` (or equivalent) has installed it before deploy.

Usage: create_oss_index.py <collection_endpoint> <index_name> <region>
"""

import sys
import time

import boto3
from opensearchpy import AWSV4SignerAuth, OpenSearch, RequestsHttpConnection
from opensearchpy.exceptions import TransportError

INDEX_BODY = {
    "settings": {"index": {"knn": True}},
    "mappings": {
        "properties": {
            "bedrock-knowledge-base-vector": {
                "type": "knn_vector",
                "dimension": 1024,  # Titan Text Embeddings v2
                "method": {
                    "name": "hnsw",
                    "engine": "faiss",
                    "space_type": "l2",
                    "parameters": {"ef_construction": 512, "m": 16},
                },
            },
            "AMAZON_BEDROCK_TEXT_CHUNK": {"type": "text"},
            "AMAZON_BEDROCK_METADATA": {"type": "text", "index": False},
        }
    },
}


def main() -> None:
    endpoint, index, region = sys.argv[1], sys.argv[2], sys.argv[3]
    host = endpoint.replace("https://", "").rstrip("/")
    auth = AWSV4SignerAuth(boto3.Session().get_credentials(), region, "aoss")
    client = OpenSearch(
        hosts=[{"host": host, "port": 443}],
        http_auth=auth,
        use_ssl=True,
        verify_certs=True,
        connection_class=RequestsHttpConnection,
        pool_maxsize=4,
        timeout=30,
    )

    # Data-access-policy propagation can lag collection creation; retry.
    last_err = None
    for attempt in range(12):
        try:
            client.indices.create(index=index, body=INDEX_BODY)
            print(f"index '{index}' created")
            return
        except TransportError as e:
            msg = str(e)
            if "resource_already_exists" in msg:
                print(f"index '{index}' already exists")
                return
            last_err = e
            print(f"attempt {attempt}: {getattr(e, 'status_code', '?')} {msg[:200]}")
            time.sleep(15)

    sys.exit(f"failed to create index '{index}' after retries: {last_err}")


if __name__ == "__main__":
    main()
