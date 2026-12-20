"""Dosya toplama, çıktı yolu çözümleme ve MarkItDown dönüştürme çekirdeği."""

from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path
from typing import Iterable, Optional

from markitdown import MarkItDown

from .formats import is_supported_file

PREVIEW_CHAR_LIMIT = 200_000


@dataclass(frozen=True)
class FileEntry:
    source_path: Path
    base_dir: Optional[Path] = None


@dataclass(frozen=True)
class ConversionResult:
    source_path: Path
    output_path: Optional[Path]
    success: bool
    error: Optional[str] = None
    markdown_preview: str = ""


def _normalize_key(path: Path) -> str:
    return os.path.normcase(str(path.resolve()))


def collect_supported_files(
    paths: Iterable[Path],
    include_subfolders: bool = True,
) -> tuple[list[FileEntry], list[Path]]:
    """Verilen dosya ve klasörleri tarayarak desteklenenleri ve atlananları ayırır."""
    entries: list[FileEntry] = []
    skipped_unsupported: list[Path] = []
    seen_files: set[str] = set()

    def _register_file(file_path: Path, base_dir: Optional[Path]) -> None:
        key = _normalize_key(file_path)
        if key in seen_files:
            return
        seen_files.add(key)
        if is_supported_file(file_path):
            entries.append(FileEntry(source_path=file_path, base_dir=base_dir))
        else:
            skipped_unsupported.append(file_path)

    for raw_path in paths:
        path = Path(raw_path)
        if not path.exists():
            continue
        if path.is_file():
            _register_file(path, None)
        elif path.is_dir():
            iterator = path.rglob("*") if include_subfolders else path.glob("*")
            found = sorted((p for p in iterator if p.is_file()), key=lambda p: str(p).lower())
            for file_path in found:
                _register_file(file_path, path)

    return entries, skipped_unsupported


def resolve_output_path(
    entry: FileEntry,
    output_dir: Path,
    *,
    save_next_to_source: bool,
    preserve_structure: bool,
    overwrite: bool,
) -> Path:
    """Hedef .md dosyasının yolunu hesaplar, üst klasörleri oluşturur ve çakışmayı önler."""
    stem = entry.source_path.stem
    if save_next_to_source:
        target_dir = entry.source_path.parent
    elif preserve_structure and entry.base_dir is not None:
        try:
            rel_parent = entry.source_path.resolve().parent.relative_to(entry.base_dir.resolve())
            target_dir = output_dir / entry.base_dir.name / rel_parent
        except ValueError:
            target_dir = output_dir
    else:
        target_dir = output_dir

    target_dir.mkdir(parents=True, exist_ok=True)
    candidate = target_dir / f"{stem}.md"

    if overwrite or not candidate.exists():
        return candidate

    counter = 1
    while True:
        numbered = target_dir / f"{stem}_{counter}.md"
        if not numbered.exists():
            return numbered
        counter += 1


def _translate_error(exc: Exception) -> str:
    name = type(exc).__name__
    msg = str(exc).strip()
    lower = msg.lower()

    if isinstance(exc, FileNotFoundError):
        return "Kaynak dosya bulunamadı."
    if isinstance(exc, PermissionError):
        return "Dosyaya erişim veya yazma izni yok."
    if "password" in lower or "encrypt" in lower:
        return "Dosya şifreli olduğu için dönüştürülemedi."
    if name == "MissingDependencyException":
        return f"Bu format için eksik bağımlılık var: {msg}"
    if name == "UnsupportedFormatException":
        return "Bu dosya formatı MarkItDown tarafından desteklenmiyor."
    if name == "FileConversionException":
        return f"Dosya içeriği dönüştürülemedi: {msg or 'Bozuk veya desteklenmeyen içerik.'}"
    if msg:
        return f"Dönüştürme hatası ({name}): {msg}"
    return f"Dönüştürme hatası ({name})."


def convert_single_file(
    md_engine: MarkItDown,
    entry: FileEntry,
    output_dir: Path,
    *,
    save_next_to_source: bool = False,
    preserve_structure: bool = True,
    overwrite: bool = False,
) -> ConversionResult:
    """Tek bir yerel dosyayı MarkItDown ile .md formatına dönüştürüp diske yazar."""
    if not entry.source_path.is_file():
        return ConversionResult(
            source_path=entry.source_path,
            output_path=None,
            success=False,
            error="Kaynak dosya bulunamadı.",
        )

    try:
        raw_result = md_engine.convert_local(str(entry.source_path))
        markdown_text = getattr(raw_result, "markdown", None)
        if markdown_text is None:
            markdown_text = ""

        out_path = resolve_output_path(
            entry,
            output_dir,
            save_next_to_source=save_next_to_source,
            preserve_structure=preserve_structure,
            overwrite=overwrite,
        )
        out_path.write_text(markdown_text, encoding="utf-8")

        preview = markdown_text[:PREVIEW_CHAR_LIMIT]
        return ConversionResult(
            source_path=entry.source_path,
            output_path=out_path,
            success=True,
            markdown_preview=preview,
        )
    except Exception as exc:
        return ConversionResult(
            source_path=entry.source_path,
            output_path=None,
            success=False,
            error=_translate_error(exc),
        )


def format_file_size(size_bytes: int) -> str:
    """Bayt cinsinden dosya boyutunu okunabilir Türkçe birime çevirir."""
    if size_bytes < 1024:
        return f"{size_bytes} B"
    if size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    if size_bytes < 1024 * 1024 * 1024:
        return f"{size_bytes / (1024 * 1024):.1f} MB"
    return f"{size_bytes / (1024 * 1024 * 1024):.2f} GB"
