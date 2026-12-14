from dataclasses import dataclass, field
from urllib.parse import parse_qs, urlsplit


@dataclass
class Request:
    method: str
    target: str
    headers: object
    body: bytes = b""

    path_params: dict = field(default_factory=dict, init=False)

    def __post_init__(self):
        parsed = urlsplit(self.target)

        self.path = parsed.path or "/"
        self.query_string = parsed.query
        self.query_params = parse_qs(parsed.query,keep_blank_values=True)

    @property
    def text(self):
        return self.body.decode("utf-8", errors="replace")

    def json(self):
        import json
        return json.loads(self.body.decode("utf-8"))

    def query(self, name: str, default=None):
        values = self.query_params.get(name)
        return values[0] if values else default
