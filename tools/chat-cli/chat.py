#!/usr/bin/env python3
"""Real-time CLI chat with the deployed lead-qualification agent.

Each turn POSTs a signed TextUs inbound webhook (reusing tools/webhook_sim) and
captures the agent's reply off the messages DynamoDB Stream. Continues the
conversation history for the chat phone; --fresh purges it first.

WARNING: every turn sends a REAL SMS to the chat phone via dispatch-messages.

Examples:
  python tools/chat-cli/chat.py --phone +1XXXXXXXXXX
  python tools/chat-cli/chat.py --phone +1XXXXXXXXXX --fresh
"""

import argparse
import os
import queue
import sys
import time
from pathlib import Path

import boto3
from boto3.dynamodb.conditions import Key
from rich import box
from rich.align import Align
from rich.console import Console
from rich.panel import Panel
from rich.text import Text

REPO_ROOT = Path(__file__).resolve().parents[2]  # tools/chat-cli/ → repo root
sys.path.insert(0, str(REPO_ROOT / "tools" / "webhook_sim"))
import sim_common as C  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from stream_reader import MessageStreamReader  # noqa: E402

DEFAULT_TABLE = "textus-lead-qual-messages"
SESSIONS_TABLE = "textus-lead-qual-sessions"
HISTORY_INDEX = "lead-timestamp-index"

console = Console()


def parse_command(line: str):
    """Map a raw input line to (kind, arg). kind in {turn,noop,fresh,history,help,quit}."""
    s = line.strip()
    if not s:
        return ("noop", "")
    if not s.startswith("/"):
        return ("turn", s)
    cmd, _, rest = s[1:].partition(" ")
    cmd = cmd.lower()
    if cmd in ("quit", "exit", "q"):
        return ("quit", "")
    if cmd == "fresh":
        return ("fresh", "")
    if cmd == "history":
        return ("history", rest.strip())
    return ("help", "")


def _table(region, name=DEFAULT_TABLE):
    return boto3.resource("dynamodb", region_name=region).Table(name)


def load_history(region, table, lead_id, limit):
    resp = _table(region, table).query(
        IndexName=HISTORY_INDEX,
        KeyConditionExpression=Key("lead_id").eq(lead_id),
        ScanIndexForward=False, Limit=limit,
    )
    return list(reversed(resp.get("Items", [])))


def purge(region, table, lead_id):
    tbl = _table(region, table)
    items = tbl.query(
        IndexName=HISTORY_INDEX,
        KeyConditionExpression=Key("lead_id").eq(lead_id),
    ).get("Items", [])
    with tbl.batch_writer() as bw:
        for it in items:
            bw.delete_item(Key={"lead_id": it["lead_id"], "message_id": it["message_id"]})
    slug = next((it["conversation_slug"] for it in items if it.get("conversation_slug")), None)
    if slug:
        _table(region, SESSIONS_TABLE).delete_item(Key={"session_id": slug})
    return len(items)


def _bubble(body, *, title, title_align, border, subtitle=None):
    """A rounded chat bubble sized to its content (so multi-line stays grouped)."""
    return Panel(
        Text(body or "", style="white"),
        title=title, title_align=title_align,
        subtitle=subtitle, subtitle_align="right",
        border_style=border, box=box.ROUNDED, expand=False, padding=(0, 1),
    )


def _erase_input(typed, prompt_width=2):
    """Erase the terminal's echo of the just-entered line(s) so we can replace it
    with a rendered bubble. No-op when not attached to a real terminal."""
    if not console.is_terminal:
        return
    width = console.width or 80
    rows = max(1, -(-(prompt_width + len(typed)) // width))  # ceil division
    console.file.write("\r" + "\x1b[1A\x1b[2K" * rows)
    console.file.flush()


def show_inbound(body):
    # Your messages: right-aligned cyan bubble.
    console.print(Align.right(_bubble(body, title="you", title_align="right", border="cyan")))


def show_agent(body, ts):
    # Agent messages: left-aligned magenta bubble with a time subtitle.
    when = ts[11:16] if ts else None
    console.print(_bubble(body, title="🤖", title_align="left", border="magenta", subtitle=when))


def render_history(region, table, lead_id, limit):
    for it in load_history(region, table, lead_id, limit):
        d = it.get("direction")
        if d == "inbound":
            show_inbound(it.get("body", ""))
        elif d == "outbound":
            show_agent(it.get("body", ""), it.get("timestamp", ""))


def wait_for_reply(reader, seen, timeout=90.0):
    deadline = time.monotonic() + timeout
    ev = None
    with console.status("[dim]agent is thinking…[/]", spinner="dots"):
        while time.monotonic() < deadline:
            try:
                e = reader.events.get(timeout=0.5)
            except queue.Empty:
                continue
            if e.is_new and e.message_id not in seen:
                seen[e.message_id] = True
                ev = e
                break
    if ev:
        show_agent(ev.body, ev.timestamp)
        # Drain any further replies already queued for this turn (multi-part).
        while True:
            try:
                extra = reader.events.get_nowait()
            except queue.Empty:
                break
            if extra.is_new and extra.message_id not in seen:
                seen[extra.message_id] = True
                show_agent(extra.body, extra.timestamp)
    else:
        console.print("[dim]…still processing (no reply yet). Keep typing or /quit.[/]")


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--phone", default=os.environ.get("SIM_PHONE", ""),
                   help="E.164 chat phone / lead_id (defaults to $SIM_PHONE)")
    p.add_argument("--region", default=C.DEFAULT_REGION)
    p.add_argument("--table", default=DEFAULT_TABLE)
    p.add_argument("--history", type=int, default=10, help="history rows to show on launch")
    p.add_argument("--fresh", action="store_true", help="purge this phone's history first")
    args = p.parse_args()

    if not args.phone.startswith("+"):
        p.error("--phone (or SIM_PHONE) must be E.164 (start with +)")

    console.print(Panel.fit(f"[bold]Lead-Qual Chat[/]  ·  {args.phone}",
                            border_style="magenta"))

    if args.fresh:
        if console.input(f"[bold red]Purge all history for {args.phone}? [y/N] [/]").strip().lower() == "y":
            n = purge(args.region, args.table, args.phone)
            console.print(f"[dim]purged {n} messages[/]")
    else:
        render_history(args.region, args.table, args.phone, args.history)

    reader = MessageStreamReader(args.table, args.phone, args.region)
    try:
        reader.start()
    except Exception as e:
        console.print(f"[red]stream error: {e}[/]")
        return 1

    secret = C.fetch_secret("textus_webhook_secret", C.DEFAULT_SECRET_NAME, args.region)
    console.print("[dim]/help · /fresh · /history [N] · /quit[/]")
    seen = {}
    try:
        while True:
            try:
                line = console.input("[dim]›[/] ")
            except EOFError:
                break
            kind, arg = parse_command(line)
            if kind == "noop":
                continue
            if kind == "quit":
                break
            if kind == "help":
                console.print("[dim]type a message to chat · /fresh purge · "
                              "/history [N] · /quit[/]")
                continue
            if kind == "fresh":
                if console.input("[bold red]purge history? [y/N] [/]").strip().lower() == "y":
                    n = purge(args.region, args.table, args.phone)
                    console.print(f"[dim]purged {n} messages[/]")
                continue
            if kind == "history":
                render_history(args.region, args.table, args.phone,
                               int(arg) if arg.isdigit() else args.history)
                continue
            # chat turn — clear the raw typed echo, then show it as a right bubble.
            _erase_input(line)
            show_inbound(arg)
            body = C.build_textus_body(args.phone, arg)
            rc = C.send_webhook(
                label="TEXTUS", url=f"{C.DEFAULT_BASE_URL}/webhooks/textus",
                header="X-TextUs-Signature", body=body, secret=secret,
                signer=C.sign_hex, marker="", dry_run=False, quiet=True,
            )
            if rc != 0:
                console.print("[red]send rejected (not HTTP 200) — check secret/signature[/]")
                continue
            wait_for_reply(reader, seen)
    except KeyboardInterrupt:
        pass
    finally:
        reader.stop()
    console.print("[dim]bye 👋[/]")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
