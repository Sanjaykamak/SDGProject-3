from __future__ import annotations

import json
from datetime import datetime
from io import BytesIO, StringIO
from pathlib import Path

import pandas as pd
from fastapi import HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.config.settings import PROJECT_DATA_DIR, UPLOADS_DIR, settings
from app.database.models import DataUpload, UploadedRecord


REQUIRED_ANY = {"crop", "temperature", "humidity", "soil_moisture"}
MAX_PREVIEW = 25


def demo_dataset_frame() -> pd.DataFrame:
    path = PROJECT_DATA_DIR / "synthetic_cropguard_dataset.csv"
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path)


def dataset_stats(db: Session) -> dict:
    df = demo_dataset_frame()
    uploads = db.query(DataUpload).order_by(DataUpload.uploaded_at.desc()).limit(20).all()
    user_rows = db.query(UploadedRecord).count()
    numeric = df.select_dtypes(include="number")
    stats = {}
    if not numeric.empty:
        desc = numeric.describe().to_dict()
        stats = {col: {k: float(v) if pd.notna(v) else None for k, v in vals.items()} for col, vals in desc.items()}
    preview = df.head(MAX_PREVIEW).to_dict(orient="records") if not df.empty else []
    missing = int(df.isna().sum().sum()) if not df.empty else 0
    return {
        "dataset_name": "AI CropGuard Synthetic Demonstration Dataset",
        "label": "SYNTHETIC DEMONSTRATION DATA",
        "source": "DEMO DATA",
        "records": int(len(df)),
        "columns": int(df.shape[1]) if not df.empty else 0,
        "column_names": list(df.columns) if not df.empty else [],
        "missing_values": missing,
        "statistics": stats,
        "preview": preview,
        "user_upload_records": user_rows,
        "uploads": [
            {
                "id": u.id,
                "filename": u.filename,
                "records": u.records,
                "columns": u.columns,
                "source_type": u.source_type,
                "status": u.status,
                "notes": u.notes,
                "uploaded_at": u.uploaded_at.isoformat() if u.uploaded_at else None,
            }
            for u in uploads
        ],
        "disclaimer": (
            "Demo data is synthetic and generated for this prototype. "
            "Uploaded files are stored as USER DATA and are not mixed into model training unless retraining is run."
        ),
    }


async def handle_upload(db: Session, file: UploadFile) -> dict:
    filename = file.filename or "upload.csv"
    if not filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files are accepted.")
    raw = await file.read()
    if len(raw) > settings.max_upload_bytes:
        raise HTTPException(status_code=400, detail="File exceeds the 5 MB limit.")
    if not raw:
        raise HTTPException(status_code=400, detail="The uploaded file is empty.")
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise HTTPException(status_code=400, detail="Could not decode the file as UTF-8 CSV.")
    try:
        df = pd.read_csv(StringIO(text))
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"CSV could not be parsed: {exc}")
    if df.empty:
        raise HTTPException(status_code=400, detail="CSV contains no data rows.")
    cols = {c.strip().lower() for c in df.columns}
    if not REQUIRED_ANY.issubset(cols) and len(REQUIRED_ANY.intersection(cols)) < 2:
        raise HTTPException(
            status_code=400,
            detail=(
                "CSV is missing required agricultural columns. "
                "Include at least two of: crop, temperature, humidity, soil_moisture."
            ),
        )
    df = df.replace({pd.NA: None})
    df = df.where(pd.notnull(df), None)
    missing_before = int(pd.read_csv(StringIO(text)).isna().sum().sum())
    numeric_cols = df.select_dtypes(include="number").columns
    for col in numeric_cols:
        df[col] = df[col].fillna(df[col].median() if df[col].notna().any() else 0)

    dest = UPLOADS_DIR / f"{datetime.utcnow().strftime('%Y%m%d%H%M%S')}_{filename}"
    dest.write_bytes(raw)

    upload = DataUpload(
        filename=filename,
        records=int(len(df)),
        columns=int(df.shape[1]),
        source_type="USER",
        status="accepted",
        notes=f"Missing values filled where possible ({missing_before} originally missing).",
        uploaded_at=datetime.utcnow(),
    )
    db.add(upload)
    db.commit()
    db.refresh(upload)
    for rec in df.head(500).to_dict(orient="records"):
        db.add(
            UploadedRecord(
                upload_id=upload.id,
                payload_json=json.dumps(rec, default=str),
                source_type="USER",
            )
        )
    db.commit()
    return {
        "status": "accepted",
        "source_type": "USER DATA",
        "filename": filename,
        "records": int(len(df)),
        "columns": int(df.shape[1]),
        "missing_values_original": missing_before,
        "preview": df.head(12).to_dict(orient="records"),
        "note": "Uploaded data is stored as USER DATA and is not treated as official agricultural survey data.",
    }
