"""MD Dönüştürücü birim, gerçek MarkItDown dönüşüm ve arayüz duman testleri."""

from __future__ import annotations

import os
from pathlib import Path
import zipfile

from markitdown import MarkItDown
import openpyxl
from pptx import Presentation
import pytest

from md_converter.converter import (
    FileEntry,
    collect_supported_files,
    convert_single_file,
    format_file_size,
    resolve_output_path,
)
from md_converter.formats import (
    ALL_SUPPORTED_EXTENSIONS,
    FORMAT_CATEGORIES,
    build_file_dialog_filter,
    is_supported_file,
)


def _create_minimal_docx(path: Path, text: str) -> None:
    """Mammoth/MarkItDown tarafından okunabilen minimal geçerli OOXML .docx paketi."""
    content_types = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/word/document.xml" '
        'ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
        '</Types>'
    )
    rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
        'Target="word/document.xml"/>'
        '</Relationships>'
    )
    document = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        f'<w:body><w:p><w:r><w:t>{text}</w:t></w:r></w:p></w:body>'
        '</w:document>'
    )
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", rels)
        zf.writestr("word/document.xml", document)


def _create_minimal_pdf(path: Path, text: str) -> None:
    """pdfminer/pdfplumber tarafından okunabilen minimal geçerli PDF 1.4 belgesi."""
    escaped = text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
    stream = f"BT /F1 16 Tf 72 720 Td ({escaped}) Tj ET\n".encode("latin-1")

    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        (
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
            b"/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>"
        ),
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        b"<< /Length " + str(len(stream)).encode("ascii") + b" >>\nstream\n" + stream + b"endstream",
    ]

    buf = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for i, obj in enumerate(objects, start=1):
        offsets.append(len(buf))
        buf.extend(f"{i} 0 obj\n".encode("ascii"))
        buf.extend(obj)
        buf.extend(b"\nendobj\n")

    xref_pos = len(buf)
    buf.extend(f"xref\n0 {len(objects) + 1}\n".encode("ascii"))
    buf.extend(b"0000000000 65535 f \n")
    for off in offsets[1:]:
        buf.extend(f"{off:010d} 00000 n \n".encode("ascii"))

    buf.extend(
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode(
            "ascii"
        )
    )
    path.write_bytes(bytes(buf))


@pytest.fixture(scope="module")
def md_engine() -> MarkItDown:
    return MarkItDown()


def test_supported_extensions_and_filter() -> None:
    assert is_supported_file(Path("rapor.PDF"))
    assert is_supported_file(Path("belge.docx"))
    assert is_supported_file(Path("tablo.xlsx"))
    assert is_supported_file(Path("sunum.pptx"))
    assert not is_supported_file(Path("program.exe"))
    assert not is_supported_file(Path("uzantisiz"))

    flt = build_file_dialog_filter()
    assert "Desteklenen Tüm Dosyalar" in flt
    assert "*.pdf" in flt
    assert "*.docx" in flt
    assert "Tüm Dosyalar (*.*)" in flt


def test_collect_supported_files_and_deduplication(tmp_path: Path) -> None:
    root = tmp_path / "ornekler"
    sub = root / "alt"
    sub.mkdir(parents=True)

    f_pdf = root / "a.pdf"
    f_pdf.write_bytes(b"pdf")
    f_exe = root / "bad.exe"
    f_exe.write_bytes(b"exe")
    f_sub = sub / "b.csv"
    f_sub.write_text("col1,col2\n1,2\n", encoding="utf-8")

    # Alt klasörler kapalı
    entries_shallow, skipped_shallow = collect_supported_files([root], include_subfolders=False)
    assert [e.source_path for e in entries_shallow] == [f_pdf]
    assert skipped_shallow == [f_exe]

    # Alt klasörler açık + aynı dosya tekrar verilirse tekilleştirilmeli
    entries_deep, skipped_deep = collect_supported_files([root, f_pdf], include_subfolders=True)
    assert {e.source_path for e in entries_deep} == {f_pdf, f_sub}
    assert len(entries_deep) == 2
    assert skipped_deep == [f_exe]


def test_resolve_output_path_options(tmp_path: Path) -> None:
    src_root = tmp_path / "kaynak"
    nested = src_root / "2026"
    nested.mkdir(parents=True)
    src_file = nested / "not.txt"
    src_file.write_text("merhaba", encoding="utf-8")
    out_dir = tmp_path / "ciktilar"

    entry = FileEntry(source_path=src_file, base_dir=src_root)

    # Klasör yapısını koru
    p1 = resolve_output_path(
        entry, out_dir, save_next_to_source=False, preserve_structure=True, overwrite=False
    )
    assert p1 == out_dir / "kaynak" / "2026" / "not.md"

    # Çakışma durumunda _1 eki
    p1.write_text("eski", encoding="utf-8")
    p2 = resolve_output_path(
        entry, out_dir, save_next_to_source=False, preserve_structure=True, overwrite=False
    )
    assert p2 == out_dir / "kaynak" / "2026" / "not_1.md"

    # Üzerine yaz açıkken aynı yol
    p3 = resolve_output_path(
        entry, out_dir, save_next_to_source=False, preserve_structure=True, overwrite=True
    )
    assert p3 == p1

    # Kaynakla aynı klasör
    p_src = resolve_output_path(
        entry, out_dir, save_next_to_source=True, preserve_structure=True, overwrite=False
    )
    assert p_src == nested / "not.md"


def test_format_file_size() -> None:
    assert format_file_size(512) == "512 B"
    assert format_file_size(2048) == "2.0 KB"
    assert format_file_size(3 * 1024 * 1024) == "3.0 MB"


def test_convert_html(md_engine: MarkItDown, tmp_path: Path) -> None:
    src = tmp_path / "sayfa.html"
    src.write_text(
        "<html><body><h1>Ana Baslik</h1><ul><li>Madde Bir</li><li>Madde Iki</li></ul></body></html>",
        encoding="utf-8",
    )
    out_dir = tmp_path / "out"
    res = convert_single_file(md_engine, FileEntry(src), out_dir)
    assert res.success, res.error
    assert res.output_path is not None and res.output_path.exists()
    content = res.output_path.read_text(encoding="utf-8")
    assert "Ana Baslik" in content
    assert "Madde Bir" in content


def test_convert_csv(md_engine: MarkItDown, tmp_path: Path) -> None:
    src = tmp_path / "veri.csv"
    src.write_text("Ad,Puan\nAli,90\nAyse,95\n", encoding="utf-8")
    res = convert_single_file(md_engine, FileEntry(src), tmp_path / "out")
    assert res.success, res.error
    content = res.output_path.read_text(encoding="utf-8")
    assert "Ali" in content
    assert "Ayse" in content
    assert "95" in content


def test_convert_xlsx(md_engine: MarkItDown, tmp_path: Path) -> None:
    src = tmp_path / "tablo.xlsx"
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Satislar"
    ws.append(["Urun", "Adet"])
    ws.append(["Kalem", 12])
    wb.save(src)

    res = convert_single_file(md_engine, FileEntry(src), tmp_path / "out")
    assert res.success, res.error
    content = res.output_path.read_text(encoding="utf-8")
    assert "Kalem" in content
    assert "12" in content


def test_convert_pptx(md_engine: MarkItDown, tmp_path: Path) -> None:
    src = tmp_path / "sunum.pptx"
    prs = Presentation()
    slide = prs.slides.add_slide(prs.slide_layouts[0])
    slide.shapes.title.text = "Sunum Basligi"
    slide.placeholders[1].text = "Alt aciklama metni"
    prs.save(src)

    res = convert_single_file(md_engine, FileEntry(src), tmp_path / "out")
    assert res.success, res.error
    content = res.output_path.read_text(encoding="utf-8")
    assert "Sunum Basligi" in content
    assert "Alt aciklama metni" in content


def test_convert_docx(md_engine: MarkItDown, tmp_path: Path) -> None:
    src = tmp_path / "belge.docx"
    _create_minimal_docx(src, "Merhaba Word Dunyasi")

    res = convert_single_file(md_engine, FileEntry(src), tmp_path / "out")
    assert res.success, res.error
    content = res.output_path.read_text(encoding="utf-8")
    assert "Merhaba Word Dunyasi" in content


def test_convert_pdf(md_engine: MarkItDown, tmp_path: Path) -> None:
    src = tmp_path / "dokuman.pdf"
    _create_minimal_pdf(src, "Merhaba PDF Belgesi")

    res = convert_single_file(md_engine, FileEntry(src), tmp_path / "out")
    assert res.success, res.error
    content = res.output_path.read_text(encoding="utf-8")
    assert "Merhaba PDF Belgesi" in content


def test_convert_zip(md_engine: MarkItDown, tmp_path: Path) -> None:
    src = tmp_path / "arsiv.zip"
    with zipfile.ZipFile(src, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("ic_not.html", "<h1>Arsiv Icindeki Baslik</h1>")

    res = convert_single_file(md_engine, FileEntry(src), tmp_path / "out")
    assert res.success, res.error
    content = res.output_path.read_text(encoding="utf-8")
    assert "Arsiv Icindeki Baslik" in content


def test_gui_smoke_offscreen(tmp_path: Path) -> None:
    os.environ["QT_QPA_PLATFORM"] = "offscreen"
    from PySide6.QtWidgets import QApplication, QLabel
    from md_converter.ui import MainWindow

    app = QApplication.instance() or QApplication([])
    settings_path = tmp_path / "settings.json"
    window = MainWindow(settings_path=settings_path)

    # Sağ panel tüm format kategorilerini ve uzantıları göstermeli
    labels_text = {lbl.text() for lbl in window.findChildren(QLabel)}
    for cat in FORMAT_CATEGORIES:
        assert cat.title in labels_text
    for ext in ALL_SUPPORTED_EXTENSIONS:
        assert ext in labels_text

    # Dosya ekleme ve temizleme
    sample = tmp_path / "ornek.html"
    sample.write_text("<p>Test</p>", encoding="utf-8")
    ignored = tmp_path / "yoksay.bin"
    ignored.write_bytes(b"\x00\x01")

    added, skipped = window.add_paths([sample, ignored])
    assert added == 1
    assert skipped == 1
    assert window.queue_table.rowCount() == 1

    window.clear_queue()
    assert window.queue_table.rowCount() == 0

    window.close()
    app.processEvents()
