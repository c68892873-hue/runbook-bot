"""runbook-bot: find the right runbook section for an alert, from the terminal or a Slack slash command."""

from __future__ import annotations

import argparse
import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs

from .index import Index, Section


def snippet(s: Section, width: int = 280) -> str:
    body = " ".join(s.body.split())
    return body if len(body) <= width else body[: width - 1].rsplit(" ", 1)[0] + "…"


def format_hits(hits: list[tuple[float, Section]]) -> str:
    if not hits:
        return "No runbook matched. Try fewer, more specific words (service name, error)."
    out = []
    for score, s in hits:
        where = f"{s.title} › {s.heading}" if s.heading else s.title
        out.append(f"*{where}*  ({s.path}, score {score:.1f})\n{snippet(s)}")
    return "\n\n".join(out)


def make_handler(index: Index):
    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            length = int(self.headers.get("Content-Length", 0))
            form = parse_qs(self.rfile.read(length).decode())
            text = (form.get("text") or [""])[0]
            body = json.dumps({"response_type": "ephemeral", "text": format_hits(index.search(text))}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, fmt, *args):
            sys.stderr.write("runbook-bot: " + fmt % args + "\n")

    return Handler


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="runbook-bot", description=__doc__)
    p.add_argument("--runbooks", type=Path, default=Path("runbooks"))
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search", help="search from the terminal")
    s.add_argument("query", nargs="+")
    s.add_argument("-n", type=int, default=3)
    v = sub.add_parser("serve", help="answer a Slack slash command")
    v.add_argument("--port", type=int, default=8787)
    args = p.parse_args(argv)

    if not args.runbooks.is_dir():
        print(f"runbook-bot: {args.runbooks}: not a directory", file=sys.stderr)
        return 2
    index = Index.from_dir(args.runbooks)

    if args.cmd == "search":
        print(format_hits(index.search(" ".join(args.query), args.n)))
        return 0
    print(f"runbook-bot: {len(index.sections)} sections, listening on :{args.port}", file=sys.stderr)
    HTTPServer(("127.0.0.1", args.port), make_handler(index)).serve_forever()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
