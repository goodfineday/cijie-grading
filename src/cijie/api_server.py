"""词阶 CiJie 本地 HTTP API（v1.56，纯标准库）。

用途：把 CiJie 的查询、批量分级、学段词表画像与匿名作答采集做成一个零依赖的本地服务，
方便“闪念单词”等宿主程序或老师本地工具直接接入。默认只监听 ``127.0.0.1``，不面向公网；
如需公网部署，请自行加反向代理、鉴权、限流与 HTTPS。

端点：
- ``GET  /health``
- ``GET  /v1/presets``
- ``GET  /v1/word/<word>``
- ``POST /v1/grade``
- ``POST /v1/analyze``
- ``POST /v1/profile-text``
- ``POST /v1/responses``
- ``GET  /v1/responses/summary``
- ``POST /v1/cat/session``（v1.73 自适应测评原型，模拟参数）
- ``POST /v1/cat/answer``
- ``GET  /v1/cat/session/<id>``
"""

from __future__ import annotations

import csv
import json
import os
import re
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Tuple
from urllib.parse import parse_qs, unquote, urlparse

from . import __algorithm_version__, __version__
from .cat_runtime_v173 import session_status as cat_session_status
from .cat_runtime_v173 import start_session as cat_start_session
from .cat_runtime_v173 import submit_answer as cat_submit_answer
from .pilot import TEMPLATE_HEADER
from .sdk import analyze_text, analyze_wordlist, batch_grade, list_presets, lookup_word

MAX_BODY_BYTES = 2 * 1024 * 1024
MAX_WORDS_PER_REQUEST = 2000
MAX_RECORDS_PER_REQUEST = 2000
_PID_RE = re.compile(r"^[A-Za-z0-9_-]{3,64}$")
_ITEM_RE = re.compile(r"^[a-z][a-z' -]{0,60}$")
_GROUP_RE = re.compile(r"^[A-Za-z0-9_-]{1,32}$")
_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_PHONE_RE = re.compile(r"^\+?\d{11,}$")
_ALLOWED_RESPONSE_FIELDS = {"participant_id", "item_id", "correct", "group", "grade"}


def _to_correct(value: Any) -> Optional[int]:
    if isinstance(value, bool):
        return int(value)
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return int(value) if value in (0, 1, 0.0, 1.0) else None
    s = str(value).strip().lower()
    if s in ("1", "1.0", "true", "yes"):
        return 1
    if s in ("0", "0.0", "false", "no"):
        return 0
    return None


def _looks_like_pii(value: str) -> bool:
    return bool(_EMAIL_RE.match(value) or _PHONE_RE.match(value))


class ResponseStore:
    """本地匿名作答日志（CSV）。只接受最小字段，拒绝疑似 PII，按 (participant_id,item_id) 去重。"""

    def __init__(self, data_dir: Path | str):
        self.dir = Path(data_dir)
        self.path = self.dir / "responses.csv"
        self._lock = threading.Lock()
        self._keys: Optional[set] = None

    def _load_keys(self) -> set:
        if self._keys is not None:
            return self._keys
        keys: set = set()
        if self.path.exists():
            with self.path.open("r", encoding="utf-8-sig", newline="") as fh:
                for row in csv.DictReader(fh):
                    keys.add((str(row.get("participant_id", "")), str(row.get("item_id", ""))))
        self._keys = keys
        return keys

    def _validate(self, rec: Any, index: int) -> Tuple[Optional[Dict[str, str]], Optional[str]]:
        if not isinstance(rec, Mapping):
            return None, "record must be an object"
        extra = set(rec.keys()) - _ALLOWED_RESPONSE_FIELDS
        if extra:
            return None, f"unexpected fields: {sorted(extra)}"
        pid = str(rec.get("participant_id", "")).strip()
        if not _PID_RE.match(pid) or _looks_like_pii(pid):
            return None, "participant_id must be an opaque 3-64 char id and not phone/email"
        item = str(rec.get("item_id", "")).strip().lower()
        if not _ITEM_RE.match(item):
            return None, "item_id must be a lowercase English word/phrase"
        if lookup_word(item, include_content=False) is None:
            return None, f"item_id not in lexicon: {item}"
        correct = _to_correct(rec.get("correct"))
        if correct is None:
            return None, "correct must be 0 or 1"
        out = {"participant_id": pid, "item_id": item, "correct": str(correct), "group": "", "grade": ""}
        for field in ("group", "grade"):
            val = str(rec.get(field, "") or "").strip()
            if val and (not _GROUP_RE.match(val) or _looks_like_pii(val)):
                return None, f"{field} must be a coarse code (1-32 chars, no PII)"
            out[field] = val
        return out, None

    def append(self, records: List[Any]) -> Dict[str, Any]:
        if len(records) > MAX_RECORDS_PER_REQUEST:
            raise ValueError(f"too many records: max {MAX_RECORDS_PER_REQUEST}")
        rejected: List[Dict[str, Any]] = []
        accepted: List[Dict[str, str]] = []
        duplicates = 0
        with self._lock:
            keys = self._load_keys()
            for i, rec in enumerate(records):
                clean, err = self._validate(rec, i)
                if err:
                    rejected.append({"index": i, "reason": err})
                    continue
                assert clean is not None
                key = (clean["participant_id"], clean["item_id"])
                if key in keys:
                    duplicates += 1
                    continue
                keys.add(key)
                accepted.append(clean)
            if accepted:
                self.dir.mkdir(parents=True, exist_ok=True)
                new_file = not self.path.exists() or self.path.stat().st_size == 0
                with self.path.open("a", encoding="utf-8", newline="") as fh:
                    w = csv.DictWriter(fh, fieldnames=TEMPLATE_HEADER)
                    if new_file:
                        w.writeheader()
                    for row in accepted:
                        w.writerow(row)
        return {
            "accepted": len(accepted),
            "duplicates": duplicates,
            "rejected_count": len(rejected),
            "rejected": rejected[:50],
            "total_stored": len(self._load_keys()),
        }

    def summary(self) -> Dict[str, Any]:
        with self._lock:
            if not self.path.exists():
                return {"total_records": 0, "n_participants": 0, "n_items": 0, "correct_rate": None}
            pids, items, correct = set(), set(), 0
            total = 0
            with self.path.open("r", encoding="utf-8-sig", newline="") as fh:
                for row in csv.DictReader(fh):
                    total += 1
                    pids.add(str(row.get("participant_id", "")))
                    items.add(str(row.get("item_id", "")))
                    if str(row.get("correct", "")).strip() in ("1", "1.0"):
                        correct += 1
            return {
                "total_records": total,
                "n_participants": len(pids),
                "n_items": len(items),
                "correct_rate": round(correct / total, 4) if total else None,
            }


class CiJieAPIHandler(BaseHTTPRequestHandler):
    server_version = "CiJieAPI/1.56"
    protocol_version = "HTTP/1.1"

    # ----- helpers -----
    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        if os.environ.get("CIJIE_API_LOG"):
            super().log_message(format, *args)

    def _cors(self) -> None:
        origin = getattr(self.server, "cors_origin", "")
        if origin:
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Access-Control-Allow-Headers", "Content-Type")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")

    def _send_json(self, status: int, payload: Mapping[str, Any]) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self._cors()
        self.end_headers()
        self.wfile.write(body)

    def _error(self, status: int, message: str) -> None:
        self._send_json(status, {"ok": False, "error": message})

    def _read_json(self) -> Any:
        raw_len = self.headers.get("Content-Length")
        if raw_len is None:
            raise ValueError("missing Content-Length")
        try:
            length = int(raw_len)
        except ValueError:
            raise ValueError("invalid Content-Length")
        if length < 0 or length > MAX_BODY_BYTES:
            raise ValueError(f"request body too large (max {MAX_BODY_BYTES} bytes)")
        data = self.rfile.read(length)
        if not data:
            raise ValueError("empty request body")
        try:
            return json.loads(data.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise ValueError("invalid JSON body")

    # ----- HTTP methods -----
    def do_OPTIONS(self) -> None:  # noqa: N802
        self.send_response(204)
        self._cors()
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_GET(self) -> None:  # noqa: N802
        try:
            parsed = urlparse(self.path)
            path = parsed.path.rstrip("/") or "/"
            qs = parse_qs(parsed.query)
            if path == "/health":
                self._send_json(200, {
                    "ok": True,
                    "service": "cijie-api",
                    "version": __version__,
                    "algorithm_version": __algorithm_version__,
                    "endpoints": ["/health", "/v1/presets", "/v1/word/<word>", "/v1/grade", "/v1/analyze", "/v1/profile-text", "/v1/responses", "/v1/responses/summary", "/v1/cat/session", "/v1/cat/answer", "/v1/cat/session/<id>"],
                    "note": "Local-first API; do not expose to public internet without auth/rate limiting/reverse proxy.",
                })
                return
            if path == "/v1/presets":
                self._send_json(200, {"ok": True, "presets": list_presets()})
                return
            if path.startswith("/v1/word/"):
                word = unquote(path[len("/v1/word/"):])
                include = str(qs.get("content", ["1"])[0]).lower() not in ("0", "false", "no")
                rec = lookup_word(word, include_content=include)
                if rec is None:
                    self._error(404, f"word not found: {word}")
                else:
                    self._send_json(200, {"ok": True, "word": rec})
                return
            if path == "/v1/responses/summary":
                summary = self.server.store.summary()  # type: ignore[attr-defined]
                self._send_json(200, {"ok": True, "summary": summary})
                return
            if path.startswith("/v1/cat/session/"):
                sid = unquote(path[len("/v1/cat/session/"):]).strip()
                with self.server.cat_lock:  # type: ignore[attr-defined]
                    state = self.server.cat_sessions.get(sid)  # type: ignore[attr-defined]
                if state is None:
                    self._error(404, f"cat session not found: {sid}")
                else:
                    self._send_json(200, {"ok": True, **cat_session_status(state)})
                return
            self._error(404, f"unknown endpoint: {path}")
        except Exception as exc:  # pragma: no cover - defensive
            self._error(500, f"internal error: {type(exc).__name__}")

    def do_POST(self) -> None:  # noqa: N802
        try:
            path = urlparse(self.path).path.rstrip("/") or "/"
            payload = self._read_json()
            if not isinstance(payload, Mapping):
                raise ValueError("JSON body must be an object")
            if path == "/v1/grade":
                words = payload.get("words")
                if not isinstance(words, (list, str)):
                    raise ValueError("words must be a list or string")
                if isinstance(words, list) and len(words) > MAX_WORDS_PER_REQUEST:
                    raise ValueError(f"too many words: max {MAX_WORDS_PER_REQUEST}")
                if not isinstance(words, str) and any(not isinstance(w, str) for w in words):
                    raise ValueError("words list must contain strings")
                preset = payload.get("target_preset") or None
                include = bool(payload.get("include_content", False))
                out = batch_grade(words if isinstance(words, list) else _split_loose(words), include_content=include, target_preset=preset)
                self._send_json(200, {"ok": True, **out})
                return
            if path == "/v1/analyze":
                words = payload.get("words")
                if not isinstance(words, (list, str)):
                    raise ValueError("words must be a list or string")
                if isinstance(words, list) and len(words) > MAX_WORDS_PER_REQUEST:
                    raise ValueError(f"too many words: max {MAX_WORDS_PER_REQUEST}")
                preset = payload.get("target_preset") or None
                days = int(payload.get("days", 7))
                markdown = bool(payload.get("markdown", False))
                out = analyze_wordlist(words, target_preset=preset, days=days, include_content=bool(payload.get("include_content", True)), include_markdown=markdown)
                self._send_json(200, {"ok": True, "report": out})
                return
            if path == "/v1/profile-text":
                text = payload.get("text")
                if not isinstance(text, str):
                    raise ValueError("text must be a string")
                known = payload.get("known_preset") or None
                out = analyze_text(text, known_preset=known, days=int(payload.get("days", 7)))
                self._send_json(200, {"ok": True, "report": out})
                return
            if path == "/v1/responses":
                records = payload.get("records")
                if records is None:
                    records = [payload]
                if not isinstance(records, list):
                    raise ValueError("records must be a list")
                result = self.server.store.append(records)  # type: ignore[attr-defined]
                self._send_json(200, {"ok": True, **result})
                return
            if path == "/v1/cat/session":
                try:
                    max_items = int(payload.get("max_items", 20))
                    min_items = int(payload.get("min_items", 6))
                    se_target = float(payload.get("se_target", 0.32))
                    seed = int(payload.get("seed", 20261273))
                    bank_size = int(payload.get("bank_size", 120))
                except (TypeError, ValueError):
                    raise ValueError("max_items/min_items/seed/bank_size must be integers; se_target must be a number")
                if not (4 <= max_items <= 60) or not (2 <= min_items <= max_items):
                    raise ValueError("require 4 <= max_items <= 60 and 2 <= min_items <= max_items")
                if not (0.1 <= se_target <= 1.5):
                    raise ValueError("se_target must be between 0.1 and 1.5")
                with self.server.cat_lock:  # type: ignore[attr-defined]
                    if len(self.server.cat_sessions) >= 500:  # type: ignore[attr-defined]
                        raise ValueError("too many active CAT sessions; restart the local server")
                    out = cat_start_session(max_items=max_items, min_items=min_items, se_target=se_target, seed=seed, bank_size=bank_size)
                    self.server.cat_sessions[out["state"]["session_id"]] = out["state"]  # type: ignore[attr-defined]
                self._send_json(200, {
                    "ok": True,
                    "session_id": out["state"]["session_id"],
                    "question": out["question"],
                    "summary": out["summary"],
                })
                return
            if path == "/v1/cat/answer":
                sid = str(payload.get("session_id", "")).strip()
                if not sid:
                    raise ValueError("session_id is required")
                if "choice" not in payload:
                    raise ValueError("choice (0-3) is required")
                try:
                    choice = int(payload["choice"])
                except (TypeError, ValueError):
                    raise ValueError("choice must be an integer 0-3")
                with self.server.cat_lock:  # type: ignore[attr-defined]
                    state = self.server.cat_sessions.get(sid)  # type: ignore[attr-defined]
                    if state is None:
                        raise ValueError(f"cat session not found: {sid}")
                    item_id = payload.get("item_id") or state.get("current_item_id") or ""
                    out = cat_submit_answer(state, str(item_id), choice)
                    self.server.cat_sessions[sid] = out["state"]  # type: ignore[attr-defined]
                self._send_json(200, {
                    "ok": True,
                    "session_id": sid,
                    "feedback": out["feedback"],
                    "question": out["question"],
                    "summary": out["summary"],
                    **({"result": out["result"]} if "result" in out else {}),
                })
                return
            self._error(404, f"unknown endpoint: {path}")
        except ValueError as exc:
            self._error(400, str(exc))
        except Exception as exc:  # pragma: no cover - defensive
            self._error(500, f"internal error: {type(exc).__name__}")


def _split_loose(text: str) -> List[str]:
    return [w.strip() for w in re.split(r"[,\n\r;，、\t ]+", text or "") if w.strip()]


def create_server(host: str = "127.0.0.1", port: int = 8787, data_dir: Path | str = "var/pilot", cors_origin: str = "") -> ThreadingHTTPServer:
    """创建本地 API 服务（默认仅绑定 127.0.0.1）。返回的 server 可用于 ``serve_forever`` 或测试。"""
    server = ThreadingHTTPServer((host, int(port)), CiJieAPIHandler)
    server.store = ResponseStore(data_dir)  # type: ignore[attr-defined]
    server.cat_sessions = {}  # type: ignore[attr-defined]
    server.cat_lock = threading.Lock()  # type: ignore[attr-defined]
    server.cors_origin = cors_origin  # type: ignore[attr-defined]
    return server


__all__ = ["ResponseStore", "CiJieAPIHandler", "create_server", "MAX_BODY_BYTES", "MAX_WORDS_PER_REQUEST"]