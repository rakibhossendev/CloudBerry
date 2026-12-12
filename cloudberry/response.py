
from dataclasses import dataclass, field
import json

@dataclass
class Response:
    body: bytes = b""
    status_code: int = 200
    headers: dict[str, str] = field(default_factory=dict)

    @classmethod
    def text(cls, content, status_code=200):
        return cls(
            body=content.encode("utf-8"),
            status_code=status_code,
            headers={
                "Content-Type": "text/plain; charset=utf-8"
            }
        )

    @classmethod
    def html(cls, content, status_code=200):
        response = cls.text(content, status_code)
        response.headers["Content-Type"] = ("text/html; charset=utf-8")
        return response

    @classmethod
    def json(cls, data, status_code=200):
        body = json.dumps(data,ensure_ascii=False).encode("utf-8")

        return cls(
            body=body,
            status_code=status_code,
            headers={
                "Content-Type": "application/json; charset=utf-8"
            }
        )

    @classmethod
    def from_result(cls, result):
        if isinstance(result, cls):
            return result
        if isinstance(result, (dict, list)):
            return cls.json(result)
        if isinstance(result, bytes):
            return cls(
                body=result,
                headers={
                    "Content-Type": "application/octet-stream"
                }
            )

        if isinstance(result, str):
            return cls.text(result)
        if result is None:
            return cls(status_code=204)

        raise TypeError(
            f"Unsupported response: {type(result).__name__}"
        )
