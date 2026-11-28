from __future__ import annotations
from dataclasses import dataclass, asdict
from datetime import datetime

@dataclass(frozen=True)
class TextItem:
    source: str
    title: str
    body: str
    published_at: datetime
    url: str = ""
    engagement: float = 0.0

    def text(self) -> str:
        return " ".join(part.strip() for part in (self.title, self.body) if part and part.strip())

    def to_dict(self) -> dict:
        row = asdict(self)
        row["published_at"] = self.published_at.isoformat()
        return row
