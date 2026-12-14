"""Load MESA matrices and match them to clinical records."""
from pathlib import Path
import csv
import hashlib
import io
import os
import zipfile

import numpy as np
import pandas as pd


def input_paths():
    downloads = Path.home() / "Downloads"
    archive = Path(os.environ.get("MESA_DATA_ZIP", downloads / "processed_data_202312.zip")).expanduser()
    clinical = Path(os.environ.get("MESA_CLINICAL_XLSX", downloads / "13073_2023_1280_MOESM1_ESM.xlsx")).expanduser()
    for path in (archive, clinical):
        if not path.is_file():
            raise FileNotFoundError(f"Missing input: {path}. See README and set MESA_DATA_ZIP / MESA_CLINICAL_XLSX.")
    return archive, clinical


def file_digest(path, algorithm="sha256"):
    digest = hashlib.new(algorithm)
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def disease_labels(series):
    clean = series.astype("string").str.strip().str.lower().str.replace("_", "-", regex=False)
    result = clean.map({"cancer": 1, "non-cancer": 0})
    if result.isna().any():
        raise ValueError(f"Missing or unexpected disease labels: {series[result.isna()].tolist()}")
    return result.astype(int)


def read_clinical(book, sheet, normalise_ids=False):
    table = pd.read_excel(book, sheet_name=sheet, header=1)
    table.columns = table.columns.astype(str).str.strip()
    table = table.dropna(subset=["Sample ID"]).copy()
    table["original_sample_id"] = table["Sample ID"]
    table["Sample ID"] = table["Sample ID"].astype(str).str.strip()
    if normalise_ids:
        table["Sample ID"] = table["Sample ID"].str.replace("_", "-", regex=False)
    if not table["Sample ID"].is_unique:
        raise ValueError(f"Duplicate clinical IDs after normalisation in {sheet}")
    return table.set_index("Sample ID")


def read_matrix(archive, name):
    # Validate headers before pandas can rename duplicate sample IDs.
    with archive.open(name) as stream:
        header = next(csv.reader(io.TextIOWrapper(stream, encoding="utf-8-sig"), delimiter="\t"))
    ids = pd.Index(header[1:])
    if not ids.is_unique or (ids.astype(str).str.strip() == "").any():
        raise ValueError(f"Duplicate or empty raw sample IDs: {name}")
    with archive.open(name) as stream:
        table = pd.read_csv(stream, sep="\t", index_col=0)
    if not table.index.is_unique or table.index.isna().any():
        raise ValueError(f"Duplicate or missing feature IDs: {name}")
    table = table.apply(pd.to_numeric, errors="raise")
    if np.isinf(table.to_numpy()).any():
        raise ValueError(f"Infinite values: {name}")
    return table


def read_pair(archive, folder, stem):
    return {
        group: read_matrix(archive, f"processed_data/{folder}/{stem.format(group=group)}")
        for group in ("Cancer", "Non-Cancer")
    }


def make_xy(pair):
    a, b = pair["Cancer"], pair["Non-Cancer"]
    if not a.index.equals(b.index):
        raise ValueError("Case/control feature identity or order differs")
    X = pd.concat([a, b], axis=1).T
    if not X.index.is_unique:
        raise ValueError("Sample IDs overlap across case/control files")
    y = pd.Series([1] * a.shape[1] + [0] * b.shape[1], index=X.index, name="cancer_status")
    return X, y


def align_clinical(X, y, clinical):
    missing = X.index.difference(clinical.index)
    if len(missing):
        raise ValueError(f"Missing clinical records: {missing.tolist()}")
    aligned = clinical.loc[X.index].copy()
    if not disease_labels(aligned["Disease Status"]).eq(y).all():
        raise ValueError("Clinical disease status disagrees with file labels")
    return aligned


def audit_summary(X, label):
    values = X.to_numpy()
    return {
        "dataset": label, "samples": X.shape[0], "features": X.shape[1],
        "missing_pct": float(100 * X.isna().sum().sum() / X.size),
        "minimum": float(np.nanmin(values)), "maximum": float(np.nanmax(values)),
        "all_missing_features": int(X.isna().all(axis=0).sum()),
    }


def load_data():
    archive_path, clinical_path = input_paths()
    with zipfile.ZipFile(archive_path) as archive:
        bad = archive.testzip()
        if bad is not None:
            raise ValueError(f"Archive CRC failure: {bad}")
        c1 = read_pair(archive, "Cohort 1", "Cohort1_colon.{group}.siteMethyRatio.tsv")
        c2 = read_pair(archive, "Cohort 2", "Cohort2_colon.{group}.siteMethyRatio.tsv")
        f31 = read_pair(archive, "Cohort 3", "Cohort3.1.{group}.commonR.siteMethyRatio.tsv")
        f32 = read_pair(archive, "Cohort 3", "Cohort3.2.{group}.commonR.siteMethyRatio.tsv")
    X1, y1 = make_xy(c1)
    X2, y2 = make_xy(c2)
    Xdev, ydev = make_xy(f31)
    Xpool, ypool = make_xy(f32)
    with pd.ExcelFile(clinical_path) as book:
        clinical1 = align_clinical(X1, y1, read_clinical(book, "Table S2"))
        clinical2 = align_clinical(X2, y2, read_clinical(book, "Table S3", normalise_ids=True))
        s4 = read_clinical(book, "Table S4")
        panels = {sheet: pd.read_excel(book, sheet_name=sheet, header=1) for sheet in ("Table S5", "Table S7")}
    # Archive subset names disagree with S4; clinical membership defines the split.
    eval_ids = s4.index[s4["Sub-cohort"].astype(str).str.strip().eq("Cohort3.1")]
    if X1.shape != (130, 193461) or X2.shape != (332, 12018):
        raise ValueError("Unexpected v2 cohort dimensions; audit the input version")
    if Xdev.shape != (130, 20083) or Xpool.shape != (175, 20083) or len(eval_ids) != 142:
        raise ValueError("Unexpected common-coordinate dimensions; do not guess cohort identities")
    if set(Xdev.index) != set(X1.index):
        raise ValueError("Common-coordinate development IDs differ from Cohort 1")
    Xdev, ydev = Xdev.loc[X1.index], ydev.loc[X1.index]
    if not ydev.eq(y1).all() or not Xdev.columns.equals(Xpool.columns):
        raise ValueError("Common-coordinate labels/features do not match")
    if not eval_ids.isin(Xpool.index).all() or len(Xdev.index.intersection(Xpool.index)):
        raise ValueError("Missing evaluation IDs or development/pool ID overlap")
    Xeval, yeval = Xpool.loc[eval_ids].copy(), ypool.loc[eval_ids].copy()
    eval_clinical = align_clinical(Xeval, yeval, s4)
    if yeval.value_counts().to_dict() != {0: 100, 1: 42}:
        raise ValueError("Unexpected evaluation case/control counts")
    extra_ids = Xpool.index.difference(eval_ids)
    if len(extra_ids) != 33 or not ypool.loc[extra_ids].eq(0).all():
        raise ValueError("Unexpected composition of excluded extra controls")
    manifest_parts = []
    for name, X, y, role in [
        ("file_3.1", Xdev, ydev, "development"),
        ("file_3.2", Xpool, ypool, "pool"),
    ]:
        part = pd.DataFrame({"sample_id": X.index, "file_subset": name, "label": y.to_numpy(), "role": role})
        if role == "pool":
            part["role"] = np.where(part["sample_id"].isin(eval_ids), "evaluation", "excluded_extra_control")
        part["clinical_subcohort"] = part["sample_id"].map(s4["Sub-cohort"])
        manifest_parts.append(part)
    return dict(
        X1=X1, y1=y1, X2=X2, y2=y2, Xdev=Xdev, ydev=ydev,
        Xeval=Xeval, yeval=yeval, clinical1=clinical1, clinical2=clinical2,
        eval_clinical=eval_clinical, s4=s4, panels=panels,
        split_manifest=pd.concat(manifest_parts, ignore_index=True),
        inputs={"archive": archive_path, "clinical": clinical_path},
    )
