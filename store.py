"""Shivam Enterprise (mobile) - data layer.

Schema desktop-er courier_data.db-er sathe hubohu mile (records table), tai
computer-er database file ekhane import kora jay.
"""
import os
import re
import shutil
import sqlite3
from collections import Counter
from datetime import date, datetime

DB_PATH = None

COMPANY_NAME = "SHIVAM ENTERPRISE"

REPRESENTATIVES = [
    "NRIPEN MONDAL",
    "DIPAK ACHARYA",
    "SARAJIT MONDAL",
    "BABU ADHIKARY",
    "ENAMUL HAQUE",
    "KAMAL BAIDYA",
    "SEKH MANOAR HOSSAIN",
]

DOCUMENT_TYPES = [
    "NOTICE",
    "ALL BILLS",
    "QUOTATION LOAD",
    "QUOTATION NSC",
    "QUOTATION NAME CHANGE",
    "QUOTATION SHIFTING",
    "QUOTATION BURNT METER",
    "BILL DISPUTE LETTER",
    "NSC NOT PROVIDED LETTER",
    "PROCEDURE B QUOTATION",
    "PROCEDURE B LETTER",
    "THEFT BILL",
    "INSTALLMENT BILL",
    "OUTSTANDING DUES LETTER",
    "RECEIPT SUBMITTED",
    "SHIFTING RELATED LETTER",
    "OTHERS",
]

RETURN_STATUS = ["No", "Yes"]
AREAS = ["Urban", "Rural"]
RECEIPT_TYPE = "RECEIPT SUBMITTED"
# Ei document type-e Consumer Name / Issue No / Mobile No lage na, shudhu Total Quantity
QUANTITY_TYPES = ("NOTICE", "ALL BILLS", "RECEIPT SUBMITTED")
# Ei type-gulote "Delivery Status" (Yes/No), baki type-e "Return Status"
DELIVERY_STATUS_DOCS = ("ALL BILL", "ALL BILLS", "NOTICE", "RECEIPT SUBMITTED")

MONTHS = ["JANUARY", "FEBRUARY", "MARCH", "APRIL", "MAY", "JUNE", "JULY",
          "AUGUST", "SEPTEMBER", "OCTOBER", "NOVEMBER", "DECEMBER"]

UI_DATE_FMT = "%d-%m-%Y"
ISO_FMT = "%Y-%m-%d"

FIELDS = ["representative", "received_date", "consumer_name", "issue_no",
          "application_no", "documents_type", "mobile_no", "return_status",
          "return_date", "remarks", "quantity", "receipt_month", "receipt_year",
          "area"]

# column name -> DDL (purono database-e na thakle jure dey)
EXTRA_COLUMNS = [
    ("quantity", "INTEGER DEFAULT 1"),
    ("receipt_month", "TEXT DEFAULT ''"),
    ("receipt_year", "TEXT DEFAULT ''"),
    ("area", "TEXT DEFAULT 'Urban'"),
    ("application_no", "TEXT DEFAULT ''"),
]


# ---------------- helpers ----------------
def is_delivery_doc(doc):
    return (doc or "").strip().upper() in DELIVERY_STATUS_DOCS


def today_ui():
    return date.today().strftime(UI_DATE_FMT)


def iso_to_ui(iso):
    if not iso:
        return ""
    try:
        return datetime.strptime(iso, ISO_FMT).strftime(UI_DATE_FMT)
    except ValueError:
        return iso


def ui_to_iso(text):
    """DD-MM-YYYY / DD-MM-YY / DDMMYYYY / DD/MM/YYYY -> YYYY-MM-DD.
    Khali hole "" , bhul hole None."""
    t = (text or "").strip()
    if t == "":
        return ""
    t = re.sub(r"[./\s]+", "-", t)
    for fmt in ("%d-%m-%y", "%d-%m-%Y", "%d%m%y", "%d%m%Y", ISO_FMT):
        try:
            return datetime.strptime(t, fmt).strftime(ISO_FMT)
        except ValueError:
            continue
    return None


def qty_value(rec):
    q = rec.get("quantity")
    try:
        return 1 if q is None else int(q)
    except (TypeError, ValueError):
        return 1


def split_office_received_no(remarks):
    """Remarks-er shurute 'Office Received No: 123 | ...' thakle number ar baki remarks alada."""
    m = re.match(r"^\s*(?:Office\s+)?Received\s*No\s*:\s*(\d+)\s*(?:\|\s*)?(.*)$",
                 remarks or "", re.S | re.I)
    if m:
        return m.group(1), m.group(2).strip()
    return "", (remarks or "")


def join_office_received_no(number, remarks):
    number = (number or "").strip()
    remarks = (remarks or "").strip()
    if not number:
        return remarks
    return f"Office Received No: {number}" + (f" | {remarks}" if remarks else "")


# ---------------- connection / schema ----------------
def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _ensure_schema(conn):
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS records (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            representative  TEXT    NOT NULL,
            received_date   TEXT    NOT NULL,
            consumer_name   TEXT    NOT NULL,
            issue_no        TEXT,
            documents_type  TEXT,
            mobile_no       TEXT,
            return_status   TEXT    DEFAULT 'No',
            return_date     TEXT    DEFAULT '',
            remarks         TEXT,
            created_at      TEXT,
            receipt_month   TEXT DEFAULT '',
            receipt_year    TEXT DEFAULT '',
            quantity        INTEGER DEFAULT 1,
            area            TEXT DEFAULT 'Urban',
            application_no  TEXT DEFAULT ''
        )
        """
    )
    cols = [r[1] for r in cur.execute("PRAGMA table_info(records)").fetchall()]
    for name, ddl in EXTRA_COLUMNS:
        if name not in cols:
            cur.execute(f"ALTER TABLE records ADD COLUMN {name} {ddl}")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_rep ON records(representative)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_date ON records(received_date)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_mobile ON records(mobile_no)")
    # Desktop-er sathe compatible rakhar jonno (computer-e abar niye gele kaj korbe)
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS attachments (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            record_id   INTEGER NOT NULL,
            file_name   TEXT NOT NULL,
            file_path   TEXT NOT NULL,
            created_at  TEXT
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            username      TEXT NOT NULL UNIQUE COLLATE NOCASE,
            password_hash TEXT NOT NULL,
            salt          TEXT NOT NULL,
            created_at    TEXT
        )
        """
    )
    cur.execute("UPDATE records SET representative = UPPER(representative) "
                "WHERE representative <> UPPER(representative)")
    conn.commit()


def init(path):
    global DB_PATH
    DB_PATH = path
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    conn = get_connection()
    try:
        _ensure_schema(conn)
    finally:
        conn.close()


# ---------------- CRUD ----------------
def _clean(data):
    d = {k: data.get(k, "") for k in FIELDS}
    d["representative"] = (d["representative"] or "").strip().upper()
    d["consumer_name"] = d["consumer_name"] or ""
    try:
        d["quantity"] = int(data.get("quantity", 1))
    except (TypeError, ValueError):
        d["quantity"] = 1
    return d


def add_record(data):
    d = _clean(data)
    cols = ", ".join(FIELDS) + ", created_at"
    marks = ", ".join("?" * (len(FIELDS) + 1))
    vals = [d[k] for k in FIELDS] + [datetime.now().strftime("%Y-%m-%d %H:%M:%S")]
    conn = get_connection()
    try:
        cur = conn.execute(f"INSERT INTO records ({cols}) VALUES ({marks})", vals)
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def update_record(record_id, data):
    d = _clean(data)
    sets = ", ".join(f"{k} = ?" for k in FIELDS)
    conn = get_connection()
    try:
        conn.execute(f"UPDATE records SET {sets} WHERE id = ?",
                     [d[k] for k in FIELDS] + [record_id])
        conn.commit()
    finally:
        conn.close()


def delete_record(record_id):
    conn = get_connection()
    try:
        conn.execute("DELETE FROM attachments WHERE record_id = ?", (record_id,))
        conn.execute("DELETE FROM records WHERE id = ?", (record_id,))
        conn.commit()
    finally:
        conn.close()


def get_record(record_id):
    conn = get_connection()
    try:
        row = conn.execute("SELECT * FROM records WHERE id = ?", (record_id,)).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def count_records():
    conn = get_connection()
    try:
        return conn.execute("SELECT COUNT(*) FROM records").fetchone()[0]
    finally:
        conn.close()


# ---------------- Search ----------------
def _base_search(keyword="", representative="", doc_type=""):
    """Desktop-er database.search_records-er hubohu logic."""
    sql = "SELECT * FROM records WHERE 1=1"
    params = []
    kw = (keyword or "").strip()
    if kw:
        if kw.isdigit() and len(kw) < 6:
            sql += " AND TRIM(issue_no) = ?"
            params.append(kw)
        elif kw.isdigit():
            sql += " AND (mobile_no LIKE ? OR TRIM(issue_no) = ?)"
            params += [f"%{kw}%", kw]
        else:
            sql += " AND (consumer_name LIKE ? OR TRIM(issue_no) = ? COLLATE NOCASE)"
            params += [f"%{kw}%", kw]
    if representative:
        sql += " AND representative = ?"
        params.append(representative)
    if doc_type:
        sql += " AND documents_type LIKE ?"
        params.append(f"%{doc_type}%")
    sql += " ORDER BY received_date DESC, id DESC"
    conn = get_connection()
    try:
        return [dict(r) for r in conn.execute(sql, params).fetchall()]
    finally:
        conn.close()


def search_records(keyword="", representative="", doc_type=""):
    """Name / Mobile / Issue No + Application No / Consumer ID + Office Received No diye search."""
    rows = _base_search(keyword, representative, doc_type)
    kw = (keyword or "").strip()
    if kw:
        full = _base_search("", representative, doc_type)
        have = {r["id"] for r in rows}
        low = kw.lower()
        hit = set()
        for r in full:
            if low in (r.get("application_no") or "").lower():
                hit.add(r["id"])
            elif low in split_office_received_no(r.get("remarks"))[0].lower():
                hit.add(r["id"])
        if hit - have:
            keep = have | hit
            rows = [r for r in full if r["id"] in keep]
    return rows


# ---------------- Import from computer's courier_data.db ----------------
class ImportError_(Exception):
    pass


_SIG_FIELDS = ["representative", "received_date", "consumer_name", "issue_no",
               "application_no", "documents_type", "mobile_no", "return_status",
               "return_date", "remarks", "quantity", "receipt_month",
               "receipt_year", "area"]


def _sig(d):
    out = []
    for k in _SIG_FIELDS:
        v = d.get(k)
        if k == "quantity":
            try:
                v = 1 if v is None else int(v)
            except (TypeError, ValueError):
                v = 1
        elif k == "area":
            v = (v or "").strip() or ""
        else:
            v = (v or "")
            v = str(v).strip()
        if k == "representative":
            v = v.upper()
        out.append(v)
    return tuple(out)


def _read_source(src_path):
    try:
        src = sqlite3.connect(src_path)
        src.row_factory = sqlite3.Row
        tables = {r[0] for r in src.execute(
            "SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
        if "records" not in tables:
            src.close()
            raise ImportError_("Ei file-e 'records' table nei. Computer-er "
                               "courier_data.db file-ta select korun.")
        rows = [dict(r) for r in src.execute("SELECT * FROM records").fetchall()]
        src.close()
    except sqlite3.DatabaseError:
        raise ImportError_("Ei file ta database file na (courier_data.db select korun).")
    for r in rows:
        r.setdefault("quantity", 1)
        r.setdefault("area", "Urban")
        r.setdefault("application_no", "")
        r.setdefault("receipt_month", "")
        r.setdefault("receipt_year", "")
        if not (r.get("area") or "").strip() and (r.get("documents_type") or "") != RECEIPT_TYPE:
            r["area"] = "Urban"
    return rows


def backup_current(backup_dir):
    """Import-er age ekta safety copy."""
    os.makedirs(backup_dir, exist_ok=True)
    dest = os.path.join(backup_dir, "backup_before_import_" +
                        datetime.now().strftime("%Y%m%d_%H%M%S") + ".db")
    shutil.copy2(DB_PATH, dest)
    return dest


def import_db(src_path, mode="merge", backup_dir=None):
    """mode='merge'  : shudhu notun record jog hobe (jeta age-i ache seta skip)
       mode='replace': ei phone-er sob record muche computer-er record boshbe
    Return: dict(added, skipped, total_in_file)"""
    rows = _read_source(src_path)
    if backup_dir and os.path.exists(DB_PATH):
        backup_current(backup_dir)
    conn = get_connection()
    try:
        cur = conn.cursor()
        added = skipped = 0
        if mode == "replace":
            cur.execute("DELETE FROM records")
            cur.execute("DELETE FROM attachments")
            existing = Counter()
        else:
            existing = Counter(_sig(dict(r)) for r in cur.execute("SELECT * FROM records").fetchall())
        for r in rows:
            s = _sig(r)
            if mode != "replace" and existing[s] > 0:
                existing[s] -= 1
                skipped += 1
                continue
            vals = {k: r.get(k) for k in FIELDS}
            vals["representative"] = (vals["representative"] or "").strip().upper()
            vals["consumer_name"] = vals["consumer_name"] or ""
            for k in ("return_date", "receipt_month", "receipt_year", "application_no"):
                vals[k] = vals[k] or ""
            vals["return_status"] = vals["return_status"] or "No"
            try:
                vals["quantity"] = 1 if vals["quantity"] is None else int(vals["quantity"])
            except (TypeError, ValueError):
                vals["quantity"] = 1
            created = r.get("created_at") or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            cols = ", ".join(FIELDS) + ", created_at"
            marks = ", ".join("?" * (len(FIELDS) + 1))
            cur.execute(f"INSERT INTO records ({cols}) VALUES ({marks})",
                        [vals[k] for k in FIELDS] + [created])
            added += 1
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
    return {"added": added, "skipped": skipped, "total_in_file": len(rows)}
