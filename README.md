# Fibonacci & Pertumbuhan Populasi Indonesia

Aplikasi Tugas Besar Analisis Kompleksitas Algoritma menggunakan **Python + Streamlit**. Proyek ini membandingkan running time Fibonacci iteratif dengan Fibonacci rekursif naif, lalu menyajikan data historis populasi Indonesia dari BPS sebagai konteks visual pertumbuhan non-linear.

> Fibonacci di sini adalah model ilustratif, bukan model demografi dan bukan alat untuk memprediksi jumlah penduduk Indonesia.

## Fitur

1. Ringkasan studi kasus dan implementasi algoritma.
2. Input ukuran n untuk menghitung bilangan Fibonacci.
3. Benchmark running time iteratif dan rekursif naif.
4. Tabel dan grafik perbandingan running time.
5. Visualisasi indeks populasi Indonesia dibandingkan indeks Fibonacci.
6. Unduh hasil benchmark dan dataset dalam format CSV.

## Struktur folder

~~~text
akatubes/
├── app.py
├── algorithms.py
├── requirements.txt
├── data/
│   └── populasi_indonesia_bps.csv
└── tests/
    └── test_algorithms.py
~~~

## Cara menjalankan

Pastikan Python 3.10 atau lebih baru sudah terpasang.

~~~bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
~~~

Pada Windows, aktifkan virtual environment dengan .venv\\Scripts\\activate.

## Menjalankan pengujian algoritma

~~~bash
python -m unittest discover -s tests -v
~~~

## Algoritma dan kompleksitas

| Algoritma | Waktu | Ruang tambahan |
|---|---:|---:|
| Fibonacci iteratif | O(n) | O(1) |
| Fibonacci rekursif naif | O(2^n) sebagai batas atas sederhana | O(n) |

Implementasi rekursif sengaja tidak menggunakan memoization agar pengulangan submasalah terlihat dalam benchmark. Input benchmark dibatasi sampai n = 35 untuk mencegah aplikasi terlalu lama menghitung.

## Dataset populasi

File data/populasi_indonesia_bps.csv memuat angka populasi Indonesia dalam juta jiwa.

| Tahun | Populasi (juta jiwa) | Keterangan |
|---|---:|---|
| 2020 | 270,20 | Hasil Sensus Penduduk 2020 (September) |
| 2021 | 272,68 | Proyeksi Penduduk Indonesia 2020–2050 |
| 2022 | 275,72 | Proyeksi Penduduk Indonesia 2020–2050 |
| 2023 | 278,70 | Proyeksi Penduduk Indonesia 2020–2050 |
| 2024 | 281,60 | Proyeksi Penduduk Indonesia 2020–2050 |

Sumber resmi:
- [BPS — Jumlah Penduduk Pertengahan Tahun](https://www.bps.go.id/id/statistics-table/2/MTk3NSMy/jumlah-penduduk-pertengahan-tahun.html)
- [BPS — Hasil Sensus Penduduk 2020](https://www.bps.go.id/id/pressrelease/2021/01/21/1854/hasil-sensus-penduduk-2020.html)

Angka 2020 berasal dari hasil SP2020 pada September 2020. Angka 2021–2024 merupakan proyeksi penduduk. Perbedaan basis data ini perlu disampaikan saat menginterpretasikan tren.

## Metodologi benchmark

Waktu eksekusi diukur menggunakan modul timeit. Untuk pemanggilan yang cepat, aplikasi menggunakan tiga pengulangan, median, dan jumlah pemanggilan per batch yang disesuaikan berdasarkan pengukuran awal. Untuk rekursif yang lambat (setidaknya 0,05 detik per panggilan), aplikasi menggunakan satu pemanggilan hasil pengukuran awal agar pengujian tetap responsif. Hasil benchmark dipengaruhi perangkat keras, versi Python, dan beban sistem; gunakan analisis teoretis dan empiris secara bersamaan.

Analisis kompleksitas menggunakan model dasar yang menganggap operasi aritmetika bilangan bulat sebagai operasi konstan. Implementasi Python memakai integer presisi arbitrer sehingga biaya aritmetika riil dapat meningkat ketika ukuran bilangan bertambah.
