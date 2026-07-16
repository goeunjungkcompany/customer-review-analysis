from __future__ import annotations

from pathlib import Path

import pandas as pd

SKIP_SHEET_KEYWORDS = ("설명", "readme", "guide", "metadata", "meta")


def list_sheets(path: str | Path) -> list[str]:
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix in (".xlsx", ".xls"):
        return pd.ExcelFile(path).sheet_names
    if suffix == ".csv":
        return ["default"]
    raise ValueError(f"지원하지 않는 파일 형식입니다: {suffix}")


def load_raw_sheet(path: str | Path, sheet: str | None = None) -> pd.DataFrame:
    path = Path(path)
    suffix = path.suffix.lower()

    if suffix in (".xlsx", ".xls"):
        excel = pd.ExcelFile(path)
        sheet_name = sheet or _pick_best_sheet(excel)
        return pd.read_excel(path, sheet_name=sheet_name, header=None)

    if suffix == ".csv":
        for encoding in ("utf-8-sig", "utf-8", "cp949", "euc-kr"):
            try:
                return pd.read_csv(path, header=None, encoding=encoding)
            except UnicodeDecodeError:
                continue
        raise ValueError(f"CSV 인코딩을 확인할 수 없습니다: {path}")

    raise ValueError(f"지원하지 않는 파일 형식입니다: {suffix}")


def _pick_best_sheet(excel: pd.ExcelFile) -> str:
    candidates: list[tuple[int, str]] = []

    for name in excel.sheet_names:
        lower = name.lower()
        if any(keyword in lower for keyword in SKIP_SHEET_KEYWORDS):
            continue

        df = pd.read_excel(excel, sheet_name=name, header=None)
        if df.empty or df.shape[0] < 2:
            continue

        score = df.shape[0] * max(df.shape[1], 1)
        candidates.append((score, name))

    if not candidates:
        return excel.sheet_names[0]

    candidates.sort(reverse=True)
    return candidates[0][1]


def detect_header_row(raw_df: pd.DataFrame, max_scan: int = 10) -> int | None:
    from .column_mapper import COLUMN_SYNONYMS, _normalize_header

    best_row = None
    best_score = 0.0

    scan_limit = min(max_scan, len(raw_df))
    for row_idx in range(scan_limit):
        row = raw_df.iloc[row_idx]
        score = 0.0
        for cell in row:
            if pd.isna(cell):
                continue
            normalized = _normalize_header(str(cell))
            for synonyms in COLUMN_SYNONYMS.values():
                if normalized in synonyms:
                    score += 1.0
                    break

        if score > best_score:
            best_score = score
            best_row = row_idx

    return best_row if best_score >= 1.0 else None


def load_dataframe(
    path: str | Path,
    sheet: str | None = None,
    header_row: int | None = None,
) -> tuple[pd.DataFrame, str]:
    raw = load_raw_sheet(path, sheet=sheet)
    sheet_name = sheet or (_pick_best_sheet(pd.ExcelFile(path)) if Path(path).suffix.lower() in (".xlsx", ".xls") else "default")

    if header_row is None:
        header_row = detect_header_row(raw)

    if header_row is not None:
        headers = [_clean_header(value) for value in raw.iloc[header_row].tolist()]
        df = raw.iloc[header_row + 1 :].copy()
        df.columns = _make_unique_headers(headers)
        df = df.reset_index(drop=True)
    else:
        df = raw.copy()
        df.columns = [f"column_{idx + 1}" for idx in range(df.shape[1])]

    df = df.dropna(how="all").reset_index(drop=True)
    return df, sheet_name


def _clean_header(value: object) -> str:
    if pd.isna(value):
        return ""
    return str(value).strip()


def _make_unique_headers(headers: list[str]) -> list[str]:
    seen: dict[str, int] = {}
    unique: list[str] = []

    for header in headers:
        base = header or "unnamed"
        count = seen.get(base, 0)
        if count == 0:
            unique.append(base)
        else:
            unique.append(f"{base}_{count + 1}")
        seen[base] = count + 1

    return unique
