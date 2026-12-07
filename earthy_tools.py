"""Portable, validated JSON backups for Earthy's local SQLite notebook."""
from __future__ import annotations

import json
import math
import sqlite3
from datetime import date
from pathlib import Path

FIELDS = ("observed_on","common_name","category","habitat","location","latitude","longitude","notes","is_favorite")


def export_backup(db: sqlite3.Connection, path: Path) -> int:
    rows = [dict(zip(FIELDS, row)) for row in db.execute(f"SELECT {','.join(FIELDS)} FROM observations ORDER BY observed_on,id")]
    data = {"format": "earthy-backup", "version": 2, "observations": rows}
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return len(rows)


def _validated(item: object) -> tuple:
    if not isinstance(item, dict): raise ValueError("Cada observação precisa ser um objeto JSON.")
    values=[]
    for key in FIELDS:
        if key not in item: raise ValueError(f"Campo ausente: {key}")
        values.append(item[key])
    day,name,category,habitat,location,lat,lon,notes,favorite=values
    try: date.fromisoformat(day)
    except (TypeError,ValueError): raise ValueError("Data inválida no backup.") from None
    if not all(isinstance(x,str) and len(x)<=10000 for x in (name,category,habitat,location,notes)) or not name.strip():
        raise ValueError("Texto inválido ou extenso demais no backup.")
    if (lat is None)!=(lon is None): raise ValueError("Coordenadas incompletas no backup.")
    if lat is not None:
        if any(isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x) for x in (lat,lon)) or not (-90<=lat<=90 and -180<=lon<=180):
            raise ValueError("Coordenadas inválidas no backup.")
    if favorite not in (0,1): raise ValueError("Favorito inválido no backup.")
    return tuple(values)


def import_backup(db: sqlite3.Connection, path: Path) -> int:
    if path.stat().st_size > 10_000_000: raise ValueError("O backup excede 10 MB.")
    try: data=json.loads(path.read_text(encoding="utf-8"))
    except (UnicodeError,json.JSONDecodeError): raise ValueError("Arquivo JSON inválido.") from None
    if not isinstance(data,dict) or data.get("format")!="earthy-backup" or data.get("version")!=2 or not isinstance(data.get("observations"),list):
        raise ValueError("Formato de backup incompatível.")
    if len(data["observations"])>50000: raise ValueError("O backup tem registros demais.")
    validated=[_validated(item) for item in data["observations"]]
    existing={tuple(row) for row in db.execute(f"SELECT {','.join(FIELDS)} FROM observations")}
    added=0
    for values in validated:
        if values in existing: continue
        db.execute(f"INSERT INTO observations ({','.join(FIELDS)}) VALUES ({','.join('?' for _ in FIELDS)})",values)
        existing.add(values);added+=1
    return added
