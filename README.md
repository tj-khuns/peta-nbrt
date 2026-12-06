# Peta Titik Halte Non BRT

Peta kandidat lokasi revitalisasi halte Non BRT 2026 (Pengembangan Prasarana Transjakarta).

## Isi repo

| File | Fungsi |
|---|---|
| `index.html` | Halaman peta |
| `data/halte.csv` | Data utama. Ditulis otomatis oleh Power Automate dari tabel `DataUpdate` di Excel SharePoint. Belum ada sampai flow jalan pertama kali. |
| `data/halte.json` | Salinan cadangan (data 5 Nov 2026). Dipakai hanya kalau `halte.csv` belum ada atau tidak terbaca. |
| `data/batas.json` | Batas kota, kecamatan, kelurahan DKI Jakarta (dipakai untuk mengisi kecamatan/kelurahan dari koordinat). |
| `data/rute.json` | Warna badge rute sesuai sistem desain Transjakarta. |

## Kolom yang dibaca dari `halte.csv`

Nama kolom dicocokkan otomatis (huruf besar/kecil, spasi, dan tanda baca diabaikan).
Wajib: **Nama Halte** dan koordinat (**Latitude** + **Longitude**, atau satu kolom **Koordinat** berisi `lat, long`).
Lainnya opsional: No, Tipe (m), Desain, Eksisting/Bangunan Eksisting, Tautan Peta (Google Maps), Nama Jalan, Jakarta/Wilayah, Tahun, Status, Paket,
Survei, BPAD, RKA 2026, RKAP 2026, RKA 2027, LH, Gub/Pergub, Rekomtek, Sumber, Rute, Keterangan.
Kolom lain (mis. `@odata.etag`, `ItemInternalId` dari Power Automate) diabaikan.

Sumber data yang sedang dipakai tertulis di bawah judul halaman.
Isian ✓ di kolom BPAD dan RKA dibaca sebagai "Ya"; isian Eksisting diseragamkan jadi Halte / Bus Stop.

## Panduan

Panduan langkah demi langkah muncul otomatis saat halaman pertama kali dibuka di sebuah browser,
dan bisa dibuka lagi lewat tombol **Panduan** di kanan atas.

## Catatan

- Edit, warna legenda, daftar halte, dan geseran pin di halaman ini tersimpan di browser masing-masing saja.
  Perubahan data resmi tetap dilakukan di Excel SharePoint.
- Peta dasar: CARTO/OpenStreetMap, Esri. Batas administrasi: RBI/BIG via repo opsbustj/busstop-tj.
