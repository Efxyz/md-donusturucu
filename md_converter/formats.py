"""Desteklenen dosya formatları için tek doğruluk kaynağı."""

from __future__ import annotations

from dataclasses import dataclass
from importlib import metadata
from pathlib import Path


@dataclass(frozen=True)
class FormatCategory:
    title: str
    description: str
    extensions: tuple[str, ...]
    accent_color: str


FORMAT_CATEGORIES: tuple[FormatCategory, ...] = (
    FormatCategory(
        title="Belgeler ve Ofis",
        description="PDF, Word, PowerPoint, Excel ve Outlook e-posta dosyaları",
        extensions=(".pdf", ".docx", ".pptx", ".xlsx", ".xls", ".msg"),
        accent_color="#3b82f6",
    ),
    FormatCategory(
        title="Web, Veri ve Metin",
        description="Web sayfaları, tablolar, yapısal veri ve düz metin",
        extensions=(".html", ".htm", ".csv", ".json", ".xml", ".txt", ".rss", ".atom"),
        accent_color="#10b981",
    ),
    FormatCategory(
        title="E-Kitap ve Kod Defteri",
        description="EPUB e-kitaplar ve Jupyter Notebook dosyaları",
        extensions=(".epub", ".ipynb"),
        accent_color="#8b5cf6",
    ),
    FormatCategory(
        title="Arşiv",
        description="Arşiv içindeki desteklenen dosyaları özyinelemeli dönüştürür",
        extensions=(".zip",),
        accent_color="#f59e0b",
    ),
    FormatCategory(
        title="Görsel ve Ses",
        description=(
            "Yerel modda EXIF/meta verisi çıkarır "
            "(ses yazıya dökme çevrimiçi servis gerektirir)"
        ),
        extensions=(
            ".jpg",
            ".jpeg",
            ".png",
            ".webp",
            ".gif",
            ".bmp",
            ".tif",
            ".tiff",
            ".mp3",
            ".wav",
            ".m4a",
        ),
        accent_color="#ec4899",
    ),
)

ALL_SUPPORTED_EXTENSIONS: frozenset[str] = frozenset(
    ext for category in FORMAT_CATEGORIES for ext in category.extensions
)


def is_supported_file(path: Path) -> bool:
    """Dosya uzantısının desteklenen yerel formatlar arasında olup olmadığını döner."""
    return path.suffix.lower() in ALL_SUPPORTED_EXTENSIONS


def build_file_dialog_filter() -> str:
    """QFileDialog için Türkçe dosya türü filtre dizgesini oluşturur."""
    all_patterns = " ".join(f"*{ext}" for ext in sorted(ALL_SUPPORTED_EXTENSIONS))
    parts = [f"Desteklenen Tüm Dosyalar ({all_patterns})"]
    for category in FORMAT_CATEGORIES:
        patterns = " ".join(f"*{ext}" for ext in category.extensions)
        parts.append(f"{category.title} ({patterns})")
    parts.append("Tüm Dosyalar (*.*)")
    return ";;".join(parts)


def get_markitdown_version() -> str:
    """Kurulu markitdown paketinin sürüm bilgisini döner."""
    try:
        return metadata.version("markitdown")
    except metadata.PackageNotFoundError:
        try:
            import markitdown  # type: ignore[import-not-found]

            return str(getattr(markitdown, "__version__", "bilinmiyor"))
        except Exception:
            return "bilinmiyor"
