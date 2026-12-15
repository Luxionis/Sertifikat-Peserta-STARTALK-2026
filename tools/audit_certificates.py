#!/usr/bin/env python3
"""Audit, safe deduplication, optional normalization, and indexing for STARTALK 2026 certificates."""

from __future__ import annotations

import argparse
import csv
import re
import shutil
from dataclasses import dataclass
from pathlib import Path

BATCH_SUBDIR = "SERTIFIKAT PESERTA STARTALK"
FILENAME_RE = re.compile(r"^(\d+)_(.+)\.pdf$", re.IGNORECASE)
BATCH_RE = re.compile(r"^Batch\s+(\d+)$")


@dataclass(frozen=True)
class CertificateEntry:
    batch: str
    batch_num: int
    number: int
    raw_name: str
    normalized_key: str
    spaceless_key: str
    path: Path
    size_bytes: int
    creation_date: str


def read_pdf_metadata(pdf_path: Path) -> tuple[bool, int, str]:
    """Return (is_valid, page_count, creation_date) from raw PDF bytes."""
    data = pdf_path.read_bytes()
    is_valid = data.startswith(b"%PDF-") and b"%%EOF" in data[-1024:]
    page_count = len(re.findall(rb"/Type\s*/Page\b", data))
    match = re.search(rb"/CreationDate\s*\(([^)]+)\)", data)
    creation_date = match.group(1).decode("ascii", errors="replace") if match else ""
    return is_valid, page_count, creation_date


def normalize_key(raw_name: str) -> str:
    """Return a canonical lowercase key preserving word spaces."""
    cleaned = raw_name.replace("’", "'").replace("_", "'")
    return re.sub(r"\s+", " ", cleaned.strip()).lower()


def spaceless_key(raw_name: str) -> str:
    """Return an alphanumeric-only lowercase key to catch spacing revisions."""
    return re.sub(r"[^a-z0-9]", "", normalize_key(raw_name))


def format_target_name(raw_name: str) -> str:
    """Normalize ALL-CAPS/lowercase names to Title Case and clean special characters."""
    cleaned = raw_name.replace("’", "'").replace("_", "'").strip()
    cleaned = re.sub(r"\s+", " ", cleaned)
    if cleaned == cleaned.upper() or cleaned == cleaned.lower():
        words = [word[0].upper() + word[1:].lower() for word in cleaned.split(" ") if word]
        return " ".join(words)
    return cleaned


def collect_batch_pdfs(batch_dir: Path) -> list[Path]:
    """Collect PDFs from either '<Batch>/SERTIFIKAT PESERTA STARTALK/' or '<Batch>/'."""
    cert_subdir = batch_dir / BATCH_SUBDIR
    files: list[Path] = []
    if cert_subdir.is_dir():
        files.extend(p for p in cert_subdir.iterdir() if p.is_file())
    files.extend(p for p in batch_dir.iterdir() if p.is_file())
    return sorted(files)


def scan_certificates(root: Path) -> tuple[list[CertificateEntry], list[tuple[Path, str]]]:
    """Scan Batch folders and return sorted entries plus any invalid PDFs."""
    entries: list[CertificateEntry] = []
    invalid_files: list[tuple[Path, str]] = []

    batch_dirs = sorted(
        (d for d in root.iterdir() if d.is_dir() and BATCH_RE.match(d.name)),
        key=lambda d: int(BATCH_RE.match(d.name).group(1)),  # type: ignore[union-attr]
    )

    for batch_dir in batch_dirs:
        batch_num = int(BATCH_RE.match(batch_dir.name).group(1))  # type: ignore[union-attr]
        for pdf_path in collect_batch_pdfs(batch_dir):
            match = FILENAME_RE.match(pdf_path.name)
            if not match:
                invalid_files.append((pdf_path, "Filename does not match '<num>_<name>.pdf'"))
                continue

            is_valid, page_count, creation_date = read_pdf_metadata(pdf_path)
            if not is_valid or page_count != 1:
                invalid_files.append((pdf_path, f"Invalid PDF (valid={is_valid}, pages={page_count})"))

            num = int(match.group(1))
            raw_name = match.group(2)
            entries.append(
                CertificateEntry(
                    batch=batch_dir.name,
                    batch_num=batch_num,
                    number=num,
                    raw_name=raw_name,
                    normalized_key=normalize_key(raw_name),
                    spaceless_key=spaceless_key(raw_name),
                    path=pdf_path,
                    size_bytes=pdf_path.stat().st_size,
                    creation_date=creation_date,
                )
            )

    entries.sort(key=lambda item: (item.batch_num, item.number))
    return entries, invalid_files


def find_duplicates(entries: list[CertificateEntry]) -> list[tuple[CertificateEntry, CertificateEntry]]:
    """Return (kept_entry, duplicate_entry) pairs; keep newer revision if spacing changed."""
    seen: dict[str, CertificateEntry] = {}
    duplicates: list[tuple[CertificateEntry, CertificateEntry]] = []
    for entry in entries:
        existing = seen.get(entry.spaceless_key)
        if existing is None:
            seen[entry.spaceless_key] = entry
            continue

        # If spacing differs (e.g. a later spelling/spacing correction), keep the newer batch/export.
        if existing.normalized_key != entry.normalized_key and entry.creation_date > existing.creation_date:
            duplicates.append((entry, existing))
            seen[entry.spaceless_key] = entry
        else:
            duplicates.append((existing, entry))
    return duplicates


def find_renames(entries: list[CertificateEntry]) -> list[tuple[CertificateEntry, Path]]:
    """Return entries whose filename needs case or special-character normalization."""
    renames: list[tuple[CertificateEntry, Path]] = []
    for entry in entries:
        target_name = f"{entry.number}_{format_target_name(entry.raw_name)}.pdf"
        if entry.path.name != target_name:
            renames.append((entry, entry.path.with_name(target_name)))
    return renames


def quarantine_duplicates(
    root: Path,
    duplicates: list[tuple[CertificateEntry, CertificateEntry]],
) -> None:
    """Move duplicate PDFs into _duplicates/<Batch>/ and append to DUPLICATES_LOG.csv."""
    quarantine_root = root / "_duplicates"
    quarantine_root.mkdir(exist_ok=True)
    log_path = quarantine_root / "DUPLICATES_LOG.csv"
    write_header = not log_path.exists() or log_path.stat().st_size == 0

    with log_path.open("a", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        if write_header:
            writer.writerow(
                [
                    "nama_peserta",
                    "kept_batch",
                    "kept_file",
                    "kept_size_bytes",
                    "quarantined_batch",
                    "quarantined_file",
                    "quarantined_size_bytes",
                    "quarantined_path",
                ]
            )
        for kept, dup in duplicates:
            dest_dir = quarantine_root / dup.batch
            dest_dir.mkdir(parents=True, exist_ok=True)
            dest_path = dest_dir / dup.path.name
            shutil.move(str(dup.path), str(dest_path))
            writer.writerow(
                [
                    kept.raw_name,
                    kept.batch,
                    kept.path.name,
                    kept.size_bytes,
                    dup.batch,
                    dup.path.name,
                    dup.size_bytes,
                    str(dest_path.relative_to(root)).replace("\\", "/"),
                ]
            )


def apply_renames(renames: list[tuple[CertificateEntry, Path]]) -> None:
    """Rename files safely on case-insensitive Windows filesystems via a temp name."""
    for entry, target_path in renames:
        if not entry.path.exists():
            continue
        if entry.path.name.lower() == target_path.name.lower():
            temp_path = entry.path.with_name(f"__tmp_rename_{entry.path.name}")
            entry.path.rename(temp_path)
            temp_path.rename(target_path)
        else:
            entry.path.rename(target_path)


def export_index(root: Path, entries: list[CertificateEntry]) -> Path:
    """Write daftar_peserta.csv indexing all active unique certificates."""
    index_path = root / "daftar_peserta.csv"
    with index_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["no_urut", "batch", "nomor_batch", "nama_peserta", "path_file", "ukuran_byte", "creation_date"])
        for idx, entry in enumerate(entries, start=1):
            rel_path = str(entry.path.relative_to(root)).replace("\\", "/")
            writer.writerow(
                [
                    idx,
                    entry.batch,
                    entry.number,
                    entry.raw_name,
                    rel_path,
                    entry.size_bytes,
                    entry.creation_date,
                ]
            )
    return index_path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="Quarantine duplicates and export index")
    parser.add_argument("--normalize", action="store_true", help="Also normalize ALL-CAPS/lowercase filenames")
    parser.add_argument("--export-index", action="store_true", help="Export daftar_peserta.csv without modifying PDFs")
    args = parser.parse_args()

    root = Path.cwd()
    entries, invalid_files = scan_certificates(root)
    duplicates = find_duplicates(entries)
    dup_paths = {dup.path for _, dup in duplicates}
    active_entries = [entry for entry in entries if entry.path not in dup_paths]
    renames = find_renames(active_entries) if args.normalize else []

    print(f"Total scanned PDFs : {len(entries)}")
    print(f"Invalid/corrupt PDFs: {len(invalid_files)}")
    print(f"Duplicate pairs    : {len(duplicates)}")
    print(f"Filename fixes     : {len(renames)}")

    for path, reason in invalid_files:
        print(f"  [INVALID] {path}: {reason}")
    for kept, dup in duplicates:
        print(f"  [DUP] KEEP {kept.batch}/{kept.path.name} <--> MOVE {dup.batch}/{dup.path.name}")
    for entry, target in renames:
        print(f"  [RENAME] {entry.batch}/{entry.path.name} -> {target.name}")

    if args.apply:
        if duplicates:
            quarantine_duplicates(root, duplicates)
        if renames:
            apply_renames(renames)
        updated_entries, _ = scan_certificates(root)
        index_path = export_index(root, updated_entries)
        print(f"Applied cleanup. Active certificates: {len(updated_entries)}. Index: {index_path.name}")
    elif args.export_index:
        index_path = export_index(root, entries)
        print(f"Exported index: {index_path.name}")

    return 1 if invalid_files else 0


if __name__ == "__main__":
    raise SystemExit(main())
