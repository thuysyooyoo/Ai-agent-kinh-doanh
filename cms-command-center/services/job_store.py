"""Thread-safe job store, dry-run confirmation tokens, and CMS write lock."""

from __future__ import annotations

import json
import secrets
import threading
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

VN_TZ = timezone(timedelta(hours=7))
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
JOBS_FILE = DATA_DIR / "jobs_log.json"

_LOCK = threading.Lock()
_CMS_WRITE_LOCK = threading.Lock()
_ACTIVE_WRITE_JOB: Optional[str] = None
_DRY_RUN_TOKENS: Dict[str, Dict[str, Any]] = {}
MAX_JOBS = 200
TOKEN_TTL_SECONDS = 1800  # 30 minutes


def now_vn_iso() -> str:
    return datetime.now(VN_TZ).strftime("%Y-%m-%d %H:%M:%S")


def _load_jobs_unlocked() -> List[Dict[str, Any]]:
    if not JOBS_FILE.exists():
        return []
    try:
        data = json.loads(JOBS_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except Exception:
        return []


def _save_jobs_unlocked(jobs: List[Dict[str, Any]]) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    trimmed = jobs[:MAX_JOBS]
    tmp = JOBS_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(trimmed, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(JOBS_FILE)


def create_job(
    action_id: str,
    title: str,
    mode: str = "READ",  # READ | DRY_RUN | WRITE
    engine: str = "direct",  # direct | agentapi | schtasks
    params: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    job = {
        "job_id": uuid.uuid4().hex[:10],
        "action_id": action_id,
        "title": title,
        "mode": mode,
        "engine": engine,
        "params": params or {},
        "status": "RUNNING",
        "created_at": now_vn_iso(),
        "updated_at": now_vn_iso(),
        "finished_at": "",
        "summary": "",
        "result": None,
        "files": [],
        "conversation_id": "",
        "error": "",
    }
    with _LOCK:
        jobs = _load_jobs_unlocked()
        jobs.insert(0, job)
        _save_jobs_unlocked(jobs)
    return job


def update_job(job_id: str, **fields: Any) -> Optional[Dict[str, Any]]:
    with _LOCK:
        jobs = _load_jobs_unlocked()
        updated = None
        for item in jobs:
            if item.get("job_id") == job_id:
                item.update(fields)
                item["updated_at"] = now_vn_iso()
                if fields.get("status") in ("DONE", "ERROR") and not item.get("finished_at"):
                    item["finished_at"] = now_vn_iso()
                updated = dict(item)
                break
        if updated is not None:
            _save_jobs_unlocked(jobs)
        return updated


def get_job(job_id: str) -> Optional[Dict[str, Any]]:
    with _LOCK:
        for item in _load_jobs_unlocked():
            if item.get("job_id") == job_id:
                return dict(item)
    return None


def list_jobs(mode_filter: str = "all", limit: int = 80) -> List[Dict[str, Any]]:
    with _LOCK:
        jobs = _load_jobs_unlocked()
    if mode_filter == "write_only":
        jobs = [j for j in jobs if j.get("mode") == "WRITE"]
    elif mode_filter == "read_only":
        jobs = [j for j in jobs if j.get("mode") in ("READ", "DRY_RUN")]
    return jobs[: max(1, min(limit, MAX_JOBS))]


def issue_confirm_token(action_id: str, params: Dict[str, Any], summary: str = "") -> str:
    """Issue a one-time short-lived token after a successful dry-run preview."""
    token = secrets.token_urlsafe(18)
    now_ts = datetime.now(VN_TZ).timestamp()
    with _LOCK:
        # Clean expired tokens
        expired = [k for k, v in _DRY_RUN_TOKENS.items() if now_ts - v["created_ts"] > TOKEN_TTL_SECONDS]
        for k in expired:
            _DRY_RUN_TOKENS.pop(k, None)
        _DRY_RUN_TOKENS[token] = {
            "action_id": action_id,
            "params": params,
            "summary": summary,
            "created_ts": now_ts,
        }
    return token


def consume_confirm_token(token: str, action_id: str) -> Optional[Dict[str, Any]]:
    """Validate and consume a dry-run confirmation token."""
    if not token or not isinstance(token, str):
        return None
    now_ts = datetime.now(VN_TZ).timestamp()
    with _LOCK:
        entry = _DRY_RUN_TOKENS.get(token)
        if not entry:
            return None
        if entry["action_id"] != action_id:
            return None
        if now_ts - entry["created_ts"] > TOKEN_TTL_SECONDS:
            _DRY_RUN_TOKENS.pop(token, None)
            return None
        return _DRY_RUN_TOKENS.pop(token)


def acquire_cms_write_lock(job_id: str) -> bool:
    """Prevent concurrent CMS write operations."""
    global _ACTIVE_WRITE_JOB
    if not _CMS_WRITE_LOCK.acquire(blocking=False):
        return False
    _ACTIVE_WRITE_JOB = job_id
    return True


def release_cms_write_lock(job_id: str) -> None:
    global _ACTIVE_WRITE_JOB
    if _ACTIVE_WRITE_JOB == job_id:
        _ACTIVE_WRITE_JOB = None
    try:
        _CMS_WRITE_LOCK.release()
    except RuntimeError:
        pass


def get_active_write_job() -> Optional[str]:
    return _ACTIVE_WRITE_JOB
