"""Kalıcı kullanıcı ayarları ve boyut sınırlı hata günlüğü."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime
import json
import os
from pathlib import Path

APP_DIR_NAME = "MDDonusturucu"
SETTINGS_FILENAME = "settings.json"
ERROR_LOG_FILENAME = "error.log"
MAX_LOG_BYTES = 256 * 1024  # 256 KB


def get_app_data_dir() -> Path:
    appdata = os.environ.get("APPDATA")
    if appdata:
        return Path(appdata) / APP_DIR_NAME
    return Path.home() / f".{APP_DIR_NAME.lower()}"


def get_default_output_dir() -> Path:
    documents = Path.home() / "Documents"
    if documents.exists():
        return documents / "MD_Ciktilar"
    return Path.cwd() / "output"


def get_error_log_path() -> Path:
    return get_app_data_dir() / ERROR_LOG_FILENAME


@dataclass
class AppSettings:
    output_dir: str
    save_next_to_source: bool = False
    overwrite_existing: bool = False
    include_subfolders: bool = True
    preserve_folder_structure: bool = True

    @classmethod
    def default(cls) -> "AppSettings":
        return cls(output_dir=str(get_default_output_dir()))


def load_settings(settings_path: Path | None = None) -> AppSettings:
    """Kayıtlı ayarları okur; dosya yoksa veya bozuksa varsayılanları döner."""
    target = settings_path or (get_app_data_dir() / SETTINGS_FILENAME)
    defaults = AppSettings.default()
    if not target.is_file():
        return defaults
    try:
        raw = json.loads(target.read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            return defaults
        output_dir = raw.get("output_dir")
        if not isinstance(output_dir, str) or not output_dir.strip():
            output_dir = defaults.output_dir
        return AppSettings(
            output_dir=output_dir,
            save_next_to_source=bool(raw.get("save_next_to_source", defaults.save_next_to_source)),
            overwrite_existing=bool(raw.get("overwrite_existing", defaults.overwrite_existing)),
            include_subfolders=bool(raw.get("include_subfolders", defaults.include_subfolders)),
            preserve_folder_structure=bool(
                raw.get("preserve_folder_structure", defaults.preserve_folder_structure)
            ),
        )
    except (OSError, ValueError, TypeError):
        return defaults


def save_settings(settings: AppSettings, settings_path: Path | None = None) -> None:
    """Ayarları UTF-8 JSON olarak güvenli biçimde kaydeder."""
    target = settings_path or (get_app_data_dir() / SETTINGS_FILENAME)
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(
            json.dumps(asdict(settings), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    except OSError:
        pass


def append_error_log(message: str, log_path: Path | None = None) -> Path:
    """Hata mesajını boyut sınırı (256 KB) koruyarak günlük dosyasına yazar."""
    target = log_path or get_error_log_path()
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        entry = f"[{timestamp}] {message.rstrip()}\n"
        encoded_entry = entry.encode("utf-8", errors="replace")

        if target.exists() and target.stat().st_size + len(encoded_entry) > MAX_LOG_BYTES:
            existing = target.read_bytes()
            keep_bytes = max(0, MAX_LOG_BYTES // 2 - len(encoded_entry))
            trimmed = existing[-keep_bytes:] if keep_bytes else b""
            # Kesme sonrası ilk tam satırdan devam et
            newline_idx = trimmed.find(b"\n")
            if newline_idx != -1:
                trimmed = trimmed[newline_idx + 1 :]
            target.write_bytes(trimmed + encoded_entry)
        else:
            with target.open("ab") as f:
                f.write(encoded_entry)
    except OSError:
        pass
    return target
