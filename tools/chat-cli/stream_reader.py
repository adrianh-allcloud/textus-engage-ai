"""Read the messages-table DynamoDB Stream and surface agent reply rows.

`_parse_outbound` is a pure record→event filter (unit-tested). `MessageStreamReader`
(Task 3) handles shard iteration in a background thread and enqueues ReplyEvents.
"""

import queue
import threading
import time
from dataclasses import dataclass

import boto3


@dataclass
class ReplyEvent:
    message_id: str
    body: str
    status: str
    timestamp: str
    is_new: bool  # True for the INSERT that first carries the reply


def _parse_outbound(record: dict, lead_id: str) -> "ReplyEvent | None":
    """Return a ReplyEvent for an outbound message row matching lead_id, else None."""
    event_name = record.get("eventName")
    if event_name not in ("INSERT", "MODIFY"):
        return None
    image = (record.get("dynamodb") or {}).get("NewImage")
    if not image:
        return None
    if image.get("lead_id", {}).get("S") != lead_id:
        return None
    if image.get("direction", {}).get("S") != "outbound":
        return None
    return ReplyEvent(
        message_id=image.get("message_id", {}).get("S", ""),
        body=image.get("body", {}).get("S", ""),
        status=image.get("status", {}).get("S", ""),
        timestamp=image.get("timestamp", {}).get("S", ""),
        is_new=(event_name == "INSERT"),
    )


class MessageStreamReader:
    """Reads a DynamoDB table stream in a background thread and enqueues
    ReplyEvents for outbound rows matching `lead_id`. Uses LATEST iterators, so
    only records created after start() are seen."""

    def __init__(self, table_name, lead_id, region,
                 dynamodb_client=None, streams_client=None, poll_interval=1.0):
        self.table_name = table_name
        self.lead_id = lead_id
        self.region = region
        self._ddb = dynamodb_client or boto3.client("dynamodb", region_name=region)
        self._streams = streams_client or boto3.client("dynamodbstreams", region_name=region)
        self.poll_interval = poll_interval
        self.events = queue.Queue()
        self._stop = threading.Event()
        self._thread = None
        self._stream_arn = None

    def start(self):
        desc = self._ddb.describe_table(TableName=self.table_name)
        self._stream_arn = desc["Table"].get("LatestStreamArn")
        if not self._stream_arn:
            raise RuntimeError(f"No DynamoDB stream enabled on {self.table_name}")
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self):
        self._stop.set()
        if self._thread:
            self._thread.join(timeout=3)

    def _iterators(self):
        desc = self._streams.describe_stream(StreamArn=self._stream_arn)
        iters = {}
        for shard in desc["StreamDescription"]["Shards"]:
            sid = shard["ShardId"]
            iters[sid] = self._streams.get_shard_iterator(
                StreamArn=self._stream_arn, ShardId=sid,
                ShardIteratorType="LATEST",
            )["ShardIterator"]
        return iters

    def _poll_once(self, iters):
        for sid, it in list(iters.items()):
            if it is None:
                continue
            resp = self._streams.get_records(ShardIterator=it, Limit=100)
            for rec in resp.get("Records", []):
                ev = _parse_outbound(rec, self.lead_id)
                if ev:
                    self.events.put(ev)
            iters[sid] = resp.get("NextShardIterator")
        return iters

    def _run(self):
        iters = self._iterators()
        last_refresh = time.monotonic()
        while not self._stop.is_set():
            try:
                iters = self._poll_once(iters)
            except self._streams.exceptions.ExpiredIteratorException:
                iters = self._iterators()
            if time.monotonic() - last_refresh > 60:
                for sid, it in self._iterators().items():
                    iters.setdefault(sid, it)
                last_refresh = time.monotonic()
            self._stop.wait(self.poll_interval)
