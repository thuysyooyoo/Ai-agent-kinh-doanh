"""Bridge to Antigravity: 16 sidecars, conversation_summaries.db (read-only), report collector & SSE fingerprint."""

from __future__ import annotations

import csv
import glob
import hashlib
import io
import json
import os
import re
import sqlite3
import subprocess
import threading
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional
from urllib.parse import unquote

VN_TZ = timezone(timedelta(hours=7))

SIDECARS_DIR = Path(r"C:\Users\thuyn\.gemini\config\sidecars")
PROJECTS_DIR = Path(r"C:\Users\thuyn\.gemini\config\projects")
CONV_DB_PATH = Path(r"C:\Users\thuyn\.gemini\antigravity\conversation_summaries.db")
CONV_DB_WAL_PATH = Path(r"C:\Users\thuyn\.gemini\antigravity\conversation_summaries.db-wal")
BRAIN_DIR = Path(r"C:\Users\thuyn\.gemini\antigravity\brain")
AGENTAPI_BAT = Path(r"C:\Users\thuyn\.gemini\antigravity\bin\agentapi.BAT")
JOBS_FILE_PATH = Path(__file__).resolve().parent.parent / "data" / "jobs_log.json"

DOWNLOADS_DIR = Path.home() / "Downloads"

REPORT_EXTS = {".xlsx", ".xls", ".csv", ".docx", ".pdf", ".pptx", ".md"}
FILE_PATH_RE = re.compile(
    r'(?:file:///|[A-Za-z]:[/\\])[^\s\)"\'<>`\]|]+?\.(?:xlsx|xls|csv|docx|pdf|pptx|md)',
    re.I,
)

EXCLUDED_PATH_PARTS = (
    "\\workflows\\",
    "\\skills\\",
    "\\knowledge\\",
    "\\scripts\\",
    "\\agents\\",
    "\\.gemini\\",
    "\\node_modules\\",
    "\\__pycache__\\",
)
EXCLUDED_FILENAMES = {"gemini.md", "readme.md", "skill.md", "banned_words.md", "agents.md", "claude.md", "daily_notes.md"}

DOWNLOADS_REPORT_PREFIXES = (
    "don_shop_phat_hang",
    "bang_xep_hang",
    "ketqua_nang_vip",
    "dryrun_nang_vip",
    "ds_kh_",
    "tong_hop_",
    "dskhach_",
    "dsdoanhthu",
    "dsloinhuan",
    "dstheodoi",
)

# Registry mapping stable file_id -> resolved Path on disk (protected by lock)
_REPORT_REGISTRY_LOCK = threading.Lock()
_REPORT_FILE_REGISTRY: Dict[str, Path] = {}

GROUP_RULES = {
    "eureka-cms-kho-hang-tuan": ("cms_business", "CMS & Kinh doanh"),
    "weekly-outlook-leads-scan": ("cms_business", "CMS & Kinh doanh"),
    "daily-notes-reminder": ("ops_reminders", "Nhắc việc & Vận hành"),
    "idea-n": ("ops_reminders", "Nhắc việc & Vận hành"),
    "cleanup": ("ops_reminders", "Nhắc việc & Vận hành"),
    "review-project": ("ops_reminders", "Nhắc việc & Vận hành"),
}

CRON_HUMAN_HINTS = {
    "CRON_TZ=Asia/Ho_Chi_Minh 0 9 * * 1": "Thứ 2 hàng tuần · 09:00",
    "CRON_TZ=Asia/Ho_Chi_Minh 0 8 * * 1": "Thứ 2 hàng tuần · 08:00",
    "CRON_TZ=Asia/Ho_Chi_Minh 30 17 * * *": "Hàng ngày · 17:30",
    "CRON_TZ=Asia/Ho_Chi_Minh 0 16 * * *": "Hàng ngày · 16:00",
    "CRON_TZ=Asia/Saigon 0 10 * * *": "Hàng ngày · 10:00",
    "0 9 * * *": "Hàng ngày · 09:00",
    "0 10 * * *": "Hàng ngày · 10:00",
    "0 12 * * *": "Hàng ngày · 12:00",
    "0 17 * * *": "Hàng ngày · 17:00",
    "0 15 * * 1": "Thứ 2 hàng tuần · 15:00",
    "0 9 * * 1": "Thứ 2 hàng tuần · 09:00",
    "0 16 * * 2": "Thứ 3 hàng tuần · 16:00",
    "0 16 * * 5": "Thứ 6 hàng tuần · 16:00",
}


def _ro_conn() -> sqlite3.Connection:
    uri = f"file:{CONV_DB_PATH.as_posix()}?mode=ro"
    conn = sqlite3.connect(uri, uri=True, timeout=5.0)
    conn.row_factory = sqlite3.Row
    return conn


def _fmt_dt_vn(raw: str) -> str:
    if not raw:
        return ""
    try:
        cleaned = re.sub(r"\.(\d{6})\d+", r".\1", raw.strip())
        dt = datetime.fromisoformat(cleaned)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(VN_TZ).strftime("%d/%m/%Y %H:%M")
    except Exception:
        return raw[:16]


def _humanize_cron(args: List[str]) -> tuple[str, str]:
    if not args:
        return "", ""
    cron = args[0]
    if cron in CRON_HUMAN_HINTS:
        return cron, CRON_HUMAN_HINTS[cron]
    parts = cron.split()
    if len(parts) >= 5:
        tail = parts[-5:]
        minute, hour, dom, mon, dow = tail
        if minute.isdigit() and hour.isdigit():
            t = f"{int(hour):02d}:{int(minute):02d}"
            if dow == "*":
                return cron, f"Hàng ngày · {t}"
            dow_map = {"0": "CN", "1": "T2", "2": "T3", "3": "T4", "4": "T5", "5": "T6", "6": "T7", "7": "CN"}
            return cron, f"{dow_map.get(dow, f'Thứ {dow}')} hàng tuần · {t}"
    return cron, cron


def _project_map_by_sidecar() -> Dict[str, str]:
    mapping: Dict[str, str] = {}
    for p in glob.glob(str(PROJECTS_DIR / "*.json")):
        try:
            d = json.loads(Path(p).read_text(encoding="utf-8"))
            if d.get("sidecar") and d.get("name") and d.get("id"):
                mapping[str(d["name"])] = str(d["id"])
        except Exception:
            continue
    return mapping


def _extract_last_agent_text_from_transcript(cid: str) -> str:
    tfile = BRAIN_DIR / cid / ".system_generated" / "logs" / "transcript.jsonl"
    if not tfile.exists():
        return ""
    last_text = ""
    try:
        with tfile.open("r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    obj = json.loads(line)
                except Exception:
                    continue
                role = str(obj.get("role") or obj.get("type") or "").lower()
                txt = obj.get("text") or obj.get("content") or ""
                if isinstance(txt, list):
                    txt = "\n".join(
                        p.get("text", "") for p in txt if isinstance(p, dict) and p.get("text")
                    )
                if txt and ("assistant" in role or "model" in role or "agent" in role):
                    last_text = str(txt)
    except Exception:
        return ""
    return last_text.strip()


def _extract_final_agent_message(chunks: List[sqlite3.Row], cid: str = "") -> str:
    """Split agent_body using agent_step_byte_offsets to get only the clean final report."""
    non_empty_chunks = [c for c in chunks if (c["agent_body"] or "").strip()]
    if non_empty_chunks:
        last_chunk = non_empty_chunks[-1]
        body = last_chunk["agent_body"] or ""
        raw_offsets = last_chunk["agent_step_byte_offsets"] if "agent_step_byte_offsets" in last_chunk.keys() else None
        if raw_offsets:
            if isinstance(raw_offsets, (bytes, bytearray)):
                raw_offsets = raw_offsets.decode("utf-8", errors="ignore")
            try:
                parsed = json.loads(raw_offsets)
                if isinstance(parsed, list) and parsed:
                    raw_bytes = body.encode("utf-8")
                    offsets = [int(pair[1]) for pair in parsed if isinstance(pair, (list, tuple)) and len(pair) >= 2]
                    offsets = sorted(set(max(0, min(o, len(raw_bytes))) for o in offsets))
                    segments: List[str] = []
                    for i, start in enumerate(offsets):
                        end = offsets[i + 1] if i + 1 < len(offsets) else len(raw_bytes)
                        seg = raw_bytes[start:end].decode("utf-8", errors="ignore").strip()
                        if seg:
                            segments.append(seg)
                    if segments:
                        last_seg = segments[-1]
                        if len(last_seg) < 80 and len(segments) >= 2 and len(segments[-2]) > len(last_seg):
                            return f"{segments[-2]}\n\n{last_seg}".strip()
                        return last_seg
            except Exception:
                pass

    # Fallback: transcript or tail of last chunk
    if cid:
        t_last = _extract_last_agent_text_from_transcript(cid)
        if t_last:
            return t_last
    if non_empty_chunks:
        return (non_empty_chunks[-1]["agent_body"] or "").strip()[-6000:]
    return ""


def _clean_preview_text(md: str, max_len: int = 240) -> str:
    if not md:
        return ""
    txt = md
    txt = re.sub(r"```[\s\S]*?```", " ", txt)
    txt = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", txt)
    txt = re.sub(r"<br\s*/?>", " · ", txt, flags=re.I)
    txt = re.sub(r"[*_`#>|]+", " ", txt)
    txt = re.sub(r"\s+", " ", txt).strip()
    return txt[:max_len] + ("..." if len(txt) > max_len else "")


def _is_valid_report_file(raw_path: str) -> Optional[Path]:
    p_str = unquote(raw_path.replace("file:///", "")).replace("/", "\\").strip()
    if len(p_str) < 4:
        return None
    low = p_str.lower()
    if any(part in low for part in EXCLUDED_PATH_PARTS):
        return None
    name_low = os.path.basename(low)
    if name_low.startswith("huong_dan_") or name_low.startswith("~$") or name_low in EXCLUDED_FILENAMES:
        return None
    if os.path.splitext(name_low)[1] not in REPORT_EXTS:
        return None
    try:
        p = Path(p_str)
        if p.is_file():
            return p.resolve()
    except Exception:
        return None
    return None


def _make_file_id(resolved_path: Path) -> str:
    norm = os.path.normcase(str(resolved_path)).encode("utf-8")
    return hashlib.sha1(norm).hexdigest()[:16]


def _register_report_file(
    resolved_path: Path,
    source_label: str,
    category: str,
    bucket: Dict[str, Dict[str, Any]],
) -> None:
    norm_key = os.path.normcase(str(resolved_path))
    if norm_key in bucket:
        return
    try:
        st = resolved_path.stat()
    except OSError:
        return
    fid = _make_file_id(resolved_path)
    with _REPORT_REGISTRY_LOCK:
        _REPORT_FILE_REGISTRY[fid] = resolved_path

    # Shorten folder hint for clean UI display
    p_str = str(resolved_path)
    p_str_short = p_str.replace(
        r"C:\Users\thuyn\OneDrive - EUREKA TRADE AND IMPORT EXPORT COMPANY LIMITED", "OneDrive Eureka"
    ).replace(r"C:\Users\thuyn\Downloads", "Downloads")
    folder_hint = str(Path(p_str_short).parent)

    bucket[norm_key] = {
        "file_id": fid,
        "name": resolved_path.name,
        "ext": resolved_path.suffix.lower().lstrip("."),
        "source_label": source_label,
        "category": category,
        "folder_hint": folder_hint,
        "full_path": p_str,
        "size_bytes": st.st_size,
        "modified_ts": st.st_mtime,
        "modified_vn": datetime.fromtimestamp(st.st_mtime, tz=VN_TZ).strftime("%d/%m/%Y %H:%M"),
    }


def _extract_report_files_from_text(text: str) -> List[Path]:
    found: List[Path] = []
    seen = set()
    for m in FILE_PATH_RE.findall(text or ""):
        rp = _is_valid_report_file(m)
        if rp:
            nk = os.path.normcase(str(rp))
            if nk not in seen:
                seen.add(nk)
                found.append(rp)
    return found


def get_conversation_detail(cid: str) -> Dict[str, Any]:
    """Read metadata, clean final report, full markdown and mentioned report files for a conversation ID."""
    if not CONV_DB_PATH.exists():
        return {"ok": False, "error": "Không tìm thấy conversation_summaries.db"}

    conn = _ro_conn()
    try:
        meta = conn.execute(
            """
            SELECT conversation_id, title, preview, step_count, last_modified_time, status, project_id, workspace_uris
            FROM conversation_summaries
            WHERE conversation_id = ?
            """,
            (cid,),
        ).fetchone()
        chunks = conn.execute(
            """
            SELECT chunk_index, user_body, agent_body, agent_step_byte_offsets
            FROM conversations_fts
            WHERE conversation_id = ?
            ORDER BY chunk_index ASC
            """,
            (cid,),
        ).fetchall()
    finally:
        conn.close()

    user_parts = [c["user_body"] for c in chunks if c["user_body"]]
    agent_parts = [c["agent_body"] for c in chunks if c["agent_body"]]
    full_agent = "\n\n".join(agent_parts).strip()
    if not full_agent:
        full_agent = _extract_last_agent_text_from_transcript(cid)

    final_report = _extract_final_agent_message(chunks, cid=cid) or full_agent

    # Collect existing report files mentioned in this conversation
    tmp_bucket: Dict[str, Dict[str, Any]] = {}
    for rp in _extract_report_files_from_text(final_report + "\n" + full_agent):
        _register_report_file(rp, "Báo cáo phiên Antigravity", "cms_business", tmp_bucket)
    mentioned_files = sorted(tmp_bucket.values(), key=lambda x: x["modified_ts"], reverse=True)

    return {
        "ok": True,
        "conversation_id": cid,
        "title": (meta["title"] or meta["preview"]) if meta else cid,
        "status": meta["status"] if meta else "",
        "step_count": meta["step_count"] if meta else 0,
        "last_modified_vn": _fmt_dt_vn(meta["last_modified_time"]) if meta else "",
        "user_prompt": "\n\n".join(user_parts).strip(),
        "final_report_markdown": final_report,
        "agent_markdown": full_agent,
        "last_agent_section": final_report,
        "mentioned_files": mentioned_files,
    }


def _latest_agent_preview(conn: sqlite3.Connection, cid: str) -> str:
    chunks = conn.execute(
        """
        SELECT chunk_index, agent_body, agent_step_byte_offsets
        FROM conversations_fts
        WHERE conversation_id = ? AND agent_body IS NOT NULL AND length(trim(agent_body)) > 0
        ORDER BY chunk_index ASC
        """,
        (cid,),
    ).fetchall()
    final_msg = _extract_final_agent_message(chunks, cid=cid)
    return _clean_preview_text(final_msg, max_len=240)


def list_sidecar_automations() -> List[Dict[str, Any]]:
    """Return all 16 Antigravity sidecar automations enriched with latest DB run status."""
    proj_map = _project_map_by_sidecar()
    items: List[Dict[str, Any]] = []

    conn = _ro_conn() if CONV_DB_PATH.exists() else None
    try:
        for p in sorted(glob.glob(str(SIDECARS_DIR / "*" / "sidecar.json"))):
            sc_path = Path(p)
            sc_name = sc_path.parent.name
            try:
                data = json.loads(sc_path.read_text(encoding="utf-8"))
            except Exception:
                continue

            args = data.get("args") or []
            cron_raw, cron_human = _humanize_cron(args)
            prompt = args[-1] if args else ""
            pid = proj_map.get(sc_name, "")

            latest_row = None
            if conn and pid:
                latest_row = conn.execute(
                    """
                    SELECT conversation_id, title, preview, status, last_modified_time, step_count
                    FROM conversation_summaries
                    WHERE project_id = ?
                    ORDER BY last_modified_time DESC
                    LIMIT 1
                    """,
                    (pid,),
                ).fetchone()
            elif conn and not pid:
                if sc_name == "weekly-outlook-leads-scan":
                    latest_row = conn.execute(
                        """
                        SELECT conversation_id, title, preview, status, last_modified_time, step_count
                        FROM conversation_summaries
                        WHERE lower(title) LIKE '%outlook%' OR lower(preview) LIKE '%outlook%'
                        ORDER BY last_modified_time DESC
                        LIMIT 1
                        """
                    ).fetchone()
                elif sc_name == "daily-notes-reminder":
                    latest_row = conn.execute(
                        """
                        SELECT conversation_id, title, preview, status, last_modified_time, step_count
                        FROM conversation_summaries
                        WHERE lower(title) LIKE '%daily notes%'
                        ORDER BY last_modified_time DESC
                        LIMIT 1
                        """
                    ).fetchone()

            grp_id, grp_label = GROUP_RULES.get(sc_name, ("branding_content", "Branding & Content"))
            latest_cid = latest_row["conversation_id"] if latest_row else ""
            raw_status = latest_row["status"] if latest_row else ""
            preview_txt = _latest_agent_preview(conn, latest_cid) if (conn and latest_cid) else ""

            if raw_status == "CASCADE_RUN_STATUS_RUNNING":
                ui_state = "running"
            elif latest_row:
                low_p = preview_txt.lower()
                if any(k in low_p for k in ["auth_expired", "traceback", "failed", "lỗi nghiêm trọng", "không tồn tại"]):
                    ui_state = "warning"
                else:
                    ui_state = "ok"
            else:
                ui_state = "never"

            items.append(
                {
                    "id": sc_name,
                    "display_name": data.get("display_name") or sc_name,
                    "description": data.get("description") or "",
                    "group": grp_id,
                    "group_label": grp_label,
                    "cron_raw": cron_raw,
                    "cron_human": cron_human,
                    "prompt": prompt,
                    "project_id": pid,
                    "latest_cid": latest_cid,
                    "latest_title": (latest_row["title"] or latest_row["preview"]) if latest_row else "",
                    "latest_time_vn": _fmt_dt_vn(latest_row["last_modified_time"]) if latest_row else "",
                    "latest_steps": latest_row["step_count"] if latest_row else 0,
                    "run_state": raw_status,
                    "ui_state": ui_state,
                    "latest_preview": preview_txt,
                }
            )
    finally:
        if conn:
            conn.close()

    order_rank = {"cms_business": 0, "ops_reminders": 1, "branding_content": 2}
    items.sort(key=lambda x: (order_rank.get(x["group"], 9), x["display_name"].lower()))
    return items


def _scan_dir_shallow(root: Path, max_depth: int = 2) -> List[Path]:
    out: List[Path] = []
    if not root.exists() or not root.is_dir():
        return out
    base_parts = len(root.parts)
    for dp, dns, fns in os.walk(root):
        depth = len(Path(dp).parts) - base_parts
        if depth >= max_depth:
            dns[:] = []
        else:
            dns[:] = [d for d in dns if d not in ("__pycache__", ".git", "node_modules", "backups", "archive")]
        for fn in fns:
            p = Path(dp) / fn
            rp = _is_valid_report_file(str(p))
            if rp:
                out.append(rp)
    return out


def collect_all_report_files(jobs: Optional[List[Dict[str, Any]]] = None) -> List[Dict[str, Any]]:
    """Aggregate all generated report files across Antigravity sidecars, jobs, OneDrive, and report folders."""
    bucket: Dict[str, Dict[str, Any]] = {}

    # Source A1: Files referenced in latest runs of the 16 sidecars
    sidecars = list_sidecar_automations()
    if CONV_DB_PATH.exists():
        conn = _ro_conn()
        try:
            for sc in sidecars:
                cid = sc.get("latest_cid")
                if not cid:
                    continue
                chunks = conn.execute(
                    "SELECT agent_body FROM conversations_fts WHERE conversation_id = ? ORDER BY chunk_index ASC",
                    (cid,),
                ).fetchall()
                txt = "\n".join(c["agent_body"] or "" for c in chunks)
                for rp in _extract_report_files_from_text(txt):
                    _register_report_file(rp, sc["display_name"], sc["group"], bucket)
        finally:
            conn.close()

    # Source A2: Files generated by Web Command Center jobs
    for j in jobs or []:
        for fn in j.get("files") or []:
            cand = Path(fn) if os.path.isabs(fn) else (DOWNLOADS_DIR / fn)
            rp = _is_valid_report_file(str(cand))
            if rp:
                _register_report_file(rp, j.get("title") or "Lệnh từ Web", "cms_business", bucket)

    # Source B: Standard output report directories across projects
    dir_sources = [
        (Path(r"D:\AI AGENT THUY\AI agent Kinh doanh\reports"), 2, "Báo cáo Kinh doanh / Outlook", "cms_business"),
        (Path(r"D:\AI AGENT THUY\AI branding\reports"), 2, "AI Branding Reports", "branding_content"),
        (Path(r"E:\AI research Export\reports"), 2, "Radar Xuất khẩu", "cms_business"),
        (DOWNLOADS_DIR / "cms_erk_exports", 2, "Xuất từ CMS", "cms_business"),
    ]
    for root, depth, label, cat in dir_sources:
        for rp in _scan_dir_shallow(root, max_depth=depth):
            _register_report_file(rp, label, cat, bucket)

    # Source B2: Specific CMS/Awards files directly in Downloads
    if DOWNLOADS_DIR.exists():
        for p in DOWNLOADS_DIR.iterdir():
            if not p.is_file():
                continue
            low = p.name.lower()
            if any(low.startswith(pref) for pref in DOWNLOADS_REPORT_PREFIXES):
                rp = _is_valid_report_file(str(p))
                if rp:
                    _register_report_file(rp, "CMS / Customer Awards", "cms_business", bucket)

    items = sorted(bucket.values(), key=lambda x: x["modified_ts"], reverse=True)
    return items[:120]


def resolve_report_file(file_id: str) -> Optional[Path]:
    """Lookup a registered report file path by its stable ID (refreshes registry once if needed)."""
    with _REPORT_REGISTRY_LOCK:
        path = _REPORT_FILE_REGISTRY.get(file_id)
    if path and path.is_file():
        return path
    collect_all_report_files()
    with _REPORT_REGISTRY_LOCK:
        path = _REPORT_FILE_REGISTRY.get(file_id)
    return path if (path and path.is_file()) else None


def get_antigravity_fingerprint() -> Dict[str, Any]:
    """Lightweight (~1-2ms) fingerprint of Antigravity DB & jobs log for SSE live updates."""
    db_stat = CONV_DB_PATH.stat() if CONV_DB_PATH.exists() else None
    wal_stat = CONV_DB_WAL_PATH.stat() if CONV_DB_WAL_PATH.exists() else None
    jobs_stat = JOBS_FILE_PATH.stat() if JOBS_FILE_PATH.exists() else None

    running_cids: List[str] = []
    if CONV_DB_PATH.exists():
        try:
            conn = _ro_conn()
            try:
                rows = conn.execute(
                    "SELECT conversation_id, step_count FROM conversation_summaries WHERE status = 'CASCADE_RUN_STATUS_RUNNING'"
                ).fetchall()
                running_cids = [f"{r['conversation_id']}:{r['step_count']}" for r in rows]
            finally:
                conn.close()
        except Exception:
            pass

    fp = "|".join(
        [
            f"db:{db_stat.st_mtime_ns}:{db_stat.st_size}" if db_stat else "db:0",
            f"wal:{wal_stat.st_mtime_ns}:{wal_stat.st_size}" if wal_stat else "wal:0",
            f"jobs:{jobs_stat.st_mtime_ns}:{jobs_stat.st_size}" if jobs_stat else "jobs:0",
            "run:" + ",".join(sorted(running_cids)),
        ]
    )
    return {
        "fingerprint": fp,
        "running_cids": [x.split(":")[0] for x in running_cids],
        "running_count": len(running_cids),
    }


def _decode_win_bytes(raw: bytes) -> str:
    for enc in ("utf-8-sig", "utf-8", "cp1258", "cp1252"):
        try:
            return raw.decode(enc)
        except Exception:
            continue
    return raw.decode("utf-8", errors="replace")


def list_windows_tasks() -> List[Dict[str, Any]]:
    """Query Windows Task Scheduler CSV output for Eureka/WeChat tasks safely."""
    try:
        proc = subprocess.run(
            ["schtasks", "/query", "/fo", "CSV", "/v"],
            capture_output=True,
            timeout=15,
        )
    except Exception as exc:
        return [{"task_name": "ERROR", "error": str(exc)}]

    text = _decode_win_bytes(proc.stdout or b"")
    reader = csv.DictReader(io.StringIO(text))
    seen: Dict[str, Dict[str, Any]] = {}

    for row in reader:
        tname = (row.get("TaskName") or "").strip()
        if not tname:
            continue
        low = tname.lower()
        if "eureka" not in low and "wechat" not in low:
            continue

        last_res = (row.get("Last Result") or "").strip()
        status = (row.get("Status") or "").strip()
        next_run = (row.get("Next Run Time") or "").strip()
        last_run = (row.get("Last Run Time") or "").strip()
        sched_type = (row.get("Schedule Type") or "").strip()
        start_time = (row.get("Start Time") or "").strip()
        cmd = (row.get("Task To Run") or "").strip()
        comment = (row.get("Comment") or "").strip()

        is_ok = last_res in ("0", "267009")
        ui_state = "running" if last_res == "267009" or "running" in status.lower() else ("ok" if is_ok else "error")

        if tname in seen:
            if start_time and start_time not in seen[tname]["schedule"]:
                seen[tname]["schedule"] += f", {start_time}"
            continue

        seen[tname] = {
            "task_name": tname,
            "short_name": tname.lstrip("\\"),
            "status": status,
            "ui_state": ui_state,
            "last_result": last_res,
            "last_run": last_run,
            "next_run": next_run,
            "schedule": f"{sched_type} · {start_time}".strip(" ·"),
            "command": cmd,
            "comment": "" if comment == "N/A" else comment,
        }

    return list(seen.values())


def run_windows_task_now(task_name: str) -> Dict[str, Any]:
    """Trigger an existing Eureka/WeChat Windows Scheduled Task immediately."""
    cleaned = (task_name or "").strip()
    if not (cleaned.startswith("\\Eureka_") or cleaned.startswith("\\WeChat_")):
        raise ValueError(f"Task không nằm trong danh sách cho phép chạy: {cleaned}")
    proc = subprocess.run(
        ["schtasks", "/run", "/tn", cleaned],
        capture_output=True,
        timeout=15,
    )
    out = _decode_win_bytes(proc.stdout or b"").strip()
    err = _decode_win_bytes(proc.stderr or b"").strip()
    return {
        "ok": proc.returncode == 0,
        "returncode": proc.returncode,
        "output": out or err,
    }


def _find_conversation_by_title(title: str) -> Optional[Dict[str, Any]]:
    if not CONV_DB_PATH.exists():
        return None
    conn = _ro_conn()
    try:
        row = conn.execute(
            """
            SELECT conversation_id, title, preview, status, last_modified_time, step_count
            FROM conversation_summaries
            WHERE title = ? OR preview = ?
            ORDER BY last_modified_time DESC
            LIMIT 1
            """,
            (title, title),
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def spawn_agentapi_conversation(
    title: str,
    prompt: str,
    model: str = "flash",
    on_complete: Optional[Callable[[Dict[str, Any]], None]] = None,
) -> Dict[str, Any]:
    """Start a background Antigravity conversation via agentapi.BAT without blocking HTTP."""
    if not AGENTAPI_BAT.exists():
        raise FileNotFoundError(f"Không tìm thấy {AGENTAPI_BAT}")

    cmd = [
        str(AGENTAPI_BAT),
        "new-conversation",
        f"--model={model}",
        f"--title={title}",
        prompt,
    ]
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"

    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )

    def _watch():
        out, err = proc.communicate()
        combined = f"{out or ''}\n{err or ''}".strip()
        cid = ""
        m = re.search(r"([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})", combined, re.I)
        if m:
            cid = m.group(1)
        if not cid:
            found = _find_conversation_by_title(title)
            if found:
                cid = found["conversation_id"]
        info = {
            "returncode": proc.returncode,
            "conversation_id": cid,
            "stdout": (out or "")[:2000],
            "stderr": (err or "")[:1000],
        }
        if on_complete:
            on_complete(info)

    threading.Thread(target=_watch, daemon=True).start()
    return {"pid": proc.pid, "title": title, "model": model}


def sync_running_agentapi_jobs(jobs: List[Dict[str, Any]], update_cb: Callable[..., Any]) -> List[Dict[str, Any]]:
    """Refresh status of running agentapi jobs by polling conversation_summaries.db."""
    if not CONV_DB_PATH.exists():
        return jobs
    running = [j for j in jobs if j.get("status") == "RUNNING" and j.get("engine") == "agentapi"]
    if not running:
        return jobs

    conn = _ro_conn()
    try:
        for job in running:
            cid = job.get("conversation_id") or ""
            row = None
            if cid:
                row = conn.execute(
                    "SELECT conversation_id, status, step_count, last_modified_time FROM conversation_summaries WHERE conversation_id = ?",
                    (cid,),
                ).fetchone()
            else:
                tag = f"[{job['job_id']}]"
                row = conn.execute(
                    """
                    SELECT conversation_id, status, step_count, last_modified_time
                    FROM conversation_summaries
                    WHERE title LIKE ? OR preview LIKE ?
                    ORDER BY last_modified_time DESC
                    LIMIT 1
                    """,
                    (f"%{tag}%", f"%{tag}%"),
                ).fetchone()
            if not row:
                continue
            cid = row["conversation_id"]
            st = row["status"]
            if st == "CASCADE_RUN_STATUS_IDLE" and int(row["step_count"] or 0) > 0:
                preview = _latest_agent_preview(conn, cid)
                update_cb(
                    job["job_id"],
                    status="DONE",
                    conversation_id=cid,
                    summary=preview or "Antigravity đã hoàn thành tác vụ.",
                )
            elif cid and not job.get("conversation_id"):
                update_cb(job["job_id"], conversation_id=cid)
    finally:
        conn.close()
    return jobs
