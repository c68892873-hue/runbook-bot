"""Parse Markdown runbooks into sections and rank them for a query (BM25)."""

from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

WORD = re.compile(r"[a-z0-9][a-z0-9\-_.]*")
STOP = {"the", "a", "an", "and", "or", "to", "of", "in", "on", "for", "is", "it", "if", "with", "be", "at", "by", "this", "that", "from", "as", "are", "then"}


def tokens(text: str) -> list[str]:
    return [w.strip(".-_") for w in WORD.findall(text.lower()) if w not in STOP and len(w) > 1]


@dataclass
class Section:
    path: str
    title: str
    heading: str
    body: str

    @property
    def text(self) -> str:
        return f"{self.title} {self.heading} {self.body}"


def parse_runbook(path: Path) -> list[Section]:
    raw = path.read_text()
    title = path.stem.replace("-", " ")
    sections: list[Section] = []
    heading, buf = "", []
    for line in raw.splitlines():
        if line.startswith("# "):
            title = line[2:].strip()
        elif line.startswith("## "):
            if "\n".join(buf).strip():
                sections.append(Section(str(path), title, heading, "\n".join(buf).strip()))
            heading, buf = line[3:].strip(), []
        else:
            buf.append(line)
    if buf and "\n".join(buf).strip():
        sections.append(Section(str(path), title, heading, "\n".join(buf).strip()))
    return sections


class Index:
    def __init__(self, sections: list[Section], k1: float = 1.4, b: float = 0.75):
        self.sections = sections
        self.k1, self.b = k1, b
        self.tf = [Counter(tokens(s.text)) for s in sections]
        self.lengths = [sum(c.values()) for c in self.tf]
        self.avg = (sum(self.lengths) / len(self.lengths)) if sections else 0.0
        df: Counter[str] = Counter()
        for c in self.tf:
            df.update(c.keys())
        n = len(sections)
        self.idf = {t: math.log(1 + (n - d + 0.5) / (d + 0.5)) for t, d in df.items()}

    @classmethod
    def from_dir(cls, root: Path) -> "Index":
        sections: list[Section] = []
        for p in sorted(Path(root).rglob("*.md")):
            sections.extend(parse_runbook(p))
        return cls(sections)

    def search(self, query: str, limit: int = 3) -> list[tuple[float, Section]]:
        q = tokens(query)
        scored = []
        for i, s in enumerate(self.sections):
            score = 0.0
            for t in q:
                f = self.tf[i].get(t, 0)
                if not f:
                    continue
                norm = f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * self.lengths[i] / (self.avg or 1)))
                score += self.idf.get(t, 0.0) * norm
            # Title and heading hits matter more than body hits.
            score *= 1 + 0.5 * sum(t in tokens(s.title + " " + s.heading) for t in q)
            if score > 0:
                scored.append((score, s))
        scored.sort(key=lambda x: -x[0])
        return scored[:limit]
