# Licha Content Studio

Studio konten vertikal milik **licha-co**, ditulis sendiri dari nol.
Terinspirasi pola workflow tools konten modern, tanpa menyalin kode
atau aset siapa pun. Jalan lokal di CPU biasa, tanpa GPU, tanpa API
key wajib, tanpa token, konfigurasi bebas rahasia.

## Fitur

1. **Faceless dari naskah** — teks jadi adegan vertikal 1080x1920,
   teks besar terbakar di gambar, audio dari file suara yang kamu
   sediakan (tanpa audio, trek sunyi ditambahkan).
2. **Clipping bercaption** — video panjang jadi klip vertikal,
   caption dari file SRT yang kamu sediakan, bagian kosong panjang
   bisa dibuang otomatis dengan deteksi sunyi sederhana.
3. **Hapus background chroma** (opsional) — layar hijau/biru polos
   diganti latar warna pilihan. Penghapusan background AI penuh butuh
   model segmentasi dan GPU, di luar cakupan studio CPU ini.

## Syarat

- Python 3.10+, Pillow
- ffmpeg dan ffprobe di PATH

## Cara pakai

```bash
# Video faceless dari naskah
python3 -m licha_studio faceless --script examples/naskah.txt \
    --title "Tips Hari Ini" --out contoh.mp4

# Dengan suara sendiri
python3 -m licha_studio faceless --script naskah.txt \
    --audio suara.mp3 --out video.mp4

# Klip vertikal dari video panjang + caption + buang bagian kosong
python3 -m licha_studio clip --video panjang.mp4 --start 30 --end 75 \
    --srt transkrip.srt --trim-silence --out klip.mp4

# Hapus background layar hijau
python3 -m licha_studio chroma --video hijau.mp4 --out bersih.mp4
```

## Keamanan

- Semua proses lokal, tidak ada server yang dibuka ke jaringan.
- Tidak ada API key, token, atau kredensial yang diminta/dibaca.
- File suara dan transkrip berasal dari pengguna sendiri.

## Lisensi

MIT, atas nama licha-co. Lihat [LICENSE](LICENSE).
