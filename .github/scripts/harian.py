"""Ringkasan perubahan data kandidat (data/halte.csv) untuk satu hari kalender WIB.

Membandingkan isi file pada pukul 00.00 WIB kemarin dan 00.00 WIB hari ini.
Kolom teknis dari Power Automate (@odata.etag, ItemInternalId) diabaikan.
Hasil: data/harian.json, dibaca flow Power Automate pukul 08.00.

Uji tanggal lain: python harian.py 2026-12-16  (merangkum 15 Desember)
"""
import csv, io, json, subprocess, sys, html
from datetime import datetime, timedelta, timezone

WIB = timezone(timedelta(hours=7))
PATH = "data/halte.csv"
OUT = "data/harian.json"
SKIP = {"@odata.etag", "ItemInternalId"}
NAMA = "Nama Halte (Perencanaan)"
HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
BULAN = ["", "Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
         "Agustus", "September", "Oktober", "November", "Desember"]
MAKS = 40


def git(*a):
    return subprocess.run(["git", *a], capture_output=True, text=True, check=True).stdout


def versi(sebelum):
    h = git("log", "-1", f"--before={sebelum.isoformat()}", "--format=%H", "--", PATH).strip()
    if not h:
        return {}
    txt = git("show", f"{h}:{PATH}").lstrip("\ufeff")
    rows = {}
    for r in csv.DictReader(io.StringIO(txt)):
        r = {k.strip(): (v or "").strip() for k, v in r.items() if k and k.strip() not in SKIP}
        key = r.get("No") or r.get(NAMA)
        if key:
            rows[key] = r
    return rows


def tgl(d):
    return f"{HARI[d.weekday()]}, {d.day} {BULAN[d.month]} {d.year}"


def main():
    now = datetime.now(WIB)
    if len(sys.argv) > 1:
        akhir = datetime.strptime(sys.argv[1], "%Y-%m-%d").replace(tzinfo=WIB)
    else:
        akhir = now.replace(hour=0, minute=0, second=0, microsecond=0)
    awal = akhir - timedelta(days=1)
    lama, baru = versi(awal), versi(akhir)

    item = []
    if lama:  # tanpa data pembanding (hari pertama) tidak dihitung sebagai perubahan
        for k in baru.keys() - lama.keys():
            item.append(("baru", k, baru[k].get(NAMA, ""), []))
        for k in lama.keys() - baru.keys():
            item.append(("hapus", k, lama[k].get(NAMA, ""), []))
        for k in baru.keys() & lama.keys():
            a, b = lama[k], baru[k]
            ubah = [(f, a.get(f, ""), b.get(f, "")) for f in dict.fromkeys([*a, *b])
                    if a.get(f, "") != b.get(f, "")]
            if ubah:
                item.append(("ubah", k, b.get(NAMA, ""), ubah))

    def urut(x):
        try:
            return (0, float(x[1]), "")
        except ValueError:
            return (1, 0, x[1])
    item.sort(key=urut)

    n = {j: sum(1 for i in item if i[0] == j) for j in ("baru", "ubah", "hapus")}
    bag = []
    if n["ubah"]: bag.append(f"{n['ubah']} titik berubah")
    if n["baru"]: bag.append(f"{n['baru']} titik baru")
    if n["hapus"]: bag.append(f"{n['hapus']} titik dihapus")
    judul = ", ".join(bag) if bag else "Tidak ada perubahan"

    e = html.escape
    li, teks = [], []
    for jenis, k, nm, ubah in item[:MAKS]:
        label = f"No {k} · {nm}" if nm else f"No {k}"
        if jenis == "baru":
            d = "titik baru"
        elif jenis == "hapus":
            d = "dihapus"
        else:
            d = "; ".join(f"{f}: {a or '(kosong)'} → {b or '(kosong)'}" for f, a, b in ubah)
        li.append(f"<li><b>{e(label)}</b>: {e(d)}</li>")
        teks.append(f"- {label}: {d}")
    if len(item) > MAKS:
        sisa = len(item) - MAKS
        li.append(f"<li>… dan {sisa} titik lainnya (lihat peta)</li>")
        teks.append(f"- … dan {sisa} titik lainnya (lihat peta)")

    out = {
        "kirim_tanggal": akhir.strftime("%Y-%m-%d"),
        "data_tanggal": awal.strftime("%Y-%m-%d"),
        "data_tanggal_teks": tgl(awal),
        "ada_perubahan": bool(item),
        "jumlah": n,
        "judul": judul,
        "html": f"<ul>{''.join(li)}</ul>" if li else "",
        "teks": "\n".join(teks),
        "dibuat": now.isoformat(timespec="seconds"),
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(json.dumps({k: out[k] for k in ("kirim_tanggal", "data_tanggal", "ada_perubahan", "judul")},
                     ensure_ascii=False))


if __name__ == "__main__":
    main()
