import sqlite3
import hashlib
import json
from pathlib import Path
from datetime import datetime
from aras import calculate_aras

DB_PATH = Path(__file__).parent / "data" / "supplier_smart.db"

def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def query_all(sql, params=()):
    with connect() as conn:
        return [dict(row) for row in conn.execute(sql, params).fetchall()]

def init_db():
    with connect() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS admins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS suppliers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kode_supplier TEXT NOT NULL UNIQUE,
            nama_supplier TEXT NOT NULL,
            alamat TEXT DEFAULT '',
            no_telepon TEXT DEFAULT '',
            keterangan TEXT DEFAULT ''
        );
        CREATE TABLE IF NOT EXISTS criteria (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kode_kriteria TEXT NOT NULL UNIQUE,
            nama_kriteria TEXT NOT NULL,
            bobot REAL NOT NULL CHECK(bobot >= 0),
            atribut TEXT NOT NULL CHECK(atribut IN ('Benefit','Cost'))
        );
        CREATE TABLE IF NOT EXISTS assessments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            supplier_id INTEGER NOT NULL,
            criteria_id INTEGER NOT NULL,
            nilai REAL NOT NULL CHECK(nilai > 0),
            UNIQUE(supplier_id, criteria_id),
            FOREIGN KEY(supplier_id) REFERENCES suppliers(id) ON DELETE CASCADE,
            FOREIGN KEY(criteria_id) REFERENCES criteria(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS calculation_runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tanggal_hitung TEXT NOT NULL,
            total_supplier INTEGER NOT NULL,
            total_kriteria INTEGER NOT NULL,
            total_bobot REAL NOT NULL
        );
        CREATE TABLE IF NOT EXISTS calculation_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_id INTEGER NOT NULL,
            supplier_id INTEGER,
            kode_supplier_snapshot TEXT NOT NULL,
            nama_supplier_snapshot TEXT NOT NULL,
            nilai_si REAL NOT NULL,
            nilai_ki REAL NOT NULL,
            ranking INTEGER NOT NULL,
            FOREIGN KEY(run_id) REFERENCES calculation_runs(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS calculation_details (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_id INTEGER NOT NULL,
            jenis TEXT NOT NULL,
            data_json TEXT NOT NULL,
            FOREIGN KEY(run_id) REFERENCES calculation_runs(id) ON DELETE CASCADE
        );
        """)
        row = conn.execute("SELECT id FROM admins WHERE username='admin'").fetchone()
        if row is None:
            conn.execute(
                "INSERT INTO admins(username,password_hash) VALUES(?,?)",
                ("admin", hashlib.sha256("admin123".encode()).hexdigest())
            )

def verify_login(username, password):
    hashed = hashlib.sha256(password.encode()).hexdigest()
    return bool(query_all(
        "SELECT id FROM admins WHERE username=? AND password_hash=?",
        (username, hashed)
    ))

def change_password(username, old_password, new_password):
    if not verify_login(username, old_password):
        return False
    hashed = hashlib.sha256(new_password.encode()).hexdigest()
    with connect() as conn:
        conn.execute("UPDATE admins SET password_hash=? WHERE username=?", (hashed, username))
    return True

def seed_demo_data():
    with connect() as conn:
        if conn.execute("SELECT COUNT(*) FROM suppliers").fetchone()[0] == 0:
            conn.executemany(
                "INSERT INTO suppliers(kode_supplier,nama_supplier,keterangan) VALUES(?,?,?)",
                [
                    ("A1","Supplier Ayam Sejahtera","Dataset simulasi"),
                    ("A2","Supplier Ayam Makmur","Dataset simulasi"),
                    ("A3","Supplier Ayam Berkah","Dataset simulasi"),
                    ("A4","Supplier Ayam Mandiri","Dataset simulasi"),
                    ("A5","Supplier Ayam Sentosa","Dataset simulasi"),
                ]
            )
        if conn.execute("SELECT COUNT(*) FROM criteria").fetchone()[0] == 0:
            conn.executemany(
                "INSERT INTO criteria(kode_kriteria,nama_kriteria,bobot,atribut) VALUES(?,?,?,?)",
                [
                    ("C1","Harga ayam per kg",0.25,"Cost"),
                    ("C2","Kualitas ayam",0.25,"Benefit"),
                    ("C3","Ketepatan pengiriman",0.20,"Benefit"),
                    ("C4","Ketersediaan stok",0.20,"Benefit"),
                    ("C5","Fleksibilitas pembayaran",0.10,"Benefit"),
                ]
            )
        if conn.execute("SELECT COUNT(*) FROM assessments").fetchone()[0] == 0:
            suppliers = {r["kode_supplier"]:r["id"] for r in conn.execute("SELECT id,kode_supplier FROM suppliers")}
            criteria = {r["kode_kriteria"]:r["id"] for r in conn.execute("SELECT id,kode_kriteria FROM criteria")}
            demo = {
                "A1":[32000,4,4,4,3],
                "A2":[30000,5,5,4,4],
                "A3":[34000,5,4,5,5],
                "A4":[29000,3,3,4,3],
                "A5":[31000,4,5,5,4],
            }
            for code, values in demo.items():
                if code in suppliers:
                    for i, value in enumerate(values, start=1):
                        conn.execute(
                            "INSERT OR IGNORE INTO assessments(supplier_id,criteria_id,nilai) VALUES(?,?,?)",
                            (suppliers[code], criteria[f"C{i}"], value)
                        )

def get_suppliers():
    return query_all("SELECT * FROM suppliers ORDER BY kode_supplier")

def add_supplier(code, name, address="", phone="", note=""):
    if not code.strip() or not name.strip():
        raise ValueError("Kode dan nama supplier wajib diisi.")
    with connect() as conn:
        conn.execute(
            "INSERT INTO suppliers(kode_supplier,nama_supplier,alamat,no_telepon,keterangan) VALUES(?,?,?,?,?)",
            (code.strip().upper(), name.strip(), address.strip(), phone.strip(), note.strip())
        )

def update_supplier(sid, name, address, phone, note):
    if not name.strip():
        raise ValueError("Nama supplier wajib diisi.")
    with connect() as conn:
        conn.execute(
            "UPDATE suppliers SET nama_supplier=?,alamat=?,no_telepon=?,keterangan=? WHERE id=?",
            (name.strip(), address.strip(), phone.strip(), note.strip(), sid)
        )

def delete_supplier(sid):
    with connect() as conn:
        conn.execute("DELETE FROM suppliers WHERE id=?", (sid,))

def get_criteria():
    return query_all("SELECT * FROM criteria ORDER BY kode_kriteria")

def add_criterion(code, name, weight, attribute):
    if not code.strip() or not name.strip():
        raise ValueError("Kode dan nama kriteria wajib diisi.")
    with connect() as conn:
        conn.execute(
            "INSERT INTO criteria(kode_kriteria,nama_kriteria,bobot,atribut) VALUES(?,?,?,?)",
            (code.strip().upper(), name.strip(), float(weight), attribute)
        )

def update_criterion(cid, name, weight, attribute):
    if not name.strip():
        raise ValueError("Nama kriteria wajib diisi.")
    with connect() as conn:
        conn.execute(
            "UPDATE criteria SET nama_kriteria=?,bobot=?,atribut=? WHERE id=?",
            (name.strip(), float(weight), attribute, cid)
        )

def delete_criterion(cid):
    with connect() as conn:
        conn.execute("DELETE FROM criteria WHERE id=?", (cid,))

def get_assessments(supplier_id):
    return query_all("SELECT * FROM assessments WHERE supplier_id=?", (supplier_id,))

def save_assessment(supplier_id, criteria_id, value):
    with connect() as conn:
        conn.execute("""
            INSERT INTO assessments(supplier_id,criteria_id,nilai) VALUES(?,?,?)
            ON CONFLICT(supplier_id,criteria_id) DO UPDATE SET nilai=excluded.nilai
        """, (supplier_id, criteria_id, float(value)))

def calculate_and_save():
    suppliers, criteria = get_suppliers(), get_criteria()
    assessments = {
        (r["supplier_id"],r["criteria_id"]):r["nilai"]
        for r in query_all("SELECT supplier_id,criteria_id,nilai FROM assessments")
    }
    result = calculate_aras(suppliers, criteria, assessments)
    with connect() as conn:
        cursor = conn.execute(
            "INSERT INTO calculation_runs(tanggal_hitung,total_supplier,total_kriteria,total_bobot) VALUES(?,?,?,?)",
            (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), len(suppliers), len(criteria),
             sum(float(c["bobot"]) for c in criteria))
        )
        run_id = cursor.lastrowid
        for item in result["results"]:
            conn.execute("""
                INSERT INTO calculation_results
                (run_id,supplier_id,kode_supplier_snapshot,nama_supplier_snapshot,nilai_si,nilai_ki,ranking)
                VALUES(?,?,?,?,?,?,?)
            """, (run_id,item["supplier_id"],item["kode_supplier"],item["nama_supplier"],
                  item["nilai_si"],item["nilai_ki"],item["ranking"]))
        conn.execute(
            "INSERT INTO calculation_details(run_id,jenis,data_json) VALUES(?,?,?)",
            (run_id,"normalized_matrix",json.dumps(result["normalized_matrix"].to_dict(orient="records")))
        )
        conn.execute(
            "INSERT INTO calculation_details(run_id,jenis,data_json) VALUES(?,?,?)",
            (run_id,"weighted_matrix",json.dumps(result["weighted_matrix"].to_dict(orient="records")))
        )
    return {"run_id":run_id, **result}

def get_runs():
    return query_all("SELECT * FROM calculation_runs ORDER BY id DESC")

def get_run_results(run_id):
    return query_all("""
        SELECT ranking,kode_supplier_snapshot AS kode_supplier,
               nama_supplier_snapshot AS nama_supplier,nilai_si,nilai_ki
        FROM calculation_results WHERE run_id=? ORDER BY ranking
    """, (run_id,))

def get_run_detail(run_id):
    run = query_all("SELECT * FROM calculation_runs WHERE id=?", (run_id,))
    if not run:
        return None
    details = query_all("SELECT jenis,data_json FROM calculation_details WHERE run_id=?", (run_id,))
    mapped = {x["jenis"]:json.loads(x["data_json"]) for x in details}
    return {
        "run":run[0],
        "normalized_matrix":mapped.get("normalized_matrix",[]),
        "weighted_matrix":mapped.get("weighted_matrix",[]),
        "results":get_run_results(run_id)
    }

def delete_run(run_id):
    with connect() as conn:
        conn.execute("DELETE FROM calculation_runs WHERE id=?", (run_id,))
