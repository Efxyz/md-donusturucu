"""PySide6 tabanlı modern Türkçe MD Dönüştürücü arayüzü."""

from __future__ import annotations

import os
from pathlib import Path
import subprocess
import sys
from typing import Optional

from PySide6.QtCore import QObject, QPoint, QRect, QSize, Qt, QThread, Signal
from PySide6.QtGui import QColor, QDragEnterEvent, QDropEvent, QIcon
from PySide6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QDialog,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLayout,
    QLayoutItem,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPlainTextEdit,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QSplitter,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from . import APP_NAME, APP_VERSION
from .converter import (
    ConversionResult,
    FileEntry,
    _normalize_key,
    collect_supported_files,
    convert_single_file,
    format_file_size,
)
from .formats import (
    ALL_SUPPORTED_EXTENSIONS,
    FORMAT_CATEGORIES,
    FormatCategory,
    build_file_dialog_filter,
    get_markitdown_version,
)
from .settings import AppSettings, load_settings, save_settings

STATUS_WAITING = "Bekliyor"
STATUS_CONVERTING = "Dönüştürülüyor..."
STATUS_DONE = "Tamamlandı"
STATUS_ERROR = "Hata"

COLOR_WAITING = "#94a3b8"
COLOR_CONVERTING = "#60a5fa"
COLOR_DONE = "#22c55e"
COLOR_ERROR = "#ef4444"

STYLESHEET = """
QMainWindow, QDialog {
    background-color: #0f172a;
    color: #e2e8f0;
    font-family: "Segoe UI", "Inter", sans-serif;
    font-size: 13px;
}
QWidget {
    color: #e2e8f0;
}
QLabel#appTitle {
    font-size: 20px;
    font-weight: 700;
    color: #f8fafc;
}
QLabel#appSubtitle {
    font-size: 12px;
    color: #94a3b8;
}
QLabel#sectionTitle {
    font-size: 14px;
    font-weight: 600;
    color: #f1f5f9;
}
QLabel#mutedLabel {
    font-size: 12px;
    color: #94a3b8;
}
QFrame#dropZone {
    background-color: #162238;
    border: 2px dashed #3b82f6;
    border-radius: 12px;
}
QFrame#dropZone[dragActive="true"] {
    background-color: #1e3a5f;
    border: 2px solid #60a5fa;
}
QFrame#dropZone:hover {
    background-color: #1a2a47;
    border-color: #60a5fa;
}
QLabel#dropTitle {
    font-size: 14px;
    font-weight: 600;
    color: #f8fafc;
}
QLabel#dropHint {
    font-size: 12px;
    color: #94a3b8;
}
QFrame#panelCard {
    background-color: #1e293b;
    border: 1px solid #334155;
    border-radius: 10px;
}
QFrame#categoryCard {
    background-color: #0f172a;
    border: 1px solid #334155;
    border-radius: 8px;
}
QLabel#categoryTitle {
    font-size: 13px;
    font-weight: 600;
    color: #f8fafc;
}
QLabel#categoryDesc {
    font-size: 11px;
    color: #94a3b8;
}
QLabel#extBadge {
    background-color: #1e293b;
    border: 1px solid #475569;
    border-radius: 5px;
    padding: 2px 7px;
    font-size: 11px;
    font-weight: 600;
    color: #cbd5e1;
}
QTableWidget {
    background-color: #111c30;
    alternate-background-color: #152238;
    border: 1px solid #334155;
    border-radius: 8px;
    gridline-color: #243248;
    selection-background-color: #1e3a5f;
    selection-color: #f8fafc;
}
QTableWidget::item {
    padding: 5px 8px;
}
QHeaderView::section {
    background-color: #1e293b;
    color: #cbd5e1;
    border: none;
    border-bottom: 1px solid #334155;
    padding: 7px 8px;
    font-weight: 600;
    font-size: 12px;
}
QLineEdit {
    background-color: #0f172a;
    border: 1px solid #475569;
    border-radius: 6px;
    padding: 6px 10px;
    color: #f1f5f9;
}
QLineEdit:focus {
    border-color: #3b82f6;
}
QLineEdit:disabled {
    background-color: #162032;
    color: #64748b;
    border-color: #334155;
}
QPushButton {
    background-color: #1e293b;
    border: 1px solid #475569;
    border-radius: 7px;
    padding: 6px 13px;
    color: #f1f5f9;
    font-weight: 500;
}
QPushButton:hover {
    background-color: #2b3b54;
    border-color: #64748b;
}
QPushButton:pressed {
    background-color: #172033;
}
QPushButton:disabled {
    background-color: #162032;
    border-color: #2a364a;
    color: #64748b;
}
QPushButton#primaryButton {
    background-color: #2563eb;
    border: 1px solid #3b82f6;
    color: #ffffff;
    font-weight: 600;
    padding: 8px 20px;
}
QPushButton#primaryButton:hover {
    background-color: #3b82f6;
}
QPushButton#primaryButton:pressed {
    background-color: #1d4ed8;
}
QPushButton#primaryButton:disabled {
    background-color: #1e3a5f;
    border-color: #254673;
    color: #7c97bb;
}
QPushButton#dangerButton {
    background-color: #7f1d1d;
    border: 1px solid #991b1b;
    color: #fee2e2;
    font-weight: 600;
    padding: 8px 16px;
}
QPushButton#dangerButton:hover {
    background-color: #991b1b;
}
QPushButton#dangerButton:disabled {
    background-color: #1e293b;
    border-color: #334155;
    color: #64748b;
}
QCheckBox {
    spacing: 6px;
    color: #cbd5e1;
    font-size: 12px;
}
QCheckBox::indicator {
    width: 15px;
    height: 15px;
    border-radius: 4px;
    border: 1px solid #475569;
    background-color: #0f172a;
}
QCheckBox::indicator:checked {
    background-color: #2563eb;
    border-color: #3b82f6;
}
QProgressBar {
    background-color: #1e293b;
    border: 1px solid #334155;
    border-radius: 6px;
    height: 16px;
    text-align: center;
    font-size: 11px;
    color: #f8fafc;
}
QProgressBar::chunk {
    background-color: #3b82f6;
    border-radius: 5px;
}
QScrollArea {
    border: none;
    background-color: transparent;
}
QPlainTextEdit {
    background-color: #0b1220;
    border: 1px solid #334155;
    border-radius: 8px;
    padding: 10px;
    color: #e2e8f0;
    font-family: "Cascadia Code", "Consolas", monospace;
    font-size: 12px;
}
QSplitter::handle {
    background-color: #1e293b;
    width: 2px;
}
"""


class FlowLayout(QLayout):
    """Rozet/etiketleri genişliğe göre alt satıra saran düzen."""

    def __init__(self, parent: QWidget | None = None, margin: int = 0, spacing: int = 5) -> None:
        super().__init__(parent)
        self.setContentsMargins(margin, margin, margin, margin)
        self._items: list[QLayoutItem] = []
        self._spacing = spacing

    def addItem(self, item: QLayoutItem) -> None:
        self._items.append(item)

    def count(self) -> int:
        return len(self._items)

    def itemAt(self, index: int) -> QLayoutItem | None:
        if 0 <= index < len(self._items):
            return self._items[index]
        return None

    def takeAt(self, index: int) -> QLayoutItem | None:
        if 0 <= index < len(self._items):
            return self._items.pop(index)
        return None

    def expandingDirections(self) -> Qt.Orientation:
        return Qt.Orientation(0)

    def hasHeightForWidth(self) -> bool:
        return True

    def heightForWidth(self, width: int) -> int:
        return self._do_layout(QRect(0, 0, width, 0), test_only=True)

    def setGeometry(self, rect: QRect) -> None:
        super().setGeometry(rect)
        self._do_layout(rect, test_only=False)

    def sizeHint(self) -> QSize:
        return self.minimumSize()

    def minimumSize(self) -> QSize:
        size = QSize()
        for item in self._items:
            size = size.expandedTo(item.minimumSize())
        margins = self.contentsMargins()
        size += QSize(margins.left() + margins.right(), margins.top() + margins.bottom())
        return size

    def _do_layout(self, rect: QRect, *, test_only: bool) -> int:
        margins = self.contentsMargins()
        effective = rect.adjusted(margins.left(), margins.top(), -margins.right(), -margins.bottom())
        x = effective.x()
        y = effective.y()
        line_height = 0

        for item in self._items:
            hint = item.sizeHint()
            next_x = x + hint.width() + self._spacing
            if next_x - self._spacing > effective.right() and line_height > 0:
                x = effective.x()
                y += line_height + self._spacing
                next_x = x + hint.width() + self._spacing
                line_height = 0

            if not test_only:
                item.setGeometry(QRect(QPoint(x, y), hint))

            x = next_x
            line_height = max(line_height, hint.height())

        return y + line_height - rect.y() + margins.bottom()


class DropZone(QFrame):
    """Tıklanabilir ve sürükle-bırak vurgulu dosya/klasör bırakma alanı."""

    files_dropped = Signal(list)
    clicked = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("dropZone")
        self.setAcceptDrops(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setProperty("dragActive", False)
        self.setMinimumHeight(96)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(4)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        title = QLabel("Dosya veya klasörleri buraya sürükleyip bırakın")
        title.setObjectName("dropTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        hint = QLabel("veya bilgisayarınızdan dosya seçmek için bu alana tıklayın")
        hint.setObjectName("dropHint")
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(title)
        layout.addWidget(hint)

    def _set_drag_active(self, active: bool) -> None:
        self.setProperty("dragActive", active)
        self.style().unpolish(self)
        self.style().polish(self)

    def dragEnterEvent(self, event: QDragEnterEvent) -> None:
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            self._set_drag_active(True)
        else:
            event.ignore()

    def dragLeaveEvent(self, event) -> None:  # noqa: N802
        self._set_drag_active(False)
        super().dragLeaveEvent(event)

    def dropEvent(self, event: QDropEvent) -> None:
        self._set_drag_active(False)
        urls = event.mimeData().urls()
        paths = [Path(url.toLocalFile()) for url in urls if url.isLocalFile()]
        if paths:
            self.files_dropped.emit(paths)
            event.acceptProposedAction()
        else:
            event.ignore()

    def mouseReleaseEvent(self, event) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()
        super().mouseReleaseEvent(event)


class MarkdownPreviewDialog(QDialog):
    """Dönüştürülen Markdown çıktısını hızlıca inceleme penceresi."""

    def __init__(self, result: ConversionResult, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._output_path = result.output_path
        title_name = result.output_path.name if result.output_path else result.source_path.name
        self.setWindowTitle(f"Markdown Önizleme — {title_name}")
        self.resize(820, 560)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(10)

        if result.output_path is not None:
            path_label = QLabel(str(result.output_path))
            path_label.setObjectName("mutedLabel")
            path_label.setWordWrap(True)
            layout.addWidget(path_label)

        editor = QPlainTextEdit()
        editor.setReadOnly(True)
        editor.setPlainText(result.markdown_preview or "(İçerik boş)")
        layout.addWidget(editor, 1)

        btn_row = QHBoxLayout()
        btn_row.addStretch(1)

        open_file_btn = QPushButton("Dosyayı Aç")
        open_file_btn.setEnabled(self._output_path is not None and self._output_path.exists())
        open_file_btn.clicked.connect(self._open_file)
        btn_row.addWidget(open_file_btn)

        reveal_btn = QPushButton("Klasörde Göster")
        reveal_btn.setEnabled(self._output_path is not None and self._output_path.exists())
        reveal_btn.clicked.connect(self._reveal_in_explorer)
        btn_row.addWidget(reveal_btn)

        close_btn = QPushButton("Kapat")
        close_btn.clicked.connect(self.accept)
        btn_row.addWidget(close_btn)

        layout.addLayout(btn_row)

    def _open_file(self) -> None:
        if self._output_path and self._output_path.exists():
            _open_path(self._output_path)

    def _reveal_in_explorer(self) -> None:
        if self._output_path and self._output_path.exists():
            _reveal_path(self._output_path)


class ConversionWorker(QObject):
    """MarkItDown dönüşümlerini arka plan iş parçacığında sırayla yürütür."""

    file_started = Signal(int)
    file_finished = Signal(int, object)  # index, ConversionResult
    progress = Signal(int, int)  # completed, total
    finished_all = Signal(int, int, bool)  # ok_count, error_count, cancelled

    def __init__(
        self,
        jobs: list[tuple[int, FileEntry]],
        output_dir: Path,
        *,
        save_next_to_source: bool,
        preserve_structure: bool,
        overwrite: bool,
    ) -> None:
        super().__init__()
        self._jobs = jobs
        self._output_dir = output_dir
        self._save_next_to_source = save_next_to_source
        self._preserve_structure = preserve_structure
        self._overwrite = overwrite
        self._cancel_requested = False

    def request_cancel(self) -> None:
        self._cancel_requested = True

    def run(self) -> None:
        from markitdown import MarkItDown

        total = len(self._jobs)
        ok_count = 0
        error_count = 0
        cancelled = False

        try:
            md_engine = MarkItDown()
        except Exception as exc:
            for idx, (_, entry) in enumerate(self._jobs, start=1):
                err = ConversionResult(
                    source_path=entry.source_path,
                    output_path=None,
                    success=False,
                    error=f"MarkItDown motoru başlatılamadı: {exc}",
                )
                error_count += 1
                self.file_finished.emit(self._jobs[idx - 1][0], err)
                self.progress.emit(idx, total)
            self.finished_all.emit(ok_count, error_count, False)
            return

        for completed, (row_index, entry) in enumerate(self._jobs, start=1):
            if self._cancel_requested:
                cancelled = True
                break
            self.file_started.emit(row_index)
            result = convert_single_file(
                md_engine,
                entry,
                self._output_dir,
                save_next_to_source=self._save_next_to_source,
                preserve_structure=self._preserve_structure,
                overwrite=self._overwrite,
            )
            if result.success:
                ok_count += 1
            else:
                error_count += 1
            self.file_finished.emit(row_index, result)
            self.progress.emit(completed, total)

        self.finished_all.emit(ok_count, error_count, cancelled)


def _open_path(path: Path) -> None:
    if sys.platform.startswith("win"):
        os.startfile(str(path))  # type: ignore[attr-defined]
    elif sys.platform == "darwin":
        subprocess.Popen(["open", str(path)])
    else:
        subprocess.Popen(["xdg-open", str(path)])


def _reveal_path(path: Path) -> None:
    if sys.platform.startswith("win"):
        subprocess.Popen(["explorer", "/select,", str(path)])
    else:
        _open_path(path.parent)


class MainWindow(QMainWindow):
    """Ana uygulama penceresi."""

    def __init__(self, icon_path: Optional[Path] = None, settings_path: Optional[Path] = None) -> None:
        super().__init__()
        self._settings_path = settings_path
        self._settings: AppSettings = load_settings(self._settings_path)
        self._entries: list[FileEntry] = []
        self._entry_keys: set[str] = set()
        self._results: dict[int, ConversionResult] = {}

        self._worker_thread: Optional[QThread] = None
        self._worker: Optional[ConversionWorker] = None
        self._is_converting = False

        self.setWindowTitle(f"{APP_NAME} — Microsoft MarkItDown")
        self.setMinimumSize(1040, 680)
        self.resize(1180, 740)
        self.setAcceptDrops(True)
        self.setStyleSheet(STYLESHEET)
        if icon_path and icon_path.exists():
            self.setWindowIcon(QIcon(str(icon_path)))

        self._build_ui()
        self._apply_settings_to_ui()
        self._update_controls_state()

    def _build_ui(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)
        root_layout = QHBoxLayout(central)
        root_layout.setContentsMargins(14, 14, 14, 14)
        root_layout.setSpacing(12)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setChildrenCollapsible(False)
        root_layout.addWidget(splitter)

        left_widget = self._build_left_panel()
        right_widget = self._build_formats_panel()

        splitter.addWidget(left_widget)
        splitter.addWidget(right_widget)
        splitter.setStretchFactor(0, 68)
        splitter.setStretchFactor(1, 32)
        splitter.setSizes([800, 350])

    def _build_left_panel(self) -> QWidget:
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 6, 0)
        layout.setSpacing(10)

        # Üst başlık
        header = QVBoxLayout()
        header.setSpacing(2)
        title = QLabel(APP_NAME)
        title.setObjectName("appTitle")
        subtitle = QLabel(
            "PDF, Word, Excel, PowerPoint ve daha fazla dosyayı tek tıkla Markdown (.md) formatına dönüştürün."
        )
        subtitle.setObjectName("appSubtitle")
        subtitle.setWordWrap(True)
        header.addWidget(title)
        header.addWidget(subtitle)
        layout.addLayout(header)

        # Sürükle & Bırak alanı
        self.drop_zone = DropZone()
        self.drop_zone.files_dropped.connect(self.add_paths)
        self.drop_zone.clicked.connect(self._choose_files)
        layout.addWidget(self.drop_zone)

        # Kuyruk butonları
        actions_row = QHBoxLayout()
        actions_row.setSpacing(8)
        self.add_files_btn = QPushButton("Dosya Ekle")
        self.add_files_btn.clicked.connect(self._choose_files)
        self.add_folder_btn = QPushButton("Klasör Ekle")
        self.add_folder_btn.clicked.connect(self._choose_folder)
        self.remove_selected_btn = QPushButton("Seçileni Kaldır")
        self.remove_selected_btn.clicked.connect(self._remove_selected)
        self.clear_list_btn = QPushButton("Listeyi Temizle")
        self.clear_list_btn.clicked.connect(self.clear_queue)
        self.preview_btn = QPushButton("Önizle")
        self.preview_btn.clicked.connect(self._preview_selected)

        actions_row.addWidget(self.add_files_btn)
        actions_row.addWidget(self.add_folder_btn)
        actions_row.addWidget(self.remove_selected_btn)
        actions_row.addWidget(self.clear_list_btn)
        actions_row.addStretch(1)
        actions_row.addWidget(self.preview_btn)
        layout.addLayout(actions_row)

        # Dosya kuyruğu tablosu
        self.queue_table = QTableWidget(0, 5)
        self.queue_table.setHorizontalHeaderLabels(["Dosya Adı", "Tür", "Boyut", "Durum", "Çıktı"])
        self.queue_table.setAlternatingRowColors(True)
        self.queue_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.queue_table.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.queue_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.queue_table.verticalHeader().setVisible(False)
        self.queue_table.setShowGrid(True)

        header_view = self.queue_table.horizontalHeader()
        header_view.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header_view.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header_view.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header_view.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        header_view.setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)

        self.queue_table.cellDoubleClicked.connect(self._on_row_double_clicked)
        self.queue_table.itemSelectionChanged.connect(self._update_controls_state)
        layout.addWidget(self.queue_table, 1)

        # Çıktı klasörü kartı
        out_card = QFrame()
        out_card.setObjectName("panelCard")
        out_layout = QVBoxLayout(out_card)
        out_layout.setContentsMargins(12, 10, 12, 10)
        out_layout.setSpacing(8)

        out_label = QLabel("Çıktı Klasörü")
        out_label.setObjectName("sectionTitle")
        out_layout.addWidget(out_label)

        out_path_row = QHBoxLayout()
        out_path_row.setSpacing(8)
        self.output_dir_edit = QLineEdit()
        self.output_dir_edit.setPlaceholderText("Dönüştürülen .md dosyalarının kaydedileceği klasör")
        self.output_dir_edit.editingFinished.connect(self._save_current_settings)

        self.select_output_btn = QPushButton("Klasör Seç...")
        self.select_output_btn.clicked.connect(self._choose_output_dir)

        self.open_output_btn = QPushButton("Klasörü Aç")
        self.open_output_btn.clicked.connect(self._open_output_dir)

        out_path_row.addWidget(self.output_dir_edit, 1)
        out_path_row.addWidget(self.select_output_btn)
        out_path_row.addWidget(self.open_output_btn)
        out_layout.addLayout(out_path_row)

        opts_row = QHBoxLayout()
        opts_row.setSpacing(14)
        self.include_subfolders_cb = QCheckBox("Alt klasörleri tara")
        self.preserve_structure_cb = QCheckBox("Klasör yapısını koru")
        self.save_next_to_source_cb = QCheckBox("Kaynakla aynı klasöre kaydet")
        self.overwrite_cb = QCheckBox("Üzerine yaz")

        for cb in (
            self.include_subfolders_cb,
            self.preserve_structure_cb,
            self.save_next_to_source_cb,
            self.overwrite_cb,
        ):
            cb.toggled.connect(self._on_option_changed)
            opts_row.addWidget(cb)
        opts_row.addStretch(1)
        out_layout.addLayout(opts_row)

        layout.addWidget(out_card)

        # Alt işlem çubuğu
        bottom_row = QHBoxLayout()
        bottom_row.setSpacing(10)

        progress_col = QVBoxLayout()
        progress_col.setSpacing(4)
        self.status_label = QLabel("Hazır — dosya ekleyerek başlayın.")
        self.status_label.setObjectName("mutedLabel")
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        progress_col.addWidget(self.status_label)
        progress_col.addWidget(self.progress_bar)

        self.stop_btn = QPushButton("Durdur")
        self.stop_btn.setObjectName("dangerButton")
        self.stop_btn.clicked.connect(self._cancel_conversion)

        self.convert_btn = QPushButton("MD'ye Dönüştür")
        self.convert_btn.setObjectName("primaryButton")
        self.convert_btn.clicked.connect(self._start_conversion)

        bottom_row.addLayout(progress_col, 1)
        bottom_row.addWidget(self.stop_btn)
        bottom_row.addWidget(self.convert_btn)
        layout.addLayout(bottom_row)

        return panel

    def _build_formats_panel(self) -> QWidget:
        card = QFrame()
        card.setObjectName("panelCard")
        card.setMinimumWidth(290)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        header = QLabel("Desteklenen Dosya Türleri")
        header.setObjectName("sectionTitle")
        layout.addWidget(header)

        summary = QLabel(
            f"Toplam {len(ALL_SUPPORTED_EXTENSIONS)} uzantı yerel olarak tanınır ve kuyruğa eklenir."
        )
        summary.setObjectName("mutedLabel")
        summary.setWordWrap(True)
        layout.addWidget(summary)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll_content = QWidget()
        scroll_content.setStyleSheet("background-color: transparent;")
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setContentsMargins(0, 0, 4, 0)
        scroll_layout.setSpacing(8)

        for category in FORMAT_CATEGORIES:
            scroll_layout.addWidget(self._create_category_card(category))

        scroll_layout.addStretch(1)
        scroll.setWidget(scroll_content)
        layout.addWidget(scroll, 1)

        # Motor bilgi kartı
        info_card = QFrame()
        info_card.setObjectName("categoryCard")
        info_layout = QVBoxLayout(info_card)
        info_layout.setContentsMargins(10, 8, 10, 8)
        info_layout.setSpacing(2)

        version_text = get_markitdown_version()
        engine_label = QLabel(f"Motor: Microsoft MarkItDown v{version_text}")
        engine_label.setStyleSheet("font-size: 12px; font-weight: 600; color: #e2e8f0;")
        repo_label = QLabel("Kaynak: github.com/microsoft/markitdown")
        repo_label.setObjectName("mutedLabel")
        app_ver_label = QLabel(f"{APP_NAME} v{APP_VERSION}")
        app_ver_label.setStyleSheet("font-size: 11px; color: #64748b;")

        info_layout.addWidget(engine_label)
        info_layout.addWidget(repo_label)
        info_layout.addWidget(app_ver_label)
        layout.addWidget(info_card)

        return card

    def _create_category_card(self, category: FormatCategory) -> QFrame:
        frame = QFrame()
        frame.setObjectName("categoryCard")
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(10, 9, 10, 9)
        layout.setSpacing(5)

        title_row = QHBoxLayout()
        title_row.setSpacing(6)
        dot = QLabel("●")
        dot.setStyleSheet(f"color: {category.accent_color}; font-size: 12px;")
        dot.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        title = QLabel(category.title)
        title.setObjectName("categoryTitle")
        title_row.addWidget(dot)
        title_row.addWidget(title, 1)
        layout.addLayout(title_row)

        desc = QLabel(category.description)
        desc.setObjectName("categoryDesc")
        desc.setWordWrap(True)
        layout.addWidget(desc)

        badges_container = QWidget()
        badges_container.setStyleSheet("background-color: transparent;")
        flow = FlowLayout(badges_container, margin=0, spacing=5)
        for ext in category.extensions:
            badge = QLabel(ext)
            badge.setObjectName("extBadge")
            flow.addWidget(badge)
        layout.addWidget(badges_container)

        return frame

    def _apply_settings_to_ui(self) -> None:
        self.output_dir_edit.setText(self._settings.output_dir)
        self.include_subfolders_cb.setChecked(self._settings.include_subfolders)
        self.preserve_structure_cb.setChecked(self._settings.preserve_folder_structure)
        self.save_next_to_source_cb.setChecked(self._settings.save_next_to_source)
        self.overwrite_cb.setChecked(self._settings.overwrite_existing)
        self._sync_output_controls_enabled()

    def _sync_output_controls_enabled(self) -> None:
        use_source = self.save_next_to_source_cb.isChecked()
        can_edit = not self._is_converting and not use_source
        self.output_dir_edit.setEnabled(can_edit)
        self.select_output_btn.setEnabled(can_edit)
        self.open_output_btn.setEnabled(not use_source)
        self.preserve_structure_cb.setEnabled(not self._is_converting and not use_source)

    def _on_option_changed(self) -> None:
        self._sync_output_controls_enabled()
        self._save_current_settings()

    def _save_current_settings(self) -> None:
        output_text = self.output_dir_edit.text().strip() or self._settings.output_dir
        self._settings = AppSettings(
            output_dir=output_text,
            save_next_to_source=self.save_next_to_source_cb.isChecked(),
            overwrite_existing=self.overwrite_cb.isChecked(),
            include_subfolders=self.include_subfolders_cb.isChecked(),
            preserve_folder_structure=self.preserve_structure_cb.isChecked(),
        )
        save_settings(self._settings, self._settings_path)

    def _update_controls_state(self) -> None:
        has_items = len(self._entries) > 0
        selected_rows = self._selected_row_indices()
        has_selection = len(selected_rows) > 0
        has_preview = any(row in self._results and self._results[row].success for row in selected_rows)

        self.add_files_btn.setEnabled(not self._is_converting)
        self.add_folder_btn.setEnabled(not self._is_converting)
        self.drop_zone.setEnabled(not self._is_converting)
        self.remove_selected_btn.setEnabled(not self._is_converting and has_selection)
        self.clear_list_btn.setEnabled(not self._is_converting and has_items)
        self.include_subfolders_cb.setEnabled(not self._is_converting)
        self.save_next_to_source_cb.setEnabled(not self._is_converting)
        self.overwrite_cb.setEnabled(not self._is_converting)
        self.preview_btn.setEnabled(has_preview)
        self.convert_btn.setEnabled(not self._is_converting and has_items)
        self.stop_btn.setEnabled(self._is_converting)
        self._sync_output_controls_enabled()

    def _selected_row_indices(self) -> list[int]:
        return sorted({index.row() for index in self.queue_table.selectedIndexes()})

    # --- Sürükle & Bırak (pencerenin tamamında) ---
    def dragEnterEvent(self, event: QDragEnterEvent) -> None:
        if not self._is_converting and event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            event.ignore()

    def dropEvent(self, event: QDropEvent) -> None:
        if self._is_converting:
            event.ignore()
            return
        paths = [Path(url.toLocalFile()) for url in event.mimeData().urls() if url.isLocalFile()]
        if paths:
            self.add_paths(paths)
            event.acceptProposedAction()
        else:
            event.ignore()

    # --- Dosya ve klasör ekleme ---
    def _choose_files(self) -> None:
        if self._is_converting:
            return
        selected, _ = QFileDialog.getOpenFileNames(
            self,
            "Dönüştürülecek Dosyaları Seçin",
            "",
            build_file_dialog_filter(),
        )
        if selected:
            self.add_paths([Path(p) for p in selected])

    def _choose_folder(self) -> None:
        if self._is_converting:
            return
        folder = QFileDialog.getExistingDirectory(self, "Dosya İçeren Klasörü Seçin")
        if folder:
            self.add_paths([Path(folder)])

    def _choose_output_dir(self) -> None:
        current = self.output_dir_edit.text().strip()
        folder = QFileDialog.getExistingDirectory(self, "Çıktı Klasörünü Seçin", current)
        if folder:
            self.output_dir_edit.setText(folder)
            self._save_current_settings()

    def _open_output_dir(self) -> None:
        target = Path(self.output_dir_edit.text().strip() or self._settings.output_dir)
        target.mkdir(parents=True, exist_ok=True)
        _open_path(target)

    def add_paths(self, paths: list[Path]) -> tuple[int, int]:
        """Dosya/klasör listesini tarar, desteklenenleri kuyruğa ekler."""
        entries, skipped = collect_supported_files(
            paths,
            include_subfolders=self.include_subfolders_cb.isChecked(),
        )

        added = 0
        for entry in entries:
            key = _normalize_key(entry.source_path)
            if key in self._entry_keys:
                continue
            self._entry_keys.add(key)
            self._entries.append(entry)
            self._append_table_row(entry)
            added += 1

        if added and skipped:
            self.status_label.setText(
                f"{added} dosya eklendi, desteklenmeyen {len(skipped)} dosya atlandı. "
                f"Toplam: {len(self._entries)}"
            )
        elif added:
            self.status_label.setText(f"{added} dosya eklendi. Toplam: {len(self._entries)}")
        elif skipped:
            self.status_label.setText(
                f"Desteklenmeyen {len(skipped)} dosya atlandı. Sağ panelden türleri kontrol edin."
            )
        else:
            self.status_label.setText("Eklenecek yeni desteklenen dosya bulunamadı.")

        self._update_controls_state()
        return added, len(skipped)

    def _append_table_row(self, entry: FileEntry) -> None:
        row = self.queue_table.rowCount()
        self.queue_table.insertRow(row)

        name_item = QTableWidgetItem(entry.source_path.name)
        name_item.setToolTip(str(entry.source_path))

        ext_item = QTableWidgetItem(entry.source_path.suffix.lower() or "-")
        ext_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

        try:
            size_text = format_file_size(entry.source_path.stat().st_size)
        except OSError:
            size_text = "-"
        size_item = QTableWidgetItem(size_text)
        size_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

        status_item = QTableWidgetItem(STATUS_WAITING)
        status_item.setForeground(QColor(COLOR_WAITING))
        status_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

        output_item = QTableWidgetItem("-")

        self.queue_table.setItem(row, 0, name_item)
        self.queue_table.setItem(row, 1, ext_item)
        self.queue_table.setItem(row, 2, size_item)
        self.queue_table.setItem(row, 3, status_item)
        self.queue_table.setItem(row, 4, output_item)

    def _remove_selected(self) -> None:
        if self._is_converting:
            return
        rows = self._selected_row_indices()
        if not rows:
            return
        for row in reversed(rows):
            removed = self._entries.pop(row)
            self._entry_keys.discard(_normalize_key(removed.source_path))
            self.queue_table.removeRow(row)

        # Sonuç indekslerini temizle / kaydır
        new_results: dict[int, ConversionResult] = {}
        row_set = set(rows)
        for old_idx, res in self._results.items():
            if old_idx in row_set:
                continue
            shift = sum(1 for r in rows if r < old_idx)
            new_results[old_idx - shift] = res
        self._results = new_results

        self.status_label.setText(f"Kuyrukta {len(self._entries)} dosya kaldı.")
        self._update_controls_state()

    def clear_queue(self) -> None:
        if self._is_converting:
            return
        self._entries.clear()
        self._entry_keys.clear()
        self._results.clear()
        self.queue_table.setRowCount(0)
        self.progress_bar.setValue(0)
        self.status_label.setText("Liste temizlendi.")
        self._update_controls_state()

    # --- Önizleme ---
    def _on_row_double_clicked(self, row: int, _column: int) -> None:
        result = self._results.get(row)
        if result and result.success:
            dialog = MarkdownPreviewDialog(result, self)
            dialog.exec()

    def _preview_selected(self) -> None:
        for row in self._selected_row_indices():
            result = self._results.get(row)
            if result and result.success:
                dialog = MarkdownPreviewDialog(result, self)
                dialog.exec()
                return

    # --- Dönüştürme ---
    def _start_conversion(self) -> None:
        if self._is_converting or not self._entries:
            return

        save_next_to_source = self.save_next_to_source_cb.isChecked()
        output_text = self.output_dir_edit.text().strip()
        if not save_next_to_source and not output_text:
            QMessageBox.warning(
                self,
                "Çıktı Klasörü Gerekli",
                "Lütfen bir çıktı klasörü seçin veya 'Kaynakla aynı klasöre kaydet' seçeneğini işaretleyin.",
            )
            return

        output_dir = Path(output_text) if output_text else Path.cwd()
        self._save_current_settings()

        jobs: list[tuple[int, FileEntry]] = list(enumerate(self._entries))
        for row, _ in jobs:
            self._set_row_status(row, STATUS_WAITING, COLOR_WAITING, "-")
        self._results.clear()

        self._is_converting = True
        self.progress_bar.setRange(0, len(jobs))
        self.progress_bar.setValue(0)
        self.status_label.setText(f"0 / {len(jobs)} dosya dönüştürülüyor...")
        self._update_controls_state()

        self._worker_thread = QThread(self)
        self._worker = ConversionWorker(
            jobs,
            output_dir,
            save_next_to_source=save_next_to_source,
            preserve_structure=self.preserve_structure_cb.isChecked(),
            overwrite=self.overwrite_cb.isChecked(),
        )
        self._worker.moveToThread(self._worker_thread)

        self._worker_thread.started.connect(self._worker.run)
        self._worker.file_started.connect(self._on_file_started)
        self._worker.file_finished.connect(self._on_file_finished)
        self._worker.progress.connect(self._on_progress)
        self._worker.finished_all.connect(self._on_finished_all)
        self._worker.finished_all.connect(self._worker_thread.quit)
        self._worker_thread.finished.connect(self._cleanup_worker)

        self._worker_thread.start()

    def _cancel_conversion(self) -> None:
        if self._worker is not None:
            self._worker.request_cancel()
            self.stop_btn.setEnabled(False)
            self.status_label.setText("İptal isteniyor, mevcut dosya tamamlanınca duracak...")

    def _set_row_status(self, row: int, status_text: str, color: str, output_text: str, tooltip: str = "") -> None:
        status_item = self.queue_table.item(row, 3)
        if status_item:
            status_item.setText(status_text)
            status_item.setForeground(QColor(color))
            status_item.setToolTip(tooltip)

        output_item = self.queue_table.item(row, 4)
        if output_item:
            output_item.setText(output_text)
            output_item.setToolTip(tooltip or output_text)

    def _on_file_started(self, row: int) -> None:
        self._set_row_status(row, STATUS_CONVERTING, COLOR_CONVERTING, "...")

    def _on_file_finished(self, row: int, result: ConversionResult) -> None:
        self._results[row] = result
        if result.success and result.output_path is not None:
            self._set_row_status(
                row,
                STATUS_DONE,
                COLOR_DONE,
                result.output_path.name,
                str(result.output_path),
            )
        else:
            err_msg = result.error or "Bilinmeyen hata."
            self._set_row_status(row, STATUS_ERROR, COLOR_ERROR, err_msg, err_msg)

    def _on_progress(self, completed: int, total: int) -> None:
        self.progress_bar.setValue(completed)
        self.status_label.setText(f"{completed} / {total} dosya işlendi...")

    def _on_finished_all(self, ok_count: int, error_count: int, cancelled: bool) -> None:
        self._is_converting = False
        if cancelled:
            self.status_label.setText(
                f"Durduruldu — {ok_count} başarılı, {error_count} hatalı."
            )
        else:
            self.status_label.setText(
                f"Tamamlandı — {ok_count} başarılı, {error_count} hatalı."
            )
        self._update_controls_state()

    def _cleanup_worker(self) -> None:
        if self._worker is not None:
            self._worker.deleteLater()
            self._worker = None
        if self._worker_thread is not None:
            self._worker_thread.deleteLater()
            self._worker_thread = None

    def closeEvent(self, event) -> None:  # noqa: N802
        self._save_current_settings()
        if self._worker is not None:
            self._worker.request_cancel()
        if self._worker_thread is not None and self._worker_thread.isRunning():
            self._worker_thread.quit()
            self._worker_thread.wait(3000)
        super().closeEvent(event)
