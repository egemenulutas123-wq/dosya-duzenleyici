#!/usr/bin/env python3
"""
📁 Dosya Düzenleyici CLI
Kullanım: python main.py <komut> [seçenekler]
"""

import argparse
import sys
from pathlib import Path

from src.organizer import (
    organize_folder,
    rename_files,
    find_duplicates,
    remove_duplicates,
    print_report,
    Colors,
    log,
)

BANNER = f"""
{Colors.CYAN}{Colors.BOLD}
╔══════════════════════════════════════════╗
║   📁  Dosya Düzenleyici v1.0             ║
║   Klasörleri otomatik düzenle, temizle   ║
╚══════════════════════════════════════════╝
{Colors.RESET}"""


def cmd_organize(args):
    source = Path(args.path)
    dest   = Path(args.dest) if args.dest else None

    if not source.exists():
        log(f"Klasör bulunamadı: {source}", "err")
        sys.exit(1)

    if args.dry_run:
        log("DRY-RUN modu — hiçbir şey taşınmayacak", "warn")

    print(f"\n{Colors.BOLD}Düzenleniyor: {source}{Colors.RESET}\n")
    stats = organize_folder(source, dest, dry_run=args.dry_run, by_date=args.by_date)
    print_report(stats)


def cmd_rename(args):
    folder = Path(args.path)
    if not folder.exists():
        log(f"Klasör bulunamadı: {folder}", "err")
        sys.exit(1)

    if args.dry_run:
        log("DRY-RUN modu — hiçbir şey yeniden adlandırılmayacak", "warn")

    print(f"\n{Colors.BOLD}Dosya isimleri temizleniyor: {folder}{Colors.RESET}\n")
    count = rename_files(folder, dry_run=args.dry_run)
    print(f"\n{Colors.GREEN}✅  {count} dosya yeniden adlandırıldı.{Colors.RESET}\n")


def cmd_dupes(args):
    folder = Path(args.path)
    if not folder.exists():
        log(f"Klasör bulunamadı: {folder}", "err")
        sys.exit(1)

    print(f"\n{Colors.BOLD}Duplicate tarıyor: {folder}{Colors.RESET}\n")
    dupes = find_duplicates(folder)

    if not dupes:
        log("Hiç duplicate bulunamadı. 🎉", "ok")
        return

    total_dup = sum(len(v) - 1 for v in dupes.values())
    log(f"{len(dupes)} duplicate grup, {total_dup} fazladan dosya bulundu.", "warn")

    for h, paths in dupes.items():
        print(f"\n  Hash: {h[:12]}…")
        for i, p in enumerate(paths):
            icon = "✅ Saklanacak" if i == 0 else "🗑️  Silinecek "
            size = p.stat().st_size
            print(f"    {icon}  {p}  ({size:,} byte)")

    if not args.list_only:
        confirm = input(
            f"\n{Colors.YELLOW}⚠️  {total_dup} dosya silinecek. Devam? [e/H]: {Colors.RESET}"
        )
        if confirm.lower() == "e":
            removed = remove_duplicates(folder, dry_run=False)
            log(f"{removed} duplicate silindi.", "ok")
        else:
            log("İptal edildi.", "warn")


def main():
    print(BANNER)
    parser = argparse.ArgumentParser(
        description="📁 Dosya Düzenleyici & Otomasyon Aracı",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Örnekler:
  python main.py organize ~/İndirilenler
  python main.py organize ~/İndirilenler --dest ~/Düzenli --by-date
  python main.py rename   ~/Belgeler --dry-run
  python main.py dupes    ~/Fotoğraflar --list-only
        """,
    )
    sub = parser.add_subparsers(dest="command")

    # organize
    p_org = sub.add_parser("organize", help="Dosyaları kategorilere göre düzenle")
    p_org.add_argument("path", help="Kaynak klasör")
    p_org.add_argument("--dest", help="Hedef klasör (varsayılan: kaynak klasör)")
    p_org.add_argument("--by-date", action="store_true", help="Alt klasörleri tarihe göre ayır (YYYY-MM)")
    p_org.add_argument("--dry-run", action="store_true", help="Sadece raporla, değiştirme")

    # rename
    p_ren = sub.add_parser("rename", help="Dosya isimlerini temizle")
    p_ren.add_argument("path", help="Klasör yolu")
    p_ren.add_argument("--dry-run", action="store_true", help="Sadece raporla, değiştirme")

    # dupes
    p_dup = sub.add_parser("dupes", help="Duplicate dosyaları bul ve sil")
    p_dup.add_argument("path", help="Klasör yolu")
    p_dup.add_argument("--list-only", action="store_true", help="Sadece listele, silme")

    args = parser.parse_args()

    if args.command == "organize":
        cmd_organize(args)
    elif args.command == "rename":
        cmd_rename(args)
    elif args.command == "dupes":
        cmd_dupes(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
