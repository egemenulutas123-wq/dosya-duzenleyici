"""
Dosya Düzenleyici — Birim Testler
"""

import pytest
import tempfile
from pathlib import Path
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.organizer import clean_filename, get_category, find_duplicates, organize_folder


# ── İsim Temizleme ────────────────────────────────
class TestCleanFilename:
    def test_bosluk_alt_cizgi(self):
        assert clean_filename("benim dosyam") == "benim_dosyam"

    def test_turkce_karakter(self):
        assert clean_filename("çöp kutusu") == "cop_kutusu"

    def test_ozel_karakter_kaldir(self):
        assert clean_filename("dosya!@#.txt") == "dosya.txt"

    def test_kucuk_harf(self):
        assert clean_filename("BÜYÜK HARF") == "buyuk_harf"

    def test_coklu_bosluk(self):
        assert clean_filename("  çok   boşluk  ") == "cok_bosluk"

    def test_temiz_isim_degismez(self):
        assert clean_filename("zaten_temiz") == "zaten_temiz"


# ── Kategori Tespiti ───────────────────────────────
class TestGetCategory:
    def test_gorsel(self):
        assert "Görseller" in get_category(".jpg")

    def test_muzik(self):
        assert "Müzik" in get_category(".mp3")

    def test_kod(self):
        assert "Kod" in get_category(".py")

    def test_bilinmeyen(self):
        assert "Diğer" in get_category(".xyz")

    def test_buyuk_kucuk_harf(self):
        assert get_category(".JPG") == get_category(".jpg")


# ── Duplicate Tespiti ──────────────────────────────
class TestFindDuplicates:
    def test_duplicate_bulunur(self, tmp_path):
        content = b"ayni icerik"
        (tmp_path / "a.txt").write_bytes(content)
        (tmp_path / "b.txt").write_bytes(content)
        dupes = find_duplicates(tmp_path)
        assert len(dupes) == 1
        assert len(list(dupes.values())[0]) == 2

    def test_farkli_dosya_duplicate_degil(self, tmp_path):
        (tmp_path / "a.txt").write_bytes(b"icerik 1")
        (tmp_path / "b.txt").write_bytes(b"icerik 2")
        dupes = find_duplicates(tmp_path)
        assert len(dupes) == 0

    def test_bos_klasor(self, tmp_path):
        assert find_duplicates(tmp_path) == {}


# ── Klasör Düzenleme ───────────────────────────────
class TestOrganizeFolder:
    def test_dosya_tasindi(self, tmp_path):
        (tmp_path / "foto.jpg").write_bytes(b"img")
        stats = organize_folder(tmp_path, dry_run=False)
        moved = list(tmp_path.rglob("foto.jpg"))
        assert len(moved) == 1
        assert "Görseller" in str(moved[0])

    def test_dry_run_tasimaz(self, tmp_path):
        (tmp_path / "foto.jpg").write_bytes(b"img")
        organize_folder(tmp_path, dry_run=True)
        assert (tmp_path / "foto.jpg").exists()

    def test_istatistik_donus(self, tmp_path):
        (tmp_path / "a.jpg").write_bytes(b"img")
        (tmp_path / "b.mp3").write_bytes(b"audio")
        stats = organize_folder(tmp_path, dry_run=False)
        assert sum(stats.values()) == 2
