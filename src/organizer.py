"""
📁 Dosya Düzenleyici & Otomasyon Aracı
Klasörleri otomatik düzenler, dosya isimlerini düzeltir, duplicate temizler.
"""

import os
import re
import shutil
import hashlib
import logging
from pathlib import Path
from datetime import datetime
from collections import defaultdict
from typing import Optional

# Renk kodları (terminal çıktısı için)
class Colors:
    GREEN  = "\033[92m"
    YELLOW = "\033[93m"
    RED    = "\033[91m"
    BLUE   = "\033[94m"
    CYAN   = "\033[96m"
    BOLD   = "\033[1m"
    RESET  = "\033[0m"

def log(msg: str, level: str = "info"):
    icons = {"info": "ℹ️", "ok": "✅", "warn": "⚠️", "err": "❌", "move": "📦"}
    colors = {
        "info": Colors.CYAN, "ok": Colors.GREEN,
        "warn": Colors.YELLOW, "err": Colors.RED, "move": Colors.BLUE
    }
    icon = icons.get(level, "•")
    color = colors.get(level, Colors.RESET)
    print(f"{color}{icon}  {msg}{Colors.RESET}")

# ──────────────────────────────────────────────────
# Dosya kategorileri
# ──────────────────────────────────────────────────
CATEGORIES = {
    "📸 Görseller":   [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".ico", ".tiff"],
    "🎵 Müzik":       [".mp3", ".wav", ".flac", ".aac", ".ogg", ".m4a", ".wma"],
    "🎬 Videolar":    [".mp4", ".avi", ".mkv", ".mov", ".wmv", ".flv", ".webm", ".m4v"],
    "📄 Belgeler":    [".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".odt", ".ods"],
    "💻 Kod":         [".py", ".js", ".ts", ".html", ".css", ".java", ".cpp", ".c", ".go", ".rs", ".php"],
    "🗜️ Arşivler":   [".zip", ".rar", ".tar", ".gz", ".7z", ".bz2"],
    "📝 Metin":       [".txt", ".md", ".csv", ".json", ".xml", ".yaml", ".yml", ".log", ".ini", ".cfg"],
    "🔤 Yazı Tipleri":[".ttf", ".otf", ".woff", ".woff2"],
    "💾 Veri":        [".db", ".sqlite", ".sql", ".bak"],
}

def get_category(file_ext: str) -> str:
    """Dosya uzantısına göre kategori döndür."""
    ext = file_ext.lower()
    for category, extensions in CATEGORIES.items():
        if ext in extensions:
            return category
    return "🗂️ Diğer"

# ──────────────────────────────────────────────────
# İsim Temizleme
# ──────────────────────────────────────────────────
def clean_filename(name: str) -> str:
    """
    Dosya ismini temizler:
    - Türkçe karakterleri ASCII'ye çevirir
    - Özel karakterleri kaldırır
    - Boşlukları alt çizgiye çevirir
    - Çoklu alt çizgileri birleştirir
    - Küçük harfe dönüştürür
    """
    tr_map = str.maketrans("çğıöşüÇĞİÖŞÜ", "cgiosucgiosu")
    name = name.translate(tr_map)
    name = re.sub(r"[^\w\s\-.]", "", name)
    name = re.sub(r"[\s]+", "_", name.strip())
    name = re.sub(r"_+", "_", name)
    name = name.lower()
    return name

def rename_files(folder: Path, dry_run: bool = False) -> int:
    """Klasördeki tüm dosyaların isimlerini temizler."""
    count = 0
    for file in folder.rglob("*"):
        if file.is_file():
            clean = clean_filename(file.stem) + file.suffix.lower()
            if clean != file.name:
                new_path = file.parent / clean
                if not dry_run:
                    file.rename(new_path)
                log(f"{file.name}  →  {clean}", "move")
                count += 1
    return count

# ──────────────────────────────────────────────────
# Duplicate Tespiti
# ──────────────────────────────────────────────────
def file_hash(path: Path, chunk: int = 8192) -> str:
    """SHA-256 hash hesapla (büyük dosyalar için chunk-by-chunk)."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while data := f.read(chunk):
            h.update(data)
    return h.hexdigest()

def find_duplicates(folder: Path) -> dict[str, list[Path]]:
    """Klasördeki duplicate dosyaları bul."""
    hashes: dict[str, list[Path]] = defaultdict(list)
    for file in folder.rglob("*"):
        if file.is_file():
            h = file_hash(file)
            hashes[h].append(file)
    return {h: paths for h, paths in hashes.items() if len(paths) > 1}

def remove_duplicates(folder: Path, dry_run: bool = False) -> int:
    """Duplicate dosyaları tespit et ve kaldır (en eskiyi sakla)."""
    dupes = find_duplicates(folder)
    removed = 0
    for h, paths in dupes.items():
        paths.sort(key=lambda p: p.stat().st_mtime)
        keeper = paths[0]
        log(f"Orijinal: {keeper}", "ok")
        for dup in paths[1:]:
            log(f"  Siliniyor: {dup}", "warn")
            if not dry_run:
                dup.unlink()
            removed += 1
    return removed

# ──────────────────────────────────────────────────
# Otomatik Sınıflandırma
# ──────────────────────────────────────────────────
def organize_folder(
    source: Path,
    dest: Optional[Path] = None,
    dry_run: bool = False,
    by_date: bool = False,
) -> dict[str, int]:
    """
    Kaynak klasördeki dosyaları kategorilere göre düzenler.
    
    Args:
        source:   Düzenlenecek klasör
        dest:     Hedef klasör (None ise source kullanılır)
        dry_run:  True ise sadece raporla, taşıma yapma
        by_date:  True ise alt klasörleri tarihe göre ayır (YYYY-MM)
    """
    dest = dest or source
    stats: dict[str, int] = defaultdict(int)

    for file in source.iterdir():
        if not file.is_file() or file.name.startswith("."):
            continue

        category = get_category(file.suffix)
        if by_date:
            mtime = datetime.fromtimestamp(file.stat().st_mtime)
            sub = mtime.strftime("%Y-%m")
            target_dir = dest / category / sub
        else:
            target_dir = dest / category

        if not dry_run:
            target_dir.mkdir(parents=True, exist_ok=True)

        target = target_dir / file.name
        # İsim çakışması varsa timestamp ekle
        if target.exists() and not dry_run:
            ts = datetime.now().strftime("%H%M%S")
            target = target_dir / f"{file.stem}_{ts}{file.suffix}"

        log(f"{file.name}  →  {target.relative_to(dest)}", "move")
        if not dry_run:
            shutil.move(str(file), str(target))
        stats[category] += 1

    return dict(stats)

# ──────────────────────────────────────────────────
# Rapor
# ──────────────────────────────────────────────────
def print_report(stats: dict):
    print(f"\n{Colors.BOLD}{'─'*45}")
    print(f"  📊 DÜZENLEME RAPORU")
    print(f"{'─'*45}{Colors.RESET}")
    total = 0
    for category, count in sorted(stats.items(), key=lambda x: -x[1]):
        bar = "█" * min(count, 30)
        print(f"  {category:<22} {bar} {count}")
        total += count
    print(f"{Colors.BOLD}{'─'*45}")
    print(f"  Toplam: {total} dosya işlendi{Colors.RESET}\n")
