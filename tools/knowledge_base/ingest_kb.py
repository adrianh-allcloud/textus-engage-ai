#!/usr/bin/env python3
"""Upload the TextUs KB docs to S3 and run a Bedrock ingestion job.

Run after `terraform apply` and whenever docs in docs/textus/rag/ change.

Usage:
  python3 tools/knowledge_base/ingest_kb.py \
      --bucket <kb-bucket-name> \
      --kb-id <knowledge-base-id> \
      --data-source-id <data-source-id> \
      [--docs-dir docs/textus/rag] [--prefix textus-docs/] [--region us-east-1]

The bucket / kb-id / data-source-id come from `terraform output`.
"""

import argparse
import time
from pathlib import Path

import boto3


def upload(bucket: str, docs_dir: Path, prefix: str) -> int:
    s3 = boto3.client("s3")
    count = 0
    for md in sorted(docs_dir.glob("*.md")):
        s3.upload_file(str(md), bucket, f"{prefix}{md.name}")
        count += 1
    print(f"uploaded {count} docs to s3://{bucket}/{prefix}")
    return count


def ingest(kb_id: str, data_source_id: str) -> None:
    agent = boto3.client("bedrock-agent")
    job = agent.start_ingestion_job(knowledgeBaseId=kb_id, dataSourceId=data_source_id)
    job_id = job["ingestionJob"]["ingestionJobId"]
    print(f"started ingestion job {job_id}")
    while True:
        status = agent.get_ingestion_job(
            knowledgeBaseId=kb_id, dataSourceId=data_source_id, ingestionJobId=job_id
        )["ingestionJob"]["status"]
        print(f"  status: {status}")
        if status in ("COMPLETE", "FAILED"):
            break
        time.sleep(10)
    if status == "FAILED":
        raise SystemExit("ingestion job FAILED")
    print("ingestion complete")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--bucket", required=True)
    p.add_argument("--kb-id", required=True)
    p.add_argument("--data-source-id", required=True)
    p.add_argument("--docs-dir", default="docs/textus/rag")
    p.add_argument("--prefix", default="textus-docs/")
    p.add_argument("--region", default=None)
    args = p.parse_args()

    if args.region:
        boto3.setup_default_session(region_name=args.region)

    docs_dir = Path(args.docs_dir)
    if not docs_dir.is_dir():
        raise SystemExit(f"docs dir not found: {docs_dir}")

    upload(args.bucket, docs_dir, args.prefix)
    ingest(args.kb_id, args.data_source_id)


if __name__ == "__main__":
    main()
