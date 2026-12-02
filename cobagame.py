# -*- coding: utf-8 -*-
"""
================================================================================
SNAKE & LADDER EDUCATION – PETUALANGAN CERDAS
Aplikasi Desktop Game Edukasi Ular Tangga Berbasis Python & pywebview (HTML5/CSS3/JS)
================================================================================

PETUNJUK INSTALASI LIBRARY:
    Jalankan perintah berikut di terminal / command prompt:
    pip install pywebview

CARA MENJALANKAN APLIKASI:
    python game.py

FITUR UTAMA:
1. Arsitektur Python Backend + Desktop UI:
   - Python bertindak sebagai backend logika, generator soal, kalkulasi papan,
     serta penyimpanan progres permanen ke file 'snake_ladder_save.json'.
   - Dibungkus menjadi aplikasi desktop modern menggunakan library pywebview
     (didukung fallback otomatis ke local server + browser jika pywebview belum ada).
2. Logika Permainan di Python:
   - Generator Soal Matematika Dinamis (Penjumlahan, Pengurangan, Perkalian,
     Pembagian, Pecahan, Luas & Keliling Bangun Datar, Volume Bangun Ruang, Soal Cerita).
   - Bank Soal Penjas Orkes Lengkap (60 Soal Sepak Bola, Voli, Basket, Bulu Tangkis,
     Atletik, Kebugaran, Kesehatan, dan Peraturan Resmi).
   - Bank Soal Kronologi Sejarah Indonesia Lengkap (50 Soal dari era Kerajaan
     Nusantara, Kolonialisme, Pergerakan Nasional, Proklamasi, hingga Reformasi).
   - Manajemen State Pemain, Giliran, Posisi Pion, Kotak Tangga & Ular, serta Deteksi Kemenangan.
   - Penyimpanan Progres Permainan Lokal (file .json pengganti localStorage).
3. Tampilan & Audio Asli Dipertahankan 100%:
   - Desain Responsif Indah, Animasi CSS, Ilustrasi SVG Papan Ular & Tangga,
     Pion Animatif, Putaran Dadu 3D, Efek Konfeti Kemenangan, serta Sintesis
     Audio Efek Suara & Musik Latar (Web Audio API).
================================================================================
"""

import os
import sys
import json
import random
import threading
import webbrowser
from http.server import HTTPServer, SimpleHTTPRequestHandler

# ==============================================================================
# KONSTANTA & DEFINISI PAPAN PERMAINAN
# ==============================================================================
LADDERS = {4: 14, 9: 31, 20: 38, 28: 84, 40: 59, 51: 67, 63: 81, 71: 91}
SNAKES = {17: 7, 54: 34, 62: 19, 64: 60, 87: 24, 93: 73, 98: 79}
SAVE_FILE_NAME = "snake_ladder_save.json"

# Bank Soal Kronologi Sejarah Indonesia Lengkap (50 Soal dengan Tingkat Kesulitan 1, 2, 3)
SEJ_DATA = [
    # ---- LEVEL 1 (Mudah: Urutan Era Besar & Peristiwa Utama) ----
    {"l": 1, "q": "Manakah urutan periode sejarah Indonesia yang benar dari paling awal?", "o": ["Kerajaan Hindu-Buddha → Kerajaan Islam → Penjajahan → Kemerdekaan", "Kerajaan Islam → Kerajaan Hindu-Buddha → Kemerdekaan → Penjajahan", "Penjajahan → Kerajaan Hindu-Buddha → Kerajaan Islam → Kemerdekaan", "Kemerdekaan → Penjajahan → Kerajaan Islam → Kerajaan Hindu-Buddha"], "e": "Secara kronologis, Nusantara melewati masa kerajaan Hindu-Buddha, disusul kerajaan Islam, masa penjajahan bangsa asing, lalu Kemerdekaan Indonesia."},
    {"l": 1, "q": "Sebelum masa pendudukan Jepang (1942–1945), Indonesia lebih dulu dijajah cukup lama oleh ...", "o": ["Belanda", "Jepang", "Amerika Serikat", "Australia"], "e": "Belanda menjajah Nusantara sebelum menyerah kepada Jepang pada Maret 1942."},
    {"l": 1, "q": "Urutan peristiwa penting menuju kemerdekaan Indonesia yang tepat adalah ...", "o": ["Kebangkitan Nasional (1908) → Sumpah Pemuda (1928) → Proklamasi (1945)", "Sumpah Pemuda (1928) → Kebangkitan Nasional (1908) → Proklamasi (1945)", "Proklamasi (1945) → Sumpah Pemuda (1928) → Kebangkitan Nasional (1908)", "Sumpah Pemuda (1928) → Proklamasi (1945) → Kebangkitan Nasional (1908)"], "e": "Budi Utomo berdiri pada 1908 (Kebangkitan Nasional), diikuti ikrar Sumpah Pemuda 1928, lalu Proklamasi 17 Agustus 1945."},
    {"l": 1, "q": "Peristiwa manakah yang terjadi paling awal dalam sejarah Indonesia?", "o": ["Berdirinya Kerajaan Kutai", "Proklamasi Kemerdekaan RI", "Sumpah Pemuda", "Berdirinya Budi Utomo"], "e": "Kerajaan Kutai (abad ke-4 M) adalah kerajaan Hindu tertua di Indonesia, jauh sebelum abad ke-20."},
    {"l": 1, "q": "Peristiwa yang terjadi tepat satu hari setelah Proklamasi Kemerdekaan 17 Agustus 1945 adalah ...", "o": ["Pengesahan UUD 1945 pada 18 Agustus 1945", "Kongres Pemuda II pada 28 Oktober 1928", "Pertempuran Surabaya pada 10 November 1945", "Konferensi Asia-Afrika tahun 1955"], "e": "Pada 18 Agustus 1945, PPKI mengesahkan UUD 1945 serta memilih Soekarno dan Hatta sebagai Presiden dan Wakil Presiden."},
    {"l": 1, "q": "Manakah urutan tokoh yang menjabat sebagai Presiden Republik Indonesia dari yang paling awal?", "o": ["Soekarno → Soeharto → B.J. Habibie", "Soeharto → Soekarno → B.J. Habibie", "Soekarno → B.J. Habibie → Soeharto", "B.J. Habibie → Soekarno → Soeharto"], "e": "Presiden pertama RI adalah Soekarno, dilanjutkan Soeharto pada masa Orde Baru, lalu B.J. Habibie pada awal Reformasi 1998."},
    {"l": 1, "q": "Peristiwa Rengasdengklok (16 Agustus 1945) terjadi tepat ...", "o": ["Sehari sebelum Proklamasi Kemerdekaan", "Sehari sesudah Proklamasi Kemerdekaan", "Saat Sumpah Pemuda 1928", "Setelah Konferensi Meja Bundar 1949"], "e": "Pada 16 Agustus 1945, golongan pemuda membawa Soekarno-Hatta ke Rengasdengklok agar proklamasi segera dilaksanakan."},
    {"l": 1, "q": "Urutan era pemerintahan Indonesia setelah merdeka hingga sekarang adalah ...", "o": ["Orde Lama → Orde Baru → Reformasi", "Orde Baru → Orde Lama → Reformasi", "Reformasi → Orde Baru → Orde Lama", "Orde Lama → Reformasi → Orde Baru"], "e": "Indonesia melewati era Orde Lama (1945–1966), Orde Baru (1966–1998), dan era Reformasi (1998–sekarang)."},
    {"l": 1, "q": "Kerajaan manakah yang berdiri lebih dulu di Nusantara?", "o": ["Kerajaan Sriwijaya", "Kerajaan Majapahit", "Kesultanan Demak", "Kesultanan Mataram Islam"], "e": "Sriwijaya berkembang sejak abad ke-7 M, lebih awal daripada Majapahit (1293) dan kesultanan Islam di Jawa."},
    {"l": 1, "q": "Setelah Jepang menyerah kepada Sekutu pada Agustus 1945, bangsa Indonesia segera melakukan ...", "o": ["Proklamasi Kemerdekaan 17 Agustus 1945", "Sumpah Pemuda 28 Oktober 1928", "Berdirinya Budi Utomo 1908", "Perang Diponegoro 1825"], "e": "Kekosongan kekuasaan setelah Jepang menyerah dimanfaatkan untuk memproklamasikan kemerdekaan pada 17 Agustus 1945."},
    {"l": 1, "q": "Lagu kebangsaan Indonesia Raya pertama kali diperdengarkan pada peristiwa ...", "o": ["Kongres Pemuda II (28 Oktober 1928)", "Berdirinya Budi Utomo (20 Mei 1908)", "Proklamasi Kemerdekaan (17 Agustus 1945)", "Konferensi Asia-Afrika (1955)"], "e": "W.R. Supratman memperdengarkan lagu Indonesia Raya saat Kongres Pemuda II tahun 1928."},
    {"l": 1, "q": "Dalam kronologi perlawanan daerah, Perang Diponegoro (1825–1830) terjadi pada masa penjajahan ...", "o": ["Belanda", "Jepang", "Portugis", "Spanyol"], "e": "Pangeran Diponegoro memimpin Perang Jawa (1825–1830) melawan pemerintah kolonial Hindia Belanda."},
    {"l": 1, "q": "Manakah peristiwa yang terjadi paling akhir di antara pilihan berikut?", "o": ["Era Reformasi (1998)", "Proklamasi Kemerdekaan (1945)", "Sumpah Pemuda (1928)", "Konferensi Asia-Afrika (1955)"], "e": "Reformasi terjadi pada Mei 1998, paling akhir dibandingkan peristiwa tahun 1928, 1945, dan 1955."},
    {"l": 1, "q": "Bangsa Eropa manakah yang paling awal datang dan merebut Malaka pada tahun 1511?", "o": ["Portugis", "Belanda", "Inggris", "Jepang"], "e": "Portugis tiba lebih dulu di Nusantara dan merebut Malaka pada 1511 sebelum kedatangan Belanda pada 1596."},
    {"l": 1, "q": "Setelah Proklamasi 17 Agustus 1945, pertempuran heroik rakyat Surabaya yang diperingati sebagai Hari Pahlawan terjadi pada ...", "o": ["10 November 1945", "28 Oktober 1928", "20 Mei 1908", "17 Agustus 1950"], "e": "Pertempuran Surabaya memuncak pada 10 November 1945, sekitar tiga bulan setelah proklamasi."},
    # ---- LEVEL 2 (Sedang: Urutan Kerajaan, Pergerakan & Revolusi) ----
    {"l": 2, "q": "Urutan kerajaan Hindu-Buddha di Indonesia dari yang tertua hingga termuda adalah ...", "o": ["Kutai → Tarumanegara → Sriwijaya → Majapahit", "Majapahit → Sriwijaya → Tarumanegara → Kutai", "Sriwijaya → Kutai → Majapahit → Tarumanegara", "Tarumanegara → Kutai → Majapahit → Sriwijaya"], "e": "Kutai (abad ke-4) dan Tarumanegara (abad ke-5) lebih tua dari Sriwijaya (abad ke-7) dan Majapahit (akhir abad ke-13)."},
    {"l": 2, "q": "Urutan kerajaan di Jawa Timur dari yang berdiri lebih awal hingga lebih akhir adalah ...", "o": ["Kediri → Singasari → Majapahit", "Majapahit → Singasari → Kediri", "Singasari → Kediri → Majapahit", "Majapahit → Kediri → Singasari"], "e": "Kerajaan Kediri runtuh oleh Ken Arok yang mendirikan Singasari (1222), lalu diteruskan oleh Majapahit (1293)."},
    {"l": 2, "q": "Kerajaan Islam manakah yang berdiri paling awal di Nusantara (abad ke-13)?", "o": ["Samudera Pasai", "Kesultanan Demak", "Kesultanan Banten", "Kesultanan Mataram Islam"], "e": "Samudera Pasai di Aceh berdiri pada abad ke-13, jauh sebelum Demak, Banten, dan Mataram Islam di Jawa."},
    {"l": 2, "q": "Urutan organisasi dan peristiwa pergerakan nasional yang benar adalah ...", "o": ["Budi Utomo (1908) → Sarekat Islam (1911/1912) → Sumpah Pemuda (1928)", "Sumpah Pemuda (1928) → Budi Utomo (1908) → Sarekat Islam (1912)", "Sarekat Islam (1912) → Sumpah Pemuda (1928) → Budi Utomo (1908)", "Budi Utomo (1908) → Sumpah Pemuda (1928) → Sarekat Islam (1912)"], "e": "Budi Utomo berdiri tahun 1908, diikuti penguatan Sarekat Islam pada 1911–1912, dan Sumpah Pemuda pada 1928."},
    {"l": 2, "q": "Manakah urutan kedatangan bangsa asing di Nusantara dari yang paling awal?", "o": ["Portugis → Spanyol → Belanda → Jepang", "Belanda → Portugis → Jepang → Spanyol", "Jepang → Belanda → Portugis → Spanyol", "Spanyol → Jepang → Portugis → Belanda"], "e": "Portugis (1511) dan Spanyol (1521) datang paling awal, lalu Belanda (1596), dan Jepang jauh kemudian pada 1942."},
    {"l": 2, "q": "Setelah VOC dibubarkan pada akhir tahun 1799, wilayah Nusantara diambil alih langsung oleh ...", "o": ["Pemerintah Kerajaan Belanda", "Kesultanan Demak", "Kerajaan Majapahit", "Pemerintah Pendudukan Jepang"], "e": "Sejak 1 Januari 1800, kekuasaan VOC yang bangkrut diambil alih langsung oleh pemerintah Belanda."},
    {"l": 2, "q": "Urutan peristiwa pada masa persiapan kemerdekaan tahun 1945 yang benar adalah ...", "o": ["Pembentukan BPUPKI → Piagam Jakarta → Pembentukan PPKI → Proklamasi", "Pembentukan PPKI → Pembentukan BPUPKI → Proklamasi → Piagam Jakarta", "Piagam Jakarta → Proklamasi → BPUPKI → PPKI", "PPKI → Piagam Jakarta → BPUPKI → Proklamasi"], "e": "BPUPKI dibentuk pada awal 1945, Panitia Sembilan menyusun Piagam Jakarta (22 Juni), lalu PPKI dibentuk (7 Agustus) sebelum Proklamasi (17 Agustus)."},
    {"l": 2, "q": "Urutan peristiwa detik-detik Proklamasi Kemerdekaan Agustus 1945 adalah ...", "o": ["Jepang menyerah → Peristiwa Rengasdengklok → Penyusunan naskah → Proklamasi", "Peristiwa Rengasdengklok → Jepang menyerah → Proklamasi → Penyusunan naskah", "Proklamasi → Penyusunan naskah → Rengasdengklok → Jepang menyerah", "Penyusunan naskah → Jepang menyerah → Rengasdengklok → Proklamasi"], "e": "Jepang menyerah pada 15 Agustus, Rengasdengklok terjadi 16 Agustus, malamnya naskah disusun di rumah Maeda, dan dibacakan 17 Agustus."},
    {"l": 2, "q": "Urutan perundingan diplomasi Indonesia–Belanda pada masa Revolusi Kemerdekaan adalah ...", "o": ["Linggarjati → Renville → Roem-Royen → Konferensi Meja Bundar", "Renville → Linggarjati → KMB → Roem-Royen", "KMB → Roem-Royen → Renville → Linggarjati", "Roem-Royen → Linggarjati → Renville → KMB"], "e": "Perundingan berlangsung berurutan: Linggarjati (1946/1947), Renville (1948), Roem-Royen (Mei 1949), dan KMB (akhir 1949)."},
    {"l": 2, "q": "Peristiwa Bandung Lautan Api terjadi pada bulan Maret 1946, yaitu setelah peristiwa ...", "o": ["Pertempuran Surabaya (10 November 1945)", "Konferensi Meja Bundar (1949)", "Serangan Umum 1 Maret (1949)", "Konferensi Asia-Afrika (1955)"], "e": "Pertempuran Surabaya terjadi November 1945, diikuti peristiwa Bandung Lautan Api pada Maret 1946."},
    {"l": 2, "q": "Setelah Konferensi Meja Bundar (27 Desember 1949), bentuk negara RIS kembali menjadi NKRI pada tanggal ...", "o": ["17 Agustus 1950", "18 Agustus 1945", "5 Juli 1959", "11 Maret 1966"], "e": "Republik Indonesia Serikat (RIS) hanya bertahan singkat dan kembali menjadi Negara Kesatuan RI pada 17 Agustus 1950."},
    {"l": 2, "q": "Pada masa Demokrasi Liberal (1950–1959), dua peristiwa besar yang terjadi pada tahun 1955 adalah ...", "o": ["Konferensi Asia-Afrika dan Pemilu pertama RI", "Pendirian ASEAN dan KTT G20", "Pembacaan Sumpah Pemuda dan Kebangkitan Nasional", "Deklarasi Djuanda dan Gerakan Reformasi"], "e": "Tahun 1955 ditandai dua tonggak penting: Konferensi Asia-Afrika di Bandung (April) dan Pemilu pertama RI (September)."},
    {"l": 2, "q": "Berakhirnya masa Demokrasi Liberal dan dimulainya Demokrasi Terpimpin ditandai oleh peristiwa ...", "o": ["Dekret Presiden 5 Juli 1959", "Proklamasi 17 Agustus 1945", "Supersemar 11 Maret 1966", "Mundurnya Presiden Soeharto 1998"], "e": "Dekret Presiden 5 Juli 1959 membubarkan Konstituante, mengembalikan UUD 1945, dan memulai era Demokrasi Terpimpin."},
    {"l": 2, "q": "Dalam sejarah pembebasan Irian Barat, operasi Trikora (1961) dan Persetujuan New York (1962) diikuti penyerahan Irian Barat ke Indonesia pada ...", "o": ["1963 (dikukuhkan Pepera 1969)", "1949 (saat KMB)", "1998 (era Reformasi)", "1955 (saat KAA)"], "e": "Administrasi Irian Barat diserahkan kepada Indonesia pada 1 Mei 1963 dan dikukuhkan lewat Pepera 1969."},
    {"l": 2, "q": "Peralihan kekuasaan dari Presiden Soekarno menuju masa Orde Baru diawali oleh keluarnya ...", "o": ["Supersemar pada 11 Maret 1966", "Dekret Presiden pada 5 Juli 1959", "Maklumat Wakil Presiden 1945", "KMB pada 27 Desember 1949"], "e": "Surat Perintah Sebelas Maret (Supersemar) tahun 1966 menjadi tonggak awal berdirinya pemerintahan Orde Baru."},
    {"l": 2, "q": "Manakah urutan peristiwa di masa Revolusi Fisik (1945–1949) yang benar?", "o": ["Proklamasi → Agresi Militer Belanda I → Agresi Militer Belanda II → KMB", "Agresi Militer I → Proklamasi → KMB → Agresi Militer II", "KMB → Agresi Militer II → Agresi Militer I → Proklamasi", "Agresi Militer II → Agresi Militer I → Proklamasi → KMB"], "e": "Setelah Proklamasi (1945), Belanda melancarkan Agresi Militer I (1947) dan II (1948), lalu berakhir dengan KMB (1949)."},
    {"l": 2, "q": "Sistem Tanam Paksa (Cultuurstelsel) mulai diterapkan oleh Van den Bosch pada tahun 1830, tepat setelah berakhirnya ...", "o": ["Perang Diponegoro (1825–1830)", "Peristiwa Rengasdengklok (1945)", "Pendirian Budi Utomo (1908)", "Keruntuhan Majapahit"], "e": "Kas Belanda kosong akibat Perang Diponegoro (1825–1830), sehingga Belanda menerapkan Tanam Paksa mulai 1830."},
    # ---- LEVEL 3 (Sulit: Kronologi Detail, Tahun Spesifik & Urutan Kompleks) ----
    {"l": 3, "q": "Urutan kebijakan ekonomi-politik kolonial Belanda di Nusantara dari yang paling awal adalah ...", "o": ["VOC (1602–1799) → Tanam Paksa (1830–1870) → Politik Etis (1901)", "Politik Etis (1901) → Tanam Paksa (1830) → VOC (1602)", "Tanam Paksa (1830) → VOC (1602) → Politik Etis (1901)", "VOC (1602) → Politik Etis (1901) → Tanam Paksa (1830)"], "e": "VOC berkuasa 1602–1799, dilanjutkan sistem Tanam Paksa (1830–1870), lalu Politik Etis sejak awal abad ke-20 (1901)."},
    {"l": 3, "q": "Di antara masa pemerintahan Daendels (1808–1811) dan kembalinya Belanda (1816), Jawa sempat dikuasai Inggris di bawah pimpinan ...", "o": ["Thomas Stamford Raffles", "Herman Willem Daendels", "Johannes van den Bosch", "Jan Pieterszoon Coen"], "e": "Setelah kekalahan Belanda, Raffles menjabat sebagai Letnan Gubernur di Jawa pada 1811–1816 sebelum wilayah dikembalikan ke Belanda."},
    {"l": 3, "q": "Urutan berdirinya kesultanan Islam besar di Nusantara dari yang paling awal hingga lebih akhir adalah ...", "o": ["Samudera Pasai (abad 13) → Demak (akhir abad 15) → Mataram Islam (akhir abad 16)", "Demak → Samudera Pasai → Mataram Islam", "Mataram Islam → Demak → Samudera Pasai", "Samudera Pasai → Mataram Islam → Demak"], "e": "Samudera Pasai berdiri abad ke-13, Demak sekitar akhir abad ke-15, dan Mataram Islam pada akhir abad ke-16."},
    {"l": 3, "q": "Setelah Belanda melancarkan Agresi Militer II dan menawan pemimpin RI pada 19 Desember 1948, pemerintahan RI tetap berjalan melalui ...", "o": ["PDRI (Pemerintah Darurat Republik Indonesia) di Bukittinggi", "Republik Indonesia Serikat (RIS) di Jakarta", "BPUPKI di Yogyakarta", "Konstituante di Bandung"], "e": "Sjafruddin Prawiranegara memimpin PDRI di Sumatera Barat (Desember 1948–Juli 1949) agar RI tetap eksis."},
    {"l": 3, "q": "Manakah urutan peristiwa tahun 1948–1949 yang tepat?", "o": ["Perjanjian Renville → Agresi Militer II → Serangan Umum 1 Maret → KMB", "Serangan Umum 1 Maret → Perjanjian Renville → Agresi Militer II → KMB", "Agresi Militer II → Renville → KMB → Serangan Umum 1 Maret", "KMB → Serangan Umum 1 Maret → Renville → Agresi Militer II"], "e": "Renville (Januari 1948) disusul Agresi Militer II (Desember 1948), Serangan Umum 1 Maret 1949, dan KMB (akhir 1949)."},
    {"l": 3, "q": "Urutan berlakunya konstitusi di Indonesia sejak tahun 1945 hingga 1959 adalah ...", "o": ["UUD 1945 → Konstitusi RIS (1949) → UUDS 1950 → Kembali ke UUD 1945 (1959)", "Konstitusi RIS → UUD 1945 → UUDS 1950 → Kembali ke UUD 1945", "UUD 1945 → UUDS 1950 → Konstitusi RIS → Kembali ke UUD 1945", "UUDS 1950 → Konstitusi RIS → UUD 1945 → Dekret 1959"], "e": "UUD 1945 berlaku awal kemerdekaan, diganti Konstitusi RIS (1949), lalu UUDS 1950, hingga Dekret 5 Juli 1959 mengembalikan UUD 1945."},
    {"l": 3, "q": "Berapa tahun selisih waktu antara berdirinya Budi Utomo (1908) hingga ikrar Sumpah Pemuda (1928)?", "o": ["20 tahun", "10 tahun", "30 tahun", "37 tahun"], "e": "Budi Utomo berdiri tahun 1908 dan Sumpah Pemuda diikrarkan tahun 1928, tepat 20 tahun kemudian."},
    {"l": 3, "q": "Dalam kronologi pergerakan nasional, organisasi politik terang-terangan pertama yang berdiri tahun 1912 oleh Tiga Serangkai adalah ...", "o": ["Indische Partij", "Budi Utomo", "Perhimpunan Indonesia", "Partai Nasional Indonesia (PNI)"], "e": "Indische Partij didirikan pada 25 Desember 1912 oleh Douwes Dekker, Cipto Mangunkusumo, dan Suwardi Suryaningrat."},
    {"l": 3, "q": "Urutan peristiwa politik luar negeri Indonesia dari yang paling awal terjadi adalah ...", "o": ["Konferensi Asia-Afrika (1955) → Pendirian GNB (1961) → Pendirian ASEAN (1967)", "Pendirian ASEAN (1967) → KAA (1955) → GNB (1961)", "GNB (1961) → KAA (1955) → ASEAN (1967)", "KAA (1955) → ASEAN (1967) → GNB (1961)"], "e": "KAA di Bandung berlangsung tahun 1955, Gerakan Non-Blok (GNB) berdiri tahun 1961, dan ASEAN didirikan tahun 1967."},
    {"l": 3, "q": "Dalam kronologi Singasari–Majapahit, ekspedisi Raja Kertanegara ke Sumatera pada tahun 1275 sebelum berdirinya Majapahit (1293) disebut ...", "o": ["Ekspedisi Pamalayu", "Sumpah Palapa", "Perang Bubat", "Perjanjian Giyanti"], "e": "Ekspedisi Pamalayu dimulai tahun 1275 oleh Kertanegara dari Singasari, sedangkan Majapahit baru berdiri tahun 1293."},
    {"l": 3, "q": "Perjanjian Giyanti (1755) yang membagi Kerajaan Mataram menjadi Surakarta dan Yogyakarta terjadi pada masa ...", "o": ["Kekuasaan VOC di Jawa", "Pendudukan Jepang", "Kerajaan Majapahit", "Awal Kemerdekaan RI"], "e": "Perjanjian Giyanti ditandatangani pada 13 Februari 1755 di tengah campur tangan politik VOC."},
    {"l": 3, "q": "Urutan peristiwa penting pada masa Orde Baru hingga awal Reformasi (1966–2004) yang tepat adalah ...", "o": ["Supersemar (1966) → Krisis Moneter (1997) → Reformasi (1998) → Pemilu Presiden Langsung I (2004)", "Reformasi (1998) → Krisis Moneter (1997) → Supersemar (1966) → Pemilu 2004", "Supersemar (1966) → Reformasi (1998) → Krisis Moneter (1997) → Pemilu 2004", "Pemilu 2004 → Reformasi (1998) → Krisis Moneter (1997) → Supersemar (1966)"], "e": "Orde Baru dimulai pasca Supersemar 1966, dilanda krisis 1997–1998 yang memicu Reformasi Mei 1998, lalu Pemilu Presiden langsung pertama digelar tahun 2004."},
    {"l": 3, "q": "Pada awal pendudukan Jepang (April 1942), organisasi propaganda pertama yang dibentuk Jepang sebelum Putera dan Jawa Hokokai adalah ...", "o": ["Gerakan Tiga A", "BPUPKI", "PPKI", "Budi Utomo"], "e": "Gerakan Tiga A dibentuk Jepang pada April 1942, disusul Putera (1943), Jawa Hokokai (1944), serta BPUPKI dan PPKI (1945)."},
    {"l": 3, "q": "Urutan peristiwa perlawanan daerah terhadap Belanda pada abad ke-19 dari yang paling awal adalah ...", "o": ["Perang Pattimura (1817) → Perang Diponegoro (1825) → Perang Banjar (1859)", "Perang Diponegoro (1825) → Perang Pattimura (1817) → Perang Banjar (1859)", "Perang Banjar (1859) → Perang Diponegoro (1825) → Perang Pattimura (1817)", "Perang Diponegoro (1825) → Perang Banjar (1859) → Perang Pattimura (1817)"], "e": "Pattimura memimpin perlawanan di Maluku (1817), Diponegoro di Jawa (1825–1830), dan Pangeran Antasari di Banjar (1859)."},
    {"l": 3, "q": "Peristiwa G30S yang memicu gejolak politik nasional menjelang berakhirnya Orde Lama terjadi pada ...", "o": ["30 September – 1 Oktober 1965", "10 November 1945", "5 Juli 1959", "21 Mei 1998"], "e": "Peristiwa G30S terjadi pada malam 30 September hingga 1 Oktober 1965, beberapa bulan sebelum Supersemar 1966."},
    {"l": 3, "q": "Urutan perumusan dasar negara dan pengesahan konstitusi pada tahun 1945 yang benar adalah ...", "o": ["Lahirnya Pancasila (1 Juni) → Piagam Jakarta (22 Juni) → Pengesahan UUD 1945 (18 Agustus)", "Piagam Jakarta (22 Juni) → Lahirnya Pancasila (1 Juni) → Pengesahan UUD 1945 (18 Agustus)", "Pengesahan UUD 1945 (18 Agustus) → Lahirnya Pancasila (1 Juni) → Piagam Jakarta (22 Juni)", "Lahirnya Pancasila (1 Juni) → Pengesahan UUD 1945 (18 Agustus) → Piagam Jakarta (22 Juni)"], "e": "Soekarno berpidato tentang Pancasila pada 1 Juni 1945, Panitia Sembilan merumuskan Piagam Jakarta 22 Juni 1945, dan PPKI mengesahkan UUD 1945 pada 18 Agustus 1945."},
    {"l": 3, "q": "Setelah Presiden Soeharto mundur pada 21 Mei 1998, pembaruan sistem ketatanegaraan dilakukan pada 1999–2002 melalui ...", "o": ["Amandemen UUD 1945 (empat kali)", "Dekret Presiden 5 Juli 1959", "Konferensi Meja Bundar 1949", "Pembentukan RIS 1950"], "e": "MPR melakukan amandemen UUD 1945 sebanyak empat kali (1999, 2000, 2001, dan 2002) sebagai tonggak demokrasi Reformasi."},
    {"l": 3, "q": "Urutan kerajaan bercorak Buddha-Hindu di Jawa Tengah dan Jawa Timur dari yang paling awal adalah ...", "o": ["Mataram Kuno (Borobudur/Prambanan) → Singasari → Majapahit", "Singasari → Mataram Kuno → Majapahit", "Majapahit → Singasari → Mataram Kuno", "Mataram Kuno → Majapahit → Singasari"], "e": "Mataram Kuno berkembang pada abad ke-8–10 (membangun Borobudur dan Prambanan), jauh sebelum Singasari (abad ke-13) dan Majapahit (abad ke-13–15)."}
]

# Bank Soal Penjas Orkes Lengkap (60 Soal Curated dengan Tingkat Kesulitan 1, 2, 3)
PJ_DATA = [
    {"l": 1, "q": "Berapa jumlah pemain inti satu tim sepak bola di lapangan?", "o": ["11", "9", "10", "12"], "e": "Satu tim sepak bola bermain dengan 11 pemain, termasuk penjaga gawang."},
    {"l": 1, "q": "Siapa yang boleh menyentuh bola dengan tangan di kotak penalti sendiri?", "o": ["Penjaga gawang", "Penyerang", "Bek", "Gelandang"], "e": "Hanya penjaga gawang yang boleh memegang bola dengan tangan di area penalti."},
    {"l": 2, "q": "Berapa lama pertandingan sepak bola resmi?", "o": ["2 × 45 menit", "2 × 30 menit", "4 × 15 menit", "2 × 40 menit"], "e": "Pertandingan terdiri dari dua babak, masing-masing 45 menit."},
    {"l": 2, "q": "Pelanggaran bek di dalam kotak penalti dihukum dengan ...", "o": ["Tendangan penalti", "Tendangan gawang", "Lemparan ke dalam", "Tendangan sudut"], "e": "Pelanggaran di kotak penalti menghasilkan tendangan penalti bagi lawan."},
    {"l": 1, "q": "Berapa pemain satu tim bola voli di lapangan?", "o": ["6", "5", "7", "9"], "e": "Satu tim voli bermain dengan 6 pemain."},
    {"l": 2, "q": "Mengumpan bola dengan ujung jari di atas dahi disebut ...", "o": ["Passing atas", "Passing bawah", "Servis", "Blok"], "e": "Passing atas memakai ujung jari kedua tangan di depan dahi."},
    {"l": 2, "q": "Berapa kali maksimal sebuah tim boleh menyentuh bola sebelum melewati net?", "o": ["3 kali", "2 kali", "4 kali", "5 kali"], "e": "Tim voli maksimal 3 kali sentuhan sebelum bola dikirim ke lawan."},
    {"l": 3, "q": "Satu set bola voli biasa dimenangkan dengan mencapai angka ...", "o": ["25", "15", "21", "30"], "e": "Set voli dimenangkan dengan 25 poin dan selisih minimal 2 poin."},
    {"l": 1, "q": "Berapa pemain satu tim basket di lapangan?", "o": ["5", "4", "6", "7"], "e": "Satu tim basket bermain dengan 5 pemain."},
    {"l": 1, "q": "Membawa bola sambil memantulkannya ke lantai disebut ...", "o": ["Dribel", "Passing", "Smash", "Servis"], "e": "Dribel adalah teknik memantulkan bola saat bergerak."},
    {"l": 2, "q": "Tembakan dari luar garis tiga angka bernilai ...", "o": ["3 poin", "1 poin", "2 poin", "4 poin"], "e": "Tembakan dari luar garis tiga angka menghasilkan 3 poin."},
    {"l": 3, "q": "Berjalan membawa bola tanpa mendribel disebut pelanggaran ...", "o": ["Travelling", "Double dribble", "Charging", "Out"], "e": "Travelling terjadi saat pemain melangkah terlalu banyak sambil memegang bola."},
    {"l": 1, "q": "Bola yang dipukul dalam bulu tangkis disebut ...", "o": ["Kok (shuttlecock)", "Bola karet", "Bola kasti", "Puck"], "e": "Bulu tangkis memakai kok atau shuttlecock."},
    {"l": 1, "q": "Pukulan pertama untuk memulai reli bulu tangkis adalah ...", "o": ["Servis", "Smash", "Lob", "Netting"], "e": "Reli dimulai dari servis."},
    {"l": 2, "q": "Pukulan keras menukik ke bawah dalam bulu tangkis disebut ...", "o": ["Smash", "Lob", "Servis", "Netting"], "e": "Smash adalah pukulan keras dari atas yang menukik ke lapangan lawan."},
    {"l": 3, "q": "Satu gim bulu tangkis dimenangkan dengan mencapai angka ...", "o": ["21", "11", "15", "25"], "e": "Gim bulu tangkis dimenangkan dengan 21 poin dan selisih minimal 2 poin."},
    {"l": 1, "q": "Lari cepat jarak pendek seperti 100 meter disebut ...", "o": ["Lari sprint", "Maraton", "Estafet", "Lari gawang"], "e": "Lari 100 meter adalah nomor lari jarak pendek atau sprint."},
    {"l": 2, "q": "Berapa pelari dalam satu regu lari estafet biasa?", "o": ["4", "2", "3", "5"], "e": "Estafet biasa dilakukan oleh 4 pelari yang saling mengoper tongkat."},
    {"l": 2, "q": "Tumpuan kaki pada lompat jauh dilakukan di ...", "o": ["Papan tumpu", "Palang", "Lingkaran", "Peti"], "e": "Pelompat menolak pada papan tumpu sebelum mendarat di bak pasir."},
    {"l": 3, "q": "Nomor atletik yang melempar bola logam berat adalah ...", "o": ["Tolak peluru", "Lempar lembing", "Lempar cakram", "Lompat tinggi"], "e": "Tolak peluru menggunakan bola logam berat yang didorong dari bahu."},
    {"l": 1, "q": "Sebelum berolahraga sebaiknya kita melakukan ...", "o": ["Pemanasan", "Tidur", "Makan banyak", "Langsung bertanding"], "e": "Pemanasan menyiapkan otot dan mencegah cedera."},
    {"l": 2, "q": "Lari jarak jauh terutama melatih kebugaran ...", "o": ["Daya tahan jantung dan paru", "Kelentukan", "Keseimbangan", "Ketepatan"], "e": "Lari jarak jauh meningkatkan daya tahan jantung dan paru-paru."},
    {"l": 3, "q": "Menyentuh ujung kaki dengan tangan saat berdiri melatih ...", "o": ["Kelentukan", "Kekuatan", "Kecepatan", "Daya ledak"], "e": "Gerakan itu meregangkan otot sehingga melatih kelentukan."},
    {"l": 1, "q": "Mengapa kita perlu minum air putih setelah berolahraga?", "o": ["Mengganti cairan yang hilang lewat keringat", "Agar cepat mengantuk", "Agar otot mengecil", "Agar tidak perlu makan"], "e": "Saat berkeringat tubuh kehilangan cairan yang harus diganti."},
    {"l": 2, "q": "Berapa jam tidur yang dianjurkan untuk anak usia sekolah?", "o": ["9–11 jam", "3–4 jam", "5–6 jam", "14–16 jam"], "e": "Anak usia sekolah butuh sekitar 9–11 jam tidur agar tubuh pulih."},
    {"l": 3, "q": "Zat gizi sumber tenaga utama adalah ...", "o": ["Karbohidrat", "Vitamin", "Mineral", "Air"], "e": "Karbohidrat, seperti nasi dan roti, adalah sumber tenaga utama."},
    {"l": 1, "q": "Kartu kuning dalam sepak bola berarti ...", "o": ["Peringatan", "Pemain dikeluarkan", "Gol sah", "Pergantian pemain"], "e": "Kartu kuning adalah peringatan untuk pemain."},
    {"l": 2, "q": "Pemain yang diberi kartu merah harus ...", "o": ["Keluar dari lapangan", "Mengulang tendangan", "Mengambil penalti", "Melanjutkan bermain"], "e": "Kartu merah berarti pemain dikeluarkan dan tidak boleh diganti."},
    {"l": 1, "q": "Bermain jujur dan menghormati lawan disebut ...", "o": ["Sportivitas (fair play)", "Curang", "Egois", "Provokasi"], "e": "Sportivitas berarti jujur, adil, dan menghargai lawan."},
    {"l": 3, "q": "Satu pertandingan basket resmi terdiri dari berapa kuarter?", "o": ["4", "2", "3", "5"], "e": "Basket dimainkan dalam 4 kuarter."},
    {"l": 1, "q": "Alat yang digunakan untuk memukul bola dalam permainan kasti adalah ...", "o": ["Tongkat pemukul", "Raket", "Bet tenis meja", "Stik hoki"], "e": "Permainan kasti menggunakan tongkat pemukul kayu."},
    {"l": 1, "q": "Gerakan memutar lengan sebelum melempar bola membantu melatih ...", "o": ["Kelenturan bahu", "Kekuatan kaki", "Keseimbangan kepala", "Daya tahan napas"], "e": "Memutar lengan melemaskan sendi dan otot bahu."},
    {"l": 1, "q": "Olahraga renang dilakukan di ...", "o": ["Kolam renang", "Lapangan rumput", "Lintasan lari", "Matras"], "e": "Renang dilakukan di air atau kolam renang."},
    {"l": 1, "q": "Sikap awal sebelum melakukan lari sprint adalah ...", "o": ["Start jongkok", "Start berdiri", "Start melayang", "Duduk bersila"], "e": "Lari jarak pendek menggunakan start jongkok."},
    {"l": 1, "q": "Bagian kaki yang paling sering digunakan untuk menendang bola jarak dekat adalah ...", "o": ["Kaki bagian dalam", "Tumit", "Ujung jari kaki", "Lutut"], "e": "Kaki bagian dalam memberikan akurasi tendangan yang baik."},
    {"l": 1, "q": "Pukulan tinggi ke arah belakang lapangan lawan dalam bulu tangkis disebut ...", "o": ["Lob", "Smash", "Dropshot", "Netting"], "e": "Pukulan lob melambungkan kok tinggi ke area belakang lawan."},
    {"l": 1, "q": "Setelah selesai berolahraga sebaiknya kita melakukan ...", "o": ["Pendinginan", "Lari cepat", "Lompat tinggi", "Makan es batu"], "e": "Pendinginan membantu menurunkan detak jantung secara bertahap."},
    {"l": 1, "q": "Induk organisasi sepak bola di Indonesia adalah ...", "o": ["PSSI", "PBSI", "PBVSI", "PERBASI"], "e": "PSSI adalah Persatuan Sepak Bola Seluruh Indonesia."},
    {"l": 1, "q": "Push-up terutama melatih kekuatan otot ...", "o": ["Lengan dan dada", "Kaki dan betis", "Leher", "Jari kaki"], "e": "Push-up melatih otot lengan, bahu, dan dada."},
    {"l": 1, "q": "Sit-up adalah latihan untuk menguatkan otot ...", "o": ["Perut", "Punggung bawah", "Betis", "Lengan bawah"], "e": "Sit-up berfokus pada penguatan otot perut."},
    {"l": 2, "q": "Induk organisasi bulu tangkis di Indonesia adalah ...", "o": ["PBSI", "PSSI", "PASI", "PRSI"], "e": "PBSI adalah Persatuan Bulu Tangkis Seluruh Indonesia."},
    {"l": 2, "q": "Pemain bola voli yang bertugas khusus bertahan dan memakai seragam berbeda disebut ...", "o": ["Libero", "Tosser", "Smasher", "Server"], "e": "Libero adalah pemain bertahan spesialis dalam bola voli."},
    {"l": 2, "q": "Operan bola basket dengan cara memantulkannya ke lantai disebut ...", "o": ["Bounce pass", "Chest pass", "Overhead pass", "Baseball pass"], "e": "Bounce pass adalah umpan pantul ke lantai menuju rekan setim."},
    {"l": 2, "q": "Gaya renang yang gerakannya menyerupai katak adalah gaya ...", "o": ["Dada", "Bebas", "Punggung", "Kupu-kupu"], "e": "Gaya dada sering disebut gaya katak karena gerakan kaki dan tangannya."},
    {"l": 2, "q": "Tendangan sudut dalam sepak bola diberikan apabila bola keluar melewati garis gawang setelah menyentuh ...", "o": ["Pemain bertahan", "Penyerang", "Wasit", "Tiang gawang"], "e": "Jika bola terakhir disentuh tim bertahan, lawan mendapat tendangan sudut."},
    {"l": 2, "q": "Gerakan berguling ke depan di atas matras disebut ...", "o": ["Forward roll", "Backward roll", "Cartwheel", "Handstand"], "e": "Forward roll adalah gerakan guling depan dalam senam lantai."},
    {"l": 2, "q": "Jarak lari maraton resmi adalah sekitar ...", "o": ["42,195 km", "10 km", "21 km", "5 km"], "e": "Maraton penuh memiliki jarak standar 42,195 kilometer."},
    {"l": 2, "q": "Alat yang dioper antar pelari dalam lomba lari estafet adalah ...", "o": ["Tongkat estafet", "Bola kecil", "Bendera", "Simpai"], "e": "Pelari estafet memindahkan tongkat estafet di zona pergantian."},
    {"l": 2, "q": "Pukulan pelan dalam bulu tangkis yang jatuh tipis di dekat net disebut ...", "o": ["Dropshot", "Smash", "Drive", "Clear"], "e": "Dropshot mengarahkan kok jatuh dekat net lawan."},
    {"l": 2, "q": "Latihan berdiri dengan satu kaki selama 30 detik melatih ...", "o": ["Keseimbangan", "Kecepatan", "Daya ledak", "Kelincahan"], "e": "Berdiri satu kaki melatih keseimbangan statis tubuh."},
    {"l": 3, "q": "Peraturan waktu maksimal penguasaan bola di area bersyarat lawan dalam basket adalah ...", "o": ["3 detik", "5 detik", "8 detik", "24 detik"], "e": "Pemain penyerang tidak boleh berada di paint area lawan lebih dari 3 detik."},
    {"l": 3, "q": "Waktu maksimal sebuah tim basket untuk melakukan tembakan ke ring adalah ...", "o": ["24 detik", "14 detik", "30 detik", "10 detik"], "e": "Shot clock dalam permainan bola basket adalah 24 detik."},
    {"l": 3, "q": "Posisi offside dalam sepak bola tidak berlaku apabila pemain menerima bola langsung dari ...", "o": ["Lemparan ke dalam", "Umpan terobosan", "Tendangan bebas tidak langsung", "Pantulan kiper"], "e": "Tidak ada pelanggaran offside dari lemparan ke dalam, tendangan gawang, dan tendangan sudut."},
    {"l": 3, "q": "Jika skor bulu tangkis imbang 20–20, pertandingan dilanjutkan hingga selisih 2 poin dengan batas maksimal angka ...", "o": ["30", "25", "28", "35"], "e": "Pada skor 29–29, pemain yang mencapai angka 30 lebih dulu memenangkan gim."},
    {"l": 3, "q": "Nomor lompat atletik yang menggunakan galah lentur untuk melewati mistar disebut ...", "o": ["Lompat galah", "Lompat tinggi", "Lompat jauh", "Lompat jangkit"], "e": "Lompat galah memakai galah panjang untuk melampaui mistar tinggi."},
    {"l": 3, "q": "Kemampuan tubuh mengubah arah gerak dengan cepat tanpa kehilangan keseimbangan disebut ...", "o": ["Kelincahan (agility)", "Kekuatan", "Kelentukan", "Daya tahan"], "e": "Kelincahan adalah kemampuan mengubah posisi dan arah tubuh secara cepat."},
    {"l": 3, "q": "Vitamin yang membantu penyerapan kalsium untuk kesehatan tulang adalah ...", "o": ["Vitamin D", "Vitamin C", "Vitamin B1", "Vitamin K"], "e": "Vitamin D berperan penting menjaga kekuatan tulang bersama kalsium."},
    {"l": 3, "q": "Dalam permainan bola voli, rotasi posisi pemain dilakukan searah ...", "o": ["Jarum jam", "Berlawanan jarum jam", "Bebas", "Zig-zag"], "e": "Tim yang merebut hak servis melakukan rotasi satu posisi searah jarum jam."},
    {"l": 3, "q": "Induk organisasi atletik internasional dikenal dengan nama ...", "o": ["World Athletics", "FIFA", "FIBA", "BWF"], "e": "World Athletics (dahulu IAAF) adalah badan pengatur atletik dunia."},
    {"l": 3, "q": "Denyut nadi istirahat normal pada anak usia sekolah berkisar antara ...", "o": ["70–100 kali per menit", "20–40 kali per menit", "140–180 kali per menit", "10–15 kali per menit"], "e": "Denyut nadi normal anak saat istirahat sekitar 70–100 denyut per menit."}
]

# ==============================================================================
# GENERATOR SOAL MATEMATIKA DINAMIS (PYTHON BACKEND)
# ==============================================================================
def generate_wrong_options(ans, count=3):
    """Menghasilkan pilihan jawaban salah yang realistis dan dekat dengan jawaban benar."""
    wrongs = set()
    spread = max(3, int(abs(ans) * 0.2))
    attempts = 0
    while len(wrongs) < count and attempts < 100:
        attempts += 1
        delta = random.randint(1, spread + 2) * random.choice([-1, 1])
        cand = ans + delta
        if cand >= 0 and cand != ans:
            wrongs.add(cand)
    while len(wrongs) < count:
        cand = ans + random.randint(1, 10)
        if cand != ans:
            wrongs.add(cand)
    return [str(w) for w in list(wrongs)[:count]]

def math_add(lvl):
    m = [25, 150, 999][lvl - 1]
    a, b = random.randint(2, m), random.randint(2, m)
    ans = a + b
    return {"q": f"{a} + {b} = ...", "a": str(ans), "w": generate_wrong_options(ans), "e": f"{a} + {b} = {ans}"}

def math_sub(lvl):
    m = [25, 150, 999][lvl - 1]
    a = random.randint(5, m + 10)
    b = random.randint(2, a - 1)
    ans = a - b
    return {"q": f"{a} − {b} = ...", "a": str(ans), "w": generate_wrong_options(ans), "e": f"{a} − {b} = {ans}"}

def math_mul(lvl):
    lim_a = [6, 12, 18][lvl - 1]
    lim_b = [6, 12, 15][lvl - 1]
    a, b = random.randint(2, lim_a), random.randint(2, lim_b)
    ans = a * b
    return {"q": f"{a} × {b} = ...", "a": str(ans), "w": generate_wrong_options(ans), "e": f"{a} × {b} = {ans}"}

def math_div(lvl):
    b = random.randint(2, [6, 10, 14][lvl - 1])
    c = random.randint(2, [6, 12, 18][lvl - 1])
    a = b * c
    return {"q": f"{a} ÷ {b} = ...", "a": str(c), "w": generate_wrong_options(c), "e": f"{a} ÷ {b} = {c}, karena {b} × {c} = {a}"}

def math_frac(lvl):
    n = random.randint(4, [6, 10, 14][lvl - 1])
    a = random.randint(1, max(1, n - 2))
    b = random.randint(1, max(1, n - 1 - a))
    s = a + b
    ans = f"{s}/{n}"
    w1 = f"{s + 1}/{n}"
    w2 = f"{s - 1 if s > 1 else s + 2}/{n}"
    w3 = f"{s}/{n * 2}"
    return {"q": f"{a}/{n} + {b}/{n} = ...", "a": ans, "w": [w1, w2, w3], "e": f"Penyebut sama, jadi pembilang dijumlahkan: {a} + {b} = {s}. Hasilnya {ans}"}

def math_shape(lvl):
    s = random.randint(2, [6, 12, 20][lvl - 1])
    p = random.randint(s + 1, s + [5, 8, 12][lvl - 1])
    t = random.randint(2, 8) * 2
    choices = [
        {"q": f"Luas persegi dengan sisi {s} cm adalah ... cm²", "a": s * s, "e": f"Luas persegi = sisi × sisi = {s} × {s} = {s * s}"},
        {"q": f"Luas persegi panjang dengan p = {p} cm dan l = {s} cm adalah ... cm²", "a": p * s, "e": f"Luas = p × l = {p} × {s} = {p * s}"},
        {"q": f"Keliling persegi panjang dengan p = {p} cm dan l = {s} cm adalah ... cm", "a": 2 * (p + s), "e": f"Keliling = 2 × (p + l) = 2 × ({p} + {s}) = {2 * (p + s)}"},
        {"q": f"Luas segitiga dengan alas {p * 2} cm dan tinggi {t} cm adalah ... cm²", "a": p * t, "e": f"Luas = ½ × alas × tinggi = ½ × {p * 2} × {t} = {p * t}"}
    ]
    ch = random.choice(choices)
    ans = ch["a"]
    return {"q": ch["q"], "a": str(ans), "w": generate_wrong_options(ans), "e": ch["e"]}

def math_solid(lvl):
    s = random.randint(2, [4, 6, 10][lvl - 1])
    p = random.randint(2, [5, 8, 12][lvl - 1])
    l = random.randint(2, 5)
    t = random.randint(2, 5)
    choices = [
        {"q": f"Volume kubus dengan rusuk {s} cm adalah ... cm³", "a": s ** 3, "e": f"Volume kubus = s × s × s = {s ** 3}"},
        {"q": f"Volume balok dengan p = {p} cm, l = {l} cm, t = {t} cm adalah ... cm³", "a": p * l * t, "e": f"Volume balok = p × l × t = {p * l * t}"},
        {"q": f"Luas permukaan kubus dengan rusuk {s} cm adalah ... cm²", "a": 6 * s * s, "e": f"Kubus punya 6 sisi persegi: 6 × {s} × {s} = {6 * s * s}"}
    ]
    ch = random.choice(choices)
    ans = ch["a"]
    return {"q": ch["q"], "a": str(ans), "w": generate_wrong_options(ans), "e": ch["e"]}

def math_story(lvl):
    m = [12, 35, 95][lvl - 1]
    a = random.randint(5, m) + 5
    b = random.randint(2, max(2, a - 2))
    c = random.randint(2, [6, 12, 16][lvl - 1])
    k = random.randint(2, 7)
    choices = [
        {"q": f"Rina punya {a} kelereng. Ia memberi {b} kelereng kepada Budi. Sisa kelereng Rina adalah ...", "a": a - b, "e": f"{a} − {b} = {a - b}"},
        {"q": f"Ibu membeli {k} kantong jeruk. Setiap kantong berisi {c} buah. Jumlah seluruh jeruk adalah ...", "a": k * c, "e": f"{k} × {c} = {k * c}"},
        {"q": f"Ani punya {a} stiker, lalu diberi {b} stiker oleh kakaknya. Jumlah stiker Ani sekarang ...", "a": a + b, "e": f"{a} + {b} = {a + b}"},
        {"q": f"Sebuah bus membawa {a} penumpang. Di halte turun {b} orang. Penumpang yang tersisa adalah ...", "a": a - b, "e": f"{a} − {b} = {a - b}"}
    ]
    ch = random.choice(choices)
    ans = ch["a"]
    return {"q": ch["q"], "a": str(ans), "w": generate_wrong_options(ans), "e": ch["e"]}

def math_mix(lvl):
    if lvl == 1:
        a, b, c = random.randint(2, 10), random.randint(2, 10), random.randint(1, 8)
        ans = a + b - c
        return {"q": f"{a} + {b} − {c} = ...", "a": str(ans), "w": generate_wrong_options(ans), "e": f"{a} + {b} = {a+b}, lalu dikurangi {c} = {ans}"}
    elif lvl == 2:
        a, b, c = random.randint(2, 8), random.randint(2, 8), random.randint(2, 15)
        ans = a * b + c
        return {"q": f"({a} × {b}) + {c} = ...", "a": str(ans), "w": generate_wrong_options(ans), "e": f"{a} × {b} = {a*b}, lalu ditambah {c} = {ans}"}
    else:
        a, b, c = random.randint(4, 12), random.randint(3, 10), random.randint(2, 9)
        ans = a * b - c
        return {"q": f"({a} × {b}) − {c} = ...", "a": str(ans), "w": generate_wrong_options(ans), "e": f"{a} × {b} = {a*b}, lalu dikurangi {c} = {ans}"}

def math_unit(lvl):
    if lvl == 1:
        j = random.randint(1, 5)
        ans = j * 60
        return {"q": f"{j} jam sama dengan ... menit", "a": str(ans), "w": generate_wrong_options(ans), "e": f"1 jam = 60 menit, jadi {j} × 60 = {ans} menit"}
    elif lvl == 2:
        m = random.randint(2, 15)
        ans = m * 100
        return {"q": f"{m} meter sama dengan ... cm", "a": str(ans), "w": generate_wrong_options(ans), "e": f"1 meter = 100 cm, jadi {m} × 100 = {ans} cm"}
    else:
        kg = random.randint(2, 12)
        g = random.choice([250, 500, 750])
        ans = kg * 1000 + g
        return {"q": f"{kg} kg + {g} gram = ... gram", "a": str(ans), "w": generate_wrong_options(ans), "e": f"{kg} kg = {kg*1000} gram, ditambah {g} = {ans} gram"}

# ==============================================================================
# KELAS BACKEND PERMAINAN (PYTHON ENGINE)
# ==============================================================================
class SnakeLadderBackend:
    def __init__(self, save_dir=None):
        if save_dir is None:
            save_dir = os.path.dirname(os.path.abspath(__file__))
        self.save_file_path = os.path.join(save_dir, SAVE_FILE_NAME)

    def save_game(self, data):
        """Menyimpan seluruh kondisi permainan ke file JSON lokal."""
        try:
            with open(self.save_file_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return {"status": "ok", "message": "Progres tersimpan di file lokal."}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def load_game(self):
        """Memuat progres permainan yang sebelumnya tersimpan."""
        try:
            if os.path.exists(self.save_file_path):
                with open(self.save_file_path, "r", encoding="utf-8") as f:
                    return json.load(f)
        except Exception as e:
            print(f"[BACKEND] Gagal membaca save game: {e}")
        return None

    def clear_save(self):
        """Menghapus save game saat permainan telah selesai / dimenangkan."""
        try:
            if os.path.exists(self.save_file_path):
                os.remove(self.save_file_path)
            return {"status": "ok"}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def roll_dice(self):
        """Kocok dadu menghasilkan nilai 1 s.d 6."""
        return random.randint(1, 6)

    def _pick_from_bank(self, bank, level, used_list):
        """Memilih soal dari bank soal statis sesuai level adaptif tanpa pengulangan."""
        exact_pool = [x for x in bank if x["l"] == level and x["q"] not in used_list]
        if exact_pool:
            chosen = random.choice(exact_pool)
        else:
            pool = [x for x in bank if x["l"] <= level and x["q"] not in used_list]
            if not pool:
                pool = [x for x in bank if x["q"] not in used_list]
            if not pool:
                pool = [x for x in bank if x["l"] <= level] or bank
            chosen = random.choice(pool)
        opts = list(chosen["o"])
        return {
            "q": chosen["q"],
            "o": opts,
            "e": chosen["e"],
            "ans": opts[0]
        }

    def generate_question(self, category, level, used_list=None):
        """Menghasilkan soal Matematika, Penjas Orkes, atau Kronologi Sejarah Indonesia sesuai kategori & level."""
        if used_list is None:
            used_list = []

        if category == "mat":
            generators = [math_add, math_sub, math_mul, math_div, math_frac, math_shape, math_solid, math_story, math_mix, math_unit]
            attempts = 0
            q_res = None
            while attempts < 80:
                gen_fn = random.choice(generators)
                cand = gen_fn(level)
                if cand["q"] not in used_list:
                    q_res = cand
                    break
                attempts += 1
            if not q_res:
                q_res = random.choice(generators)(level)

            opts = [q_res["a"]] + list(q_res["w"][:3])
            return {
                "q": q_res["q"],
                "o": opts,
                "e": q_res["e"],
                "ans": q_res["a"]
            }

        bank = PJ_DATA if category == "pj" else SEJ_DATA
        return self._pick_from_bank(bank, level, used_list)

    def compute_movement(self, current_pos, dice_val):
        """Menghitung perpindahan pion, tangga, ular, dan aturan kotak 100."""
        target = current_pos + dice_val
        if target > 100:
            return {
                "over_100": True,
                "target": current_pos,
                "final_pos": current_pos,
                "jump": None,
                "is_ladder": False,
                "is_snake": False,
                "is_win": False
            }

        jump = None
        is_ladder = False
        is_snake = False
        final_pos = target

        if target in LADDERS:
            jump = LADDERS[target]
            is_ladder = True
            final_pos = jump
        elif target in SNAKES:
            jump = SNAKES[target]
            is_snake = True
            final_pos = jump

        return {
            "over_100": False,
            "target": target,
            "final_pos": final_pos,
            "jump": jump,
            "is_ladder": is_ladder,
            "is_snake": is_snake,
            "is_win": (final_pos == 100)
        }

    def validate_answer(self, user_answer, correct_answer):
        """Memvalidasi ketepatan jawaban pemain."""
        return str(user_answer).strip() == str(correct_answer).strip()


# ==============================================================================
# JEMBATAN API JS-PYTHON (PYWEBVIEW BRIDGE)
# ==============================================================================
class PyBridge:
    def __init__(self, backend):
        self.backend = backend

    def save_game(self, data):
        return self.backend.save_game(data)

    def load_game(self):
        return self.backend.load_game()

    def clear_save(self):
        return self.backend.clear_save()

    def roll_dice(self):
        return self.backend.roll_dice()

    def get_question(self, category, level, used_list):
        return self.backend.generate_question(category, level, used_list)

    def compute_movement(self, current_pos, dice_val):
        return self.backend.compute_movement(current_pos, dice_val)

    def validate_answer(self, user_answer, correct_answer):
        return self.backend.validate_answer(user_answer, correct_answer)


# ==============================================================================
# TEMPLATE LENGKAP HTML, CSS, SVG & JS (100% VISUAL & AUDIO ASLI)
# ==============================================================================
HTML_CONTENT = r"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Snake &amp; Ladder Education – Petualangan Cerdas</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Baloo+2:wght@500;700;800&display=swap">
<style>
*{box-sizing:border-box;margin:0}
:root{--ink:#2b1b5a;--yel:#ffd23f;--grn:#2fd37f;--pink:#ff5fa2}
html,body{min-height:100%}
body{font-family:'Baloo 2',system-ui,sans-serif;color:var(--ink);background:linear-gradient(160deg,#6dd5ff 0%,#9b7bff 50%,#57e39a 100%) fixed;overflow-x:hidden}
[hidden]{display:none!important}
.scr{display:none;min-height:100vh;padding:14px;flex-direction:column;align-items:center;justify-content:center;gap:12px;text-align:center}
.scr.on{display:flex}
h1{font-size:clamp(2rem,7vw,3.8rem);line-height:1;font-weight:800;color:#fff;text-shadow:0 4px 0 #5b3fc4,0 8px 18px #2b1b5a66}
.sub{font-size:1.6rem;font-weight:800;color:var(--yel);text-shadow:0 3px 0 #b8860b}
#menu h1{animation:drop .9s cubic-bezier(.3,1.6,.5,1) both}
#menu .ill{width:min(320px,80vw);animation:float 3s ease-in-out infinite}
@keyframes drop{from{transform:translateY(-120px) scale(.8);opacity:0}}
@keyframes float{50%{transform:translateY(-8px)}}
.btn{font:inherit;font-weight:800;font-size:1.1rem;border:0;border-radius:18px;padding:8px 22px;background:var(--yel);color:var(--ink);box-shadow:0 5px 0 #c99a00;cursor:pointer;transition:transform .1s}
.btn:active:not(:disabled){transform:translateY(4px);box-shadow:0 1px 0 #c99a00}
.btn.g{background:var(--grn);box-shadow:0 5px 0 #14935a}
.btn.p{background:var(--pink);color:#fff;box-shadow:0 5px 0 #c42f78}
.btn.w{background:#fff;box-shadow:0 5px 0 #b9b2d8}
.btn.big{font-size:1.4rem;padding:10px 34px}
.btn:disabled{opacity:.5;cursor:not-allowed}
.btn:focus-visible,.opt:focus-visible,.ib:focus-visible{outline:3px solid #fff;outline-offset:2px}
.card{background:#fffffff2;border-radius:24px;padding:18px;box-shadow:0 10px 30px #2b1b5a40}
.wide{width:min(640px,96vw)}
.row{display:flex;gap:10px;justify-content:center;flex-wrap:wrap;margin:8px 0}
h2{font-size:1.6rem;font-weight:800}h3{margin-top:10px}
.prow{display:flex;gap:8px;align-items:center;margin:6px 0}
.prow input{flex:1;font:inherit;font-size:1.1rem;padding:6px 12px;border-radius:14px;border:3px solid #d9d2ff;min-width:0}
.avb{width:52px;height:52px;border-radius:50%;border:5px solid;background:#fff;font-size:1.7rem;cursor:pointer}
.cat{flex:1 1 220px;font:inherit;border:4px solid #d9d2ff;background:#fff;border-radius:20px;padding:12px;cursor:pointer;font-size:2rem;display:flex;flex-direction:column;align-items:center;color:var(--ink)}
.cat b{font-size:1.2rem}.cat small{font-size:.85rem;line-height:1.2}
.cat.sel{border-color:var(--grn);background:#e4fff0;transform:scale(1.03)}

.bar{width:100%;max-width:1000px;display:flex;justify-content:space-between;align-items:center}
.logo{color:#fff;font-size:1.4rem;text-shadow:0 2px 0 #5b3fc4}
.ib{font-size:1.2rem;width:42px;height:42px;border:0;border-radius:50%;background:#fff;margin-left:6px;cursor:pointer;box-shadow:0 3px 0 #b9b2d8}
#game{justify-content:flex-start}
.gm{display:flex;flex-wrap:wrap;gap:14px;justify-content:center;align-items:flex-start;width:100%}
#bw{--w:min(94vw,calc(100vh - 90px),660px);position:relative;width:var(--w);height:var(--w);border-radius:14px;border:6px solid #fff;box-shadow:0 10px 30px #2b1b5a55;background:#fff;overflow:hidden}
#grid{display:grid;grid-template-columns:repeat(10,1fr);grid-template-rows:repeat(10,1fr);width:100%;height:100%}
.cell{position:relative;display:flex;align-items:center;justify-content:center;font-size:calc(var(--w)*.04);border:1px solid #ffffff99}
.cell small{position:absolute;top:1px;left:3px;font-size:calc(var(--w)*.022);font-weight:800;opacity:.7}
#sv,#pawns{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}
.rail{stroke:#a8692f;stroke-width:1;stroke-linecap:round}.rung{stroke:#d18b3f;stroke-width:.8;stroke-linecap:round}
.sn{fill:none;stroke-width:2.8;stroke-linecap:round}.sn2{fill:none;stroke:#fff;stroke-opacity:.55;stroke-width:.7;stroke-dasharray:1 2;stroke-linecap:round}
.pawn{position:absolute;width:5.4%;height:5.4%;transform:translate(-50%,-50%);border-radius:50%;border:2px solid #fff;display:flex;align-items:center;justify-content:center;font-size:calc(var(--w)*.04);box-shadow:0 3px 6px #0006;transition:left .25s,top .25s;animation:hop .5s infinite alternate}
.pawn.slow{transition:left 1s ease-in-out,top 1s ease-in-out}
@keyframes hop{to{margin-top:-3px}}
.side{width:min(320px,94vw);display:flex;flex-direction:column;gap:10px;align-items:stretch;text-align:left}
#status{font-size:1.1rem;text-align:center}
.dz{display:flex;align-items:center;justify-content:center;gap:12px}
#dice{width:84px;height:84px;font-size:3.6rem;line-height:84px;text-align:center;background:#fff;border-radius:18px;box-shadow:0 6px 0 #b9b2d8,0 0 0 4px var(--yel)}
#dice.spin{animation:spin .5s linear infinite}
@keyframes spin{to{transform:rotateX(360deg) rotateY(360deg)}}
#dv{font-weight:800;font-size:1.2rem}
.pr{display:flex;align-items:center;gap:8px;padding:5px 8px;border-radius:14px;border:3px solid transparent;background:#f3efff}
.pr i{width:12px;height:12px;border-radius:50%;flex:none}.pr .av{font-size:1.4rem}.pr div{flex:1;line-height:1.1;min-width:0}.pr small{display:block}.pr b{overflow-wrap:anywhere}.pr em{font-style:normal;font-size:.85rem;white-space:nowrap}
.pr.act{border-color:var(--yel);background:#fff7d1;animation:pulse 1s infinite alternate}
@keyframes pulse{to{transform:scale(1.03)}}
#cinfo{text-align:center;opacity:.7}

.ov{position:fixed;inset:0;background:#1a0f4099;display:none;align-items:center;justify-content:center;padding:12px;z-index:20;overflow:auto}
.ov.on{display:flex}
.qb{width:min(560px,96vw);display:flex;flex-direction:column;gap:10px;text-align:center;max-height:96vh;overflow:auto}
.tb{height:12px;border-radius:9px;background:#e6e0ff;overflow:hidden}.tb i{display:block;height:100%;width:100%;background:var(--grn);transition:width .1s linear}
.qh{font-weight:800}
#qtxt{font-size:1.45rem}
#opts{display:grid;gap:8px}
.opt{font:inherit;font-size:1.1rem;display:flex;gap:10px;align-items:center;text-align:left;padding:8px 12px;border:4px solid #d9d2ff;border-radius:16px;background:#fff;cursor:pointer;color:var(--ink)}
.opt b{background:var(--ink);color:#fff;border-radius:50%;min-width:30px;height:30px;display:flex;align-items:center;justify-content:center}
.opt.sel{border-color:#9b7bff;background:#efeaff}.opt.good{border-color:var(--grn);background:#d9ffe9}.opt.bad{border-color:#ff5757;background:#ffe3e3}
#fb{font-size:1.3rem;font-weight:800;min-height:0}#fb.ok{color:#0e9a55;animation:pop .5s}#fb.no{color:#e23b3b;animation:shake .4s}
#ex{background:#fff7d1;border-radius:14px;padding:8px;font-size:.95rem}#ex:empty{display:none}
@keyframes pop{from{transform:scale(.3)}60%{transform:scale(1.2)}}
@keyframes shake{25%{transform:translateX(-8px)}75%{transform:translateX(8px)}}
#toast{position:fixed;left:50%;top:18%;transform:translateX(-50%) scale(.6);background:#fff;padding:10px 22px;border-radius:20px;font-weight:800;font-size:1.3rem;box-shadow:0 8px 24px #0005;opacity:0;pointer-events:none;z-index:40;transition:.3s;text-align:center}
#toast.on{opacity:1;transform:translateX(-50%) scale(1)}#toast.up{background:#d9ffe9}#toast.dn{background:#ffe3e3}
.trophy{font-size:4rem;animation:float 1.5s infinite}
#wstat table{width:100%;border-collapse:collapse;margin:8px 0}#wstat td,#wstat th{padding:4px 6px;border-bottom:2px solid #eee}
#cf{position:fixed;inset:0;pointer-events:none;overflow:hidden}
#cf i{position:absolute;top:-20px;width:10px;height:16px;animation:fall linear infinite}
@keyframes fall{to{top:105%;rotate:720deg}}
.hl{text-align:left;font-size:.95rem;max-height:50vh;overflow:auto}.hl p{margin:2px 0}
@media(max-width:700px){.side{order:2}.logo{font-size:1.1rem}}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}


/* =========================================================
   VISUAL UPGRADE – DEKORASI TAMBAHAN (CSS ONLY)
   Logika Python, JavaScript, soal, tombol, dan fitur asli
   tetap dipertahankan.
   ========================================================= */
:root{
  --ink:#26345f;
  --yel:#ffe16b;
  --grn:#35d99a;
  --pink:#ff70ad;
  --glass:rgba(255,255,255,.92);
}
body{
  background:
    radial-gradient(circle at 8% 12%,rgba(255,255,255,.48) 0 2px,transparent 3px),
    radial-gradient(circle at 88% 18%,rgba(255,255,255,.35) 0 3px,transparent 4px),
    radial-gradient(circle at 76% 82%,rgba(255,255,255,.28) 0 2px,transparent 3px),
    linear-gradient(145deg,#42c8ef 0%,#7c8df2 42%,#9b78df 72%,#45d9a0 100%) fixed;
  background-size:120px 120px,170px 170px,140px 140px,auto;
}
body:before,body:after{
  content:"";
  position:fixed;
  z-index:-1;
  width:210px;height:75px;
  border-radius:80px;
  background:rgba(255,255,255,.20);
  filter:blur(1px);
  pointer-events:none;
}
body:before{top:8%;left:-55px;box-shadow:28px -20px 0 -8px rgba(255,255,255,.20),65px 2px 0 -12px rgba(255,255,255,.20)}
body:after{right:-70px;bottom:10%;transform:scale(1.25);box-shadow:-25px -18px 0 -8px rgba(255,255,255,.18),-65px 2px 0 -12px rgba(255,255,255,.18)}
.scr{position:relative}
#menu{gap:15px;padding:28px 14px}
#menu:before{
  content:"⭐  🎲  🐍  🪜  ⭐";
  color:#fff;
  font-size:clamp(1rem,3vw,1.5rem);
  letter-spacing:8px;
  text-shadow:0 3px 8px #35206b66;
  animation:float 3.5s ease-in-out infinite;
}
#menu:after{
  content:"BELAJAR • BERMAIN • MENANG";
  color:#fff;
  font-size:.85rem;
  font-weight:800;
  letter-spacing:3px;
  padding:7px 16px;
  border:1px solid #ffffff88;
  border-radius:999px;
  background:#ffffff22;
  box-shadow:0 5px 18px #30206422;
}
#menu .ill{
  width:min(350px,82vw);
  padding:12px;
  border:3px solid #ffffffaa;
  border-radius:28px;
  background:linear-gradient(135deg,#ffffff55,#ffffff18);
  box-shadow:0 15px 35px #30206433,inset 0 0 22px #ffffff44;
}
#menu h1{filter:drop-shadow(0 7px 10px #30206444);letter-spacing:1px}
#menu .sub{font-size:clamp(1.25rem,4vw,1.8rem)}
#menu .btn{min-width:min(290px,82vw);border:2px solid #ffffff88}
#menu .btn:hover{transform:translateY(-3px);filter:brightness(1.06)}
.card{
  border:2px solid #ffffffc9;
  background:linear-gradient(145deg,rgba(255,255,255,.98),rgba(239,248,255,.94));
  box-shadow:0 16px 38px #26345f38,0 3px 0 #ffffff66 inset;
  backdrop-filter:blur(8px);
}
#setup .card{position:relative;overflow:hidden;padding:24px}
#setup .card:before{
  content:"🎲  PETUALANGAN DIMULAI  🐍";
  display:block;
  margin:-24px -24px 17px;
  padding:12px 8px;
  color:#fff;
  font-weight:800;
  letter-spacing:1px;
  background:linear-gradient(90deg,#5267d9,#8a62db,#ed72a9);
}
#setup h2{color:#4d55b4;text-shadow:0 2px 0 #e5e7ff}
#setup h3{color:#5360ad}
.prow input:focus{outline:none;border-color:#7b7cf2;box-shadow:0 0 0 4px #7b7cf233}
.avb{box-shadow:0 4px 10px #26345f22;transition:transform .18s,box-shadow .18s}
.avb:hover{transform:translateY(-3px) rotate(-5deg);box-shadow:0 7px 14px #26345f33}
.cat{box-shadow:0 7px 16px #26345f18;transition:transform .18s,box-shadow .18s}
.cat:hover{transform:translateY(-4px);box-shadow:0 11px 20px #26345f25}
.cat.sel{box-shadow:0 0 0 4px #35d99a44,0 10px 20px #26345f1f}
#game{padding:12px 14px 24px;gap:14px}
.bar{
  padding:9px 14px;
  border:1px solid #ffffff88;
  border-radius:20px;
  background:linear-gradient(90deg,#ffffff35,#ffffff18);
  box-shadow:0 7px 18px #26345f20;
  backdrop-filter:blur(8px);
}
.logo{font-size:1.55rem;letter-spacing:.5px}
.ib{border:2px solid #ffffff;box-shadow:0 4px 0 #a8a2d4,0 7px 12px #26345f22;transition:transform .15s}
.ib:hover{transform:translateY(-3px) rotate(-5deg)}
.gm{gap:18px}
#bw{
  border:8px solid #fff;
  border-radius:22px;
  box-shadow:0 18px 35px #17224b55,0 0 0 5px #ffffff35;
  background:linear-gradient(135deg,#fff,#eaf7ff);
}
#bw:after{
  content:"";
  position:absolute;inset:0;
  border:2px solid #ffffff99;
  border-radius:13px;
  pointer-events:none;
}
.cell{
  font-weight:800;
  text-shadow:0 1px 0 #fff9;
  border:1px solid #ffffffc9;
}
.cell:nth-child(4n+1){filter:saturate(1.12)}
.cell small{
  color:#34416e;
  text-shadow:0 1px 2px #fff;
}
.pawn{
  border:3px solid #fff;
  box-shadow:0 4px 0 #0002,0 5px 12px #17224b66,0 0 0 2px #ffffff88;
}
.side{
  border:2px solid #fff;
  border-radius:24px;
  background:linear-gradient(155deg,#fffffffa,#edf5ffef);
  box-shadow:0 15px 30px #17224b33;
}
#status{
  padding:12px 10px;
  border-radius:16px;
  color:#384477;
  background:linear-gradient(100deg,#e8f2ff,#f4eaff);
  border:1px solid #dce4ff;
}
#dice{
  border:4px solid #ffe16b;
  border-radius:22px;
  box-shadow:0 7px 0 #b9b2d8,0 0 0 5px #ffe16b55,0 10px 20px #26345f22;
  background:linear-gradient(145deg,#fff,#edf4ff);
}
#roll{border:2px solid #ffffffaa;letter-spacing:.5px}
.pr{border:2px solid #e2e6fa;box-shadow:0 3px 8px #26345f0d}
.pr.act{border-color:#ffd23f;box-shadow:0 0 0 3px #ffd23f44,0 5px 12px #26345f18}
#cinfo{padding:7px;border-radius:12px;background:#f1efff;color:#62689c}
.ov{background:linear-gradient(135deg,#171b4dcc,#47317acc);backdrop-filter:blur(5px)}
.qb{
  padding:22px;
  border:3px solid #ffffff;
  border-radius:26px;
  box-shadow:0 22px 55px #080d2d66;
}
.qb:before{
  content:"🧠  TANTANGAN CERDAS  ✨";
  display:block;
  color:#6462b8;
  font-weight:800;
  letter-spacing:1px;
  padding-bottom:8px;
  border-bottom:2px dashed #d9d2ff;
}
.tb{height:14px;border:2px solid #fff;box-shadow:0 2px 5px #26345f18}
#qtxt{color:#344477;line-height:1.25}
.opt{box-shadow:0 3px 8px #26345f0c;transition:transform .12s,border-color .12s,background .12s}
.opt:hover{transform:translateX(3px);border-color:#9b7bff}
#ans,#next{border:2px solid #ffffff99}
#fb{padding:4px;border-radius:12px}
#ex{border:1px solid #ffe18a;color:#66511d}
#win .card{position:relative;overflow:hidden;padding:28px}
#win .card:before{
  content:"✨ 🎉 🏅 🎉 ✨";
  display:block;
  font-size:1.4rem;
  letter-spacing:8px;
  margin-bottom:8px;
}
#win h2{color:#5360b4}
#win h1{margin:8px 0;color:#f09a27;text-shadow:0 4px 0 #a85b1b,0 8px 18px #2b1b5a44}
.trophy{filter:drop-shadow(0 8px 8px #e3a52b55)}
#toast{border:2px solid #fff;box-shadow:0 10px 28px #151b4b55}
#wstat{border-radius:16px;background:#f4f6ff;padding:10px;margin:12px 0}
#wstat th{color:#555db0}
.btn{border:2px solid #ffffff70;transition:transform .15s,filter .15s,box-shadow .15s}
.btn:hover:not(:disabled){filter:brightness(1.05);transform:translateY(-2px)}
.btn:active:not(:disabled){transform:translateY(2px)}
@media(max-width:700px){
  #menu:before{letter-spacing:3px}
  #setup .card{padding:16px}
  #setup .card:before{margin:-16px -16px 14px}
  .bar{gap:6px;padding:7px}
  .ib{width:36px;height:36px;font-size:1rem;margin-left:2px}
  #bw{border-width:5px;border-radius:14px}
  .side{border-radius:18px}
  .qb{padding:16px}
}
@media(min-width:900px){
  #menu .btn{min-width:310px}
  #game{padding-top:18px}
}



/* =========================================================
   MEGA DESIGN PACK – lebih ceria, penuh warna, dan meriah
   Murni CSS: tidak mengubah alur permainan maupun JavaScript.
   ========================================================= */
:root{
  --ink:#202b59;
  --yel:#ffe45e;
  --grn:#31e0a0;
  --pink:#ff62ad;
  --purple:#8058e8;
  --blue:#35bdf4;
}
body{
  background:
    radial-gradient(ellipse at 10% 8%,#fff9 0 3%,transparent 15%),
    radial-gradient(ellipse at 90% 15%,#fff7 0 2%,transparent 13%),
    radial-gradient(circle at 18% 75%,#fff5 0 5px,transparent 7px),
    radial-gradient(circle at 82% 68%,#fff6 0 4px,transparent 7px),
    linear-gradient(135deg,#26c6f4 0%,#7185ff 34%,#b66ce8 66%,#35dba8 100%) fixed;
}
.scr:before,.scr:after{
  content:"✦";position:absolute;z-index:0;pointer-events:none;
  color:#fff9;font-size:clamp(2rem,7vw,5rem);
  text-shadow:0 4px 14px #35206b35;animation:twinkle 2.8s ease-in-out infinite;
}
.scr:before{top:8%;left:5%;}
.scr:after{right:6%;bottom:8%;animation-delay:1.2s;}
@keyframes twinkle{0%,100%{opacity:.35;transform:rotate(0) scale(.8)}50%{opacity:1;transform:rotate(35deg) scale(1.25)}}
#menu{isolation:isolate;gap:17px;}
#menu h1{position:relative;z-index:1;font-size:clamp(2.3rem,8vw,4.6rem);text-shadow:0 4px 0 #5339bd,0 8px 0 #39268d,0 13px 25px #21144c66;}
#menu .sub{position:relative;z-index:1;background:linear-gradient(90deg,#fff0,#fff3,#fff0);padding:5px 22px;border-radius:30px;}
#menu .ill{position:relative;z-index:1;filter:drop-shadow(0 12px 12px #23164b55);}
#menu .btn{position:relative;z-index:1;min-height:54px;font-size:1.25rem;border-radius:999px;background:linear-gradient(100deg,#fff078,#ffc83d);box-shadow:0 7px 0 #d18b19,0 12px 22px #291a5c35;}
#menu .btn:before{content:"★";margin-right:10px;color:#fff;text-shadow:0 2px 2px #b8860b;}
.card,.side,.qb{box-shadow:0 18px 40px #1c205b42,0 3px 0 #ffffffa8 inset,0 0 0 5px #ffffff20;}
#setup .card{border:3px solid #fff;border-radius:30px;background:linear-gradient(145deg,#fff,#f0f7ff 60%,#fff0f7);}
#setup .card:after{
 content:"🌈  ⭐  🎯  ⭐  🌈";display:block;margin-top:14px;padding:7px;
 border-radius:15px;background:linear-gradient(90deg,#e6faff,#f3e9ff,#fff1d8);font-size:1.1rem;
}
#setup .prow input{background:linear-gradient(90deg,#fff,#f7f5ff);border:2px solid #c9c9ff;box-shadow:0 3px 0 #e2ddff;}
#setup .prow input:focus{transform:scale(1.01);}
.avb{transition:all .2s ease;}
.avb:hover{filter:saturate(1.4);transform:translateY(-5px) rotate(8deg) scale(1.08);}
.cat{border:3px solid #d9d4ff;background:linear-gradient(145deg,#fff,#f2f4ff);}
.cat:nth-child(1){background:linear-gradient(145deg,#fff,#e7faff);}
.cat:nth-child(2){background:linear-gradient(145deg,#fff,#fff0f6);}
.cat.sel{background:linear-gradient(145deg,#e1fff2,#d8f7ff);border-color:#20c98a;}
.bar{border:2px solid #ffffffaa;background:linear-gradient(100deg,#3b5ccfdd,#8a57cddd,#d45b9ddd);}
.logo{font-weight:800;color:#fff;text-shadow:0 3px 0 #44328e,0 5px 10px #17113d77;}
.ib{color:#5545a6;border:2px solid #fff;background:linear-gradient(145deg,#fff,#e8eaff);}
#bw{background:#fff;border:9px solid #fff;box-shadow:0 20px 45px #17143f66,0 0 0 6px #ffffff45,0 0 35px #fff8;}
.cell{background-image:linear-gradient(135deg,#ffffff25,#ffffff00);}
.cell:nth-child(5n+1){box-shadow:inset 0 0 0 2px #ffffff45;}
#sv{filter:drop-shadow(0 2px 2px #57331c66);}
.pawn{z-index:3;outline:2px solid #ffffff77;}
.side{border:3px solid #fff;background:linear-gradient(155deg,#fff,#eef5ff 58%,#fff0f8);}
#status{background:linear-gradient(100deg,#e0f8ff,#f0e6ff,#fff0d8);border:2px solid #fff;font-weight:800;box-shadow:inset 0 2px 5px #6b6bc022;}
#dice{background:linear-gradient(145deg,#fff,#fff3c7);border:5px solid #ffda46;box-shadow:0 8px 0 #d9a92c,0 0 0 5px #fff7,0 12px 22px #2c245333;}
#roll{background:linear-gradient(100deg,#ffdc4c,#ff9d45);color:#49305f;box-shadow:0 6px 0 #d87926,0 9px 15px #2c245322;}
.pr{background:linear-gradient(100deg,#f2f0ff,#fff);border:2px solid #e1ddff;}
.pr.act{background:linear-gradient(100deg,#fff4b8,#ffe0f0);border-color:#ffbd32;}
#cinfo{background:linear-gradient(90deg,#e3f8ff,#f4eaff);border:1px solid #d8d9ff;font-weight:700;}
.ov{background:radial-gradient(circle at 20% 20%,#7457d9bb,transparent 40%),linear-gradient(135deg,#161943eF,#58347deF);}
.qb{border:4px solid #fff;border-radius:30px;background:linear-gradient(145deg,#fff,#f2f5ff 70%,#fff0f6);}
.qb:before{content:"✨ LEVEL UP! • JAWAB & LANJUTKAN • ✨";background:linear-gradient(90deg,#6659ce,#b15bd2,#ed6b9e);color:#fff;border-radius:16px;padding:10px;margin:-5px -5px 5px;border:2px solid #fff;}
.qh{color:#7351bd;}
#qtxt{background:linear-gradient(100deg,#eefaff,#f6edff);border:2px dashed #b9a6ef;border-radius:18px;padding:12px;}
.opt{border:3px solid #d9d2ff;background:linear-gradient(100deg,#fff,#f8f6ff);box-shadow:0 4px 0 #e5dfff;}
.opt b{background:linear-gradient(145deg,#6555d8,#a15bd5);box-shadow:0 2px 4px #30205c55;}
.opt.sel,.opt.good,.opt.bad{box-shadow:0 4px 0 #d9d2ff;}
#fb{font-size:1.45rem;text-shadow:0 2px 0 #fff;}
#ex{background:linear-gradient(100deg,#fff6c9,#fff0df);border:2px solid #ffdc72;}
#win .card{border:4px solid #fff;border-radius:32px;background:linear-gradient(145deg,#fff,#fff5d9 45%,#ffe8f4);box-shadow:0 20px 50px #1d174f66,0 0 0 7px #ffffff35;}
#win .trophy{font-size:5rem;filter:drop-shadow(0 9px 8px #d79b2e88);}
#win h2{background:linear-gradient(90deg,#6754cf,#d35ba4);background-clip:text;color:transparent;}
#win .btn{min-height:48px;}
#toast{border:3px solid #fff;background:linear-gradient(100deg,#fff,#f2edff);color:#3d347b;}
#cf{z-index:35;}
#cf i{border-radius:3px;box-shadow:0 0 5px #fff8;}
.btn{position:relative;overflow:hidden;}
.btn:after{content:"";position:absolute;top:-80%;left:-35%;width:24%;height:260%;background:#ffffff55;transform:rotate(25deg);transition:left .45s;}
.btn:hover:not(:disabled):after{left:120%;}
@media(min-width:1000px){
 #setup .card{padding:28px 32px;}
 #game .side{padding:16px;}
}
@media(max-width:700px){
 .scr:before{top:3%;left:3%;font-size:2rem;}
 .scr:after{right:3%;bottom:3%;font-size:2rem;}
 #menu{padding:22px 12px;}
 #menu .btn{min-height:48px;}
 #setup .card:after{font-size:.9rem;}
 #bw{box-shadow:0 12px 28px #17143f66,0 0 0 3px #ffffff45;}
}
@media(prefers-reduced-motion:reduce){.scr:before,.scr:after,.btn:after{animation:none;transition:none;}}


/* HUTAN HIJAU ANIMATIF + PAPAN HIGH SCORE */
#forest-bg{
  position:fixed;inset:0;z-index:0;pointer-events:none;overflow:hidden;
  background:linear-gradient(180deg,rgba(90,205,255,.10),rgba(42,160,94,.10));
}
.scr{z-index:1}
.forest-row{
  position:absolute;left:-4%;right:-4%;bottom:-8px;display:flex;
  justify-content:space-around;align-items:flex-end;white-space:nowrap;
}
.forest-row span{
  display:inline-block;filter:drop-shadow(0 5px 4px #174b2b55);
  transform-origin:bottom center;animation:tree-sway 3.8s ease-in-out infinite;
}
.forest-row span:nth-child(2n){animation-delay:-1.1s}
.forest-row span:nth-child(3n){animation-delay:-2.2s}
.forest-row.back{bottom:28px;opacity:.42;filter:blur(.3px)}
.forest-row.back span{font-size:clamp(2.5rem,7vw,5.5rem);animation-duration:5.5s}
.forest-row.front{bottom:-12px;opacity:.82}
.forest-row.front span{font-size:clamp(3rem,9vw,7rem);animation-duration:4.2s}
@keyframes tree-sway{
  0%,100%{transform:rotate(-2deg) translateY(0)}
  50%{transform:rotate(2.5deg) translateY(-5px)}
}
.highscore-panel{
  width:min(440px,92vw);padding:12px 16px;border:3px solid #fff;border-radius:22px;
  color:#244c37;background:linear-gradient(145deg,#f2fff4ee,#d8ffe8ed);
  box-shadow:0 10px 24px #174b2b33,inset 0 2px 0 #fff;
}
.highscore-panel h2{font-size:1.15rem;color:#197347;text-shadow:0 1px #fff}
#highscore-list{margin-top:7px;font-weight:700;font-size:.95rem}
.hs-row{
  display:flex;align-items:center;justify-content:space-between;gap:8px;
  margin:5px 0;padding:5px 10px;border-radius:12px;
  background:linear-gradient(90deg,#fff,#eaffef);border:1px solid #bcebc9;
}
.hs-row .rank{font-size:1.1rem;min-width:28px}
.hs-row .hs-name{flex:1;text-align:left;overflow-wrap:anywhere}
.hs-row .hs-score{color:#087b48;white-space:nowrap}
@media(prefers-reduced-motion:reduce){.forest-row span{animation:none}}

/* CUSTOM BACKGROUND IMAGE & VIDEO SUPPORT */
#custom-video-bg {
  position: fixed;
  top: 50%;
  left: 50%;
  min-width: 100%;
  min-height: 100%;
  width: auto;
  height: auto;
  z-index: -2;
  transform: translate(-50%, -50%);
  object-fit: cover;
  pointer-events: none;
  display: none;
}
body.custom-bg {
  background-size: cover!important;
  background-position: center center!important;
  background-repeat: no-repeat!important;
  background-attachment: fixed!important;
}
body.custom-bg:before,
body.custom-bg:after,
body.custom-bg #forest-bg,
body.custom-bg .side-banner {
  display: none!important;
}
.bg-controls{
  display:flex;
  gap:8px;
  justify-content:center;
  flex-wrap:wrap;
  position:relative;
  z-index:1;
}
.bg-controls .btn{
  min-width:auto!important;
  min-height:44px!important;
  font-size:1rem!important;
  padding:8px 18px!important;
}
.bg-controls .btn:before{
  content:none!important;
}

/* DEKORASI SISI KIRI & KANAN (SIDE BANNERS MERIAH) */
.side-banner {
  position: fixed;
  top: 50%;
  transform: translateY(-50%);
  width: min(150px, 12vw);
  height: 80vh;
  z-index: 1;
  pointer-events: none;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: space-around;
  padding: 15px 5px;
  background: rgba(255, 255, 255, 0.15);
  backdrop-filter: blur(8px);
  border: 3px solid rgba(255, 255, 255, 0.4);
  border-radius: 35px;
  box-shadow: 0 15px 35px rgba(32, 27, 86, 0.25), inset 0 0 15px rgba(255, 255, 255, 0.4);
}
.side-banner.left { left: 15px; }
.side-banner.right { right: 15px; }
.side-item {
  font-size: clamp(2rem, 3.5vw, 3.2rem);
  filter: drop-shadow(0 8px 10px rgba(0,0,0,0.3));
  animation: floatIcon 3s ease-in-out infinite alternate;
  display: flex;
  flex-direction: column;
  align-items: center;
}
.side-item span {
  font-size: 0.8rem;
  font-weight: 800;
  color: #fff;
  text-shadow: 0 2px 4px rgba(0,0,0,0.6);
  background: rgba(43, 27, 90, 0.6);
  padding: 2px 8px;
  border-radius: 10px;
  margin-top: 4px;
}
.side-banner.left .side-item:nth-child(1) { animation-delay: 0s; }
.side-banner.left .side-item:nth-child(2) { animation-delay: 0.5s; }
.side-banner.left .side-item:nth-child(3) { animation-delay: 1s; }
.side-banner.left .side-item:nth-child(4) { animation-delay: 1.5s; }
.side-banner.right .side-item:nth-child(1) { animation-delay: 0.2s; }
.side-banner.right .side-item:nth-child(2) { animation-delay: 0.7s; }
.side-banner.right .side-item:nth-child(3) { animation-delay: 1.2s; }
.side-banner.right .side-item:nth-child(4) { animation-delay: 1.7s; }

@keyframes floatIcon {
  0% { transform: translateY(0px) scale(1) rotate(-3deg); }
  100% { transform: translateY(-12px) scale(1.1) rotate(4deg); }
}

@media(max-width: 1100px) {
  .side-banner { display: none !important; }
}

</style>
<style>
/* ===== TAMBAHAN: tampilan dialog "Tentang Aplikasi" ===== */
.ab-box{text-align:left}
.ab-group{text-align:center;background:#fff7d1;border:3px solid var(--yel);border-radius:16px;padding:8px 10px;margin:6px 0 10px}
.ab-group small{display:block;opacity:.7;font-weight:700}
.ab-group b{font-size:1.35rem;word-break:break-word}
.ab-sec{margin:12px 0 4px;font-weight:800;font-size:1.05rem}
.ab-row{display:flex;gap:10px;align-items:flex-start;padding:7px 10px;border:3px solid #e6e0ff;border-radius:14px;background:#fff;margin:5px 0}
.ab-no{flex:0 0 auto;min-width:28px;height:28px;border-radius:50%;background:var(--ink);color:#fff;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:.9rem}
.ab-row b{display:block;word-break:break-word}
.ab-row span{display:block;font-size:.9rem;opacity:.85}
.ab-part{display:flex;gap:8px;align-items:flex-start;margin:3px 0;font-size:.92rem}
.ab-part i{font-style:normal;flex:0 0 auto}
</style>
</head>
<body>
<video id="custom-video-bg" autoplay loop muted playsinline></video>
<div id="forest-bg" aria-hidden="true">
  <div class="forest-row back">
    <span>🌳</span><span>🌲</span><span>🌳</span><span>🌲</span><span>🌳</span><span>🌲</span><span>🌳</span><span>🌲</span><span>🌳</span>
  </div>
  <div class="forest-row front">
    <span>🌲</span><span>🌳</span><span>🌲</span><span>🌳</span><span>🌲</span><span>🌳</span><span>🌲</span><span>🌳</span><span>🌲</span><span>🌳</span>
  </div>
</div>

<!-- DEKORASI MERIAH DISISI KIRI -->
<aside class="side-banner left" aria-hidden="true">
  <div class="side-item">🚀<span>Cerdas</span></div>
  <div class="side-item">⭐<span>Juara</span></div>
  <div class="side-item">🧩<span>Logika</span></div>
  <div class="side-item">📚<span>Belajar</span></div>
</aside>

<!-- DEKORASI MERIAH DISISI KANAN -->
<aside class="side-banner right" aria-hidden="true">
  <div class="side-item">🎲<span>Hoki</span></div>
  <div class="side-item">🐍<span>Tantangan</span></div>
  <div class="side-item">🪜<span>Sukses</span></div>
  <div class="side-item">🏆<span>Menang</span></div>
</aside>

<section id="menu" class="scr on">
  <svg class="ill" viewBox="0 0 240 120" aria-hidden="true">
    <g stroke="#8a5a2b" stroke-width="5" stroke-linecap="round"><line x1="30" y1="112" x2="62" y2="10"/><line x1="52" y1="116" x2="84" y2="14"/>
    <line x1="37" y1="88" x2="59" y2="94"/><line x1="44" y1="66" x2="66" y2="72"/><line x1="51" y1="44" x2="73" y2="50"/><line x1="58" y1="24" x2="80" y2="30"/></g>
    <path d="M110 112C110 70 190 90 175 50C168 30 140 36 150 16" fill="none" stroke="#2fd37f" stroke-width="16" stroke-linecap="round"/>
    <path d="M110 112C110 70 190 90 175 50C168 30 140 36 150 16" fill="none" stroke="#fff" stroke-opacity=".5" stroke-width="3" stroke-dasharray="2 9" stroke-linecap="round"/>
    <circle cx="152" cy="14" r="14" fill="#2fd37f"/><circle cx="146" cy="10" r="4.5" fill="#fff"/><circle cx="158" cy="10" r="4.5" fill="#fff"/>
    <circle cx="147" cy="11" r="2" fill="#2b1b5a"/><circle cx="159" cy="11" r="2" fill="#2b1b5a"/><path d="M146 20q6 5 12 0" stroke="#2b1b5a" stroke-width="2" fill="none"/>
    <text x="200" y="100" font-size="34">🎲</text>
  </svg>
  <h1>SNAKE &amp; LADDER<br>EDUCATION</h1>
  <p class="sub">Petualangan Cerdas</p>
  <div id="highscore" class="highscore-panel">
    <h2>🏆 PAPAN HIGH SCORE 🏆</h2>
    <div id="highscore-list">Belum ada skor. Jadilah pemain pertama!</div>
  </div>
  <button class="btn g big" onclick="goSetup()">MULAI BERMAIN</button>
  <button id="resume" class="btn p" hidden onclick="resumeGame()">LANJUTKAN PERMAINAN</button>
  <button class="btn" onclick="howto()">CARA BERMAIN</button>
  <button class="btn w" onclick="settings()">PENGATURAN</button>
  <button class="btn" onclick="tentang()">ℹ️ TENTANG APLIKASI</button>
  <div class="bg-controls">
    <input type="file" id="bg-file-input" accept="image/*,video/mp4,video/webm" hidden>
    <button type="button" class="btn w" onclick="triggerBgUpload()">📹 GANTI BACKGROUND (FOTO/MP4)</button>
    <button type="button" id="bg-reset-btn" class="btn p" hidden onclick="resetCustomBg()">🔄 RESET BACKGROUND</button>
  </div>
</section>

<section id="setup" class="scr">
  <div class="card wide">
    <h2>Pengaturan Pemain</h2>
    <p>Jumlah pemain</p>
    <div id="cnt" class="row"></div>
    <div id="prows"></div>
    <h3>Pilih kategori soal</h3>
    <div class="row">
      <button id="c-mat" class="cat" onclick="setCat('mat')">🧮<b>MATEMATIKA</b><small>Hitungan, pecahan, bangun datar dan ruang, soal cerita</small></button>
      <button id="c-pj" class="cat" onclick="setCat('pj')">⚽<b>PENJAS ORKES</b><small>Sepak bola, voli, basket, bulu tangkis, atletik, kebugaran, kesehatan, peraturan</small></button>
      <button id="c-sej" class="cat" onclick="setCat('sej')">🏛️<b>SEJARAH</b><small>Kronologi Sejarah Indonesia: urutan era kerajaan, penjajahan, pergerakan nasional, kemerdekaan, hingga reformasi</small></button>
    </div>
    <h3>Tingkat kesulitan</h3>
    <div id="lvl" class="row"></div>
    <div class="row">
      <button class="btn w" onclick="show('menu')">KEMBALI</button>
      <button class="btn g" onclick="startGame()">MULAI</button>
    </div>
  </div>
</section>

<section id="game" class="scr">
  <div class="bar">
    <b class="logo">Snake &amp; Ladder</b>
    <span>
      <button class="ib" title="Jeda" onclick="pause()">⏸</button>
      <button class="ib" title="Riwayat dan statistik" onclick="hist()">📜</button>
      <button class="ib" id="bs" title="Suara" onclick="tSnd()">🔊</button>
      <button class="ib" id="bm" title="Musik" onclick="tMus()">🎵</button>
      <button class="ib" title="Ulang" onclick="askRestart()">🔄</button>
      <button class="ib" title="Menu" onclick="home()">🏠</button>
    </span>
  </div>
  <div class="gm">
    <div id="bw"><div id="grid"></div><svg id="sv" viewBox="0 0 100 100" preserveAspectRatio="none"></svg><div id="pawns"></div></div>
    <aside class="card side">
      <div id="status"></div>
      <div class="dz"><div id="dice">⚀</div><div id="dv"></div></div>
      <button id="roll" class="btn g big">LEMPAR DADU</button>
      <div id="plist2"></div>
      <small id="cinfo"></small>
    </aside>
  </div>
</section>

<section id="win" class="scr">
  <div class="card wide">
    <div class="trophy">🏆</div>
    <h2>SELAMAT!</h2>
    <h1 id="wname"></h1>
    <p>mencapai kotak 100 dan menjadi pemenang!</p>
    <div id="wstat"></div>
    <div class="row">
      <button class="btn g" onclick="newGame()">MAIN LAGI</button>
      <button class="btn w" onclick="home()">KEMBALI KE MENU</button>
    </div>
  </div>
  <div id="cf"></div>
</section>

<div id="qm" class="ov">
  <div class="card qb">
    <div class="tb"><i id="tbar"></i></div>
    <div class="qh"><span id="sec">20</span> detik</div>
    <h2 id="qtxt"></h2>
    <div id="opts"></div>
    <div id="fb"></div>
    <div id="ex"></div>
    <button id="ans" class="btn g" disabled>JAWAB</button>
    <button id="next" class="btn p" hidden>LANJUT</button>
  </div>
</div>
<div id="dlg" class="ov"><div id="dbox" class="card qb"></div></div>
<div id="toast"></div>

<script>
const $=s=>document.querySelector(s),R=(a,b)=>a+Math.floor(Math.random()*(b-a+1));
const sh=a=>a.map(x=>[Math.random(),x]).sort((p,q)=>p[0]-q[0]).map(x=>x[1]);
const wait=ms=>new Promise(r=>setTimeout(r,ms));
const esc=s=>String(s).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
const COL=['#ef4444','#3b82f6','#22c55e','#f59e0b','#a855f7'];
const AV=['🦊','🐼','🐸','🦁','🐙','🐯','🐵','🐰'];
const CC=['#fff3b0','#c8f7dc','#cfe8ff','#ffd6e7'],SC=['#2fd37f','#ff9f1c','#a06cff','#ff5fa2','#2d9cff','#8bd346','#ff6b6b'];
const OX=[-1.6,1.6,-1.6,1.6,0],OY=[-1.6,-1.6,1.6,1.6,0];
const LAD={4:14,9:31,20:38,28:84,40:59,51:67,63:81,71:91};
const SNK={17:7,54:34,62:19,64:60,87:24,93:73,98:79};
let S=null,cfg={n:2,names:[],av:[0,1,2,3,4],cat:'',lvl:1},snd=1,mus=0,busy=0,tm=null,AC=null,mi=null;
const LV=['Mudah','Sedang','Sulit'];
const xy = n => {
  const r = Math.floor((n - 1) / 10);
  const c = r % 2 ? 9 - (n - 1) % 10 : (n - 1) % 10;
  return [c * 10 + 5, (9 - r) * 10 + 5];
};
const cur=()=>S.pl[S.t];
const adaptiveLvl=p=>{const st=(p&&p.streak)||0;return st>=4?3:st>=2?2:1};

/* ---------- Custom Background Image & Video ---------- */
const BG_KEY = 'sle_custom_bg_v1';
let customBgData = null;

function applyCustomBg(dataUrl) {
  customBgData = dataUrl || null;
  const resetBtn = $('#bg-reset-btn');
  const videoEl = $('#custom-video-bg');

  if (customBgData) {
    if (customBgData.startsWith('data:video/') || customBgData.endsWith('.mp4')) {
      document.body.classList.add('custom-bg');
      document.body.style.backgroundImage = 'none';
      if (videoEl) {
        videoEl.src = customBgData;
        videoEl.style.display = 'block';
        videoEl.play().catch(e => console.log('Video autoplay:', e));
      }
    } else {
      if (videoEl) {
        videoEl.pause();
        videoEl.style.display = 'none';
      }
      document.body.classList.add('custom-bg');
      document.body.style.backgroundImage = `linear-gradient(rgba(20, 15, 50, 0.25), rgba(20, 15, 50, 0.25)), url("${customBgData}")`;
    }
    if (resetBtn) resetBtn.hidden = false;
  } else {
    if (videoEl) {
      videoEl.pause();
      videoEl.style.display = 'none';
    }
    document.body.classList.remove('custom-bg');
    document.body.style.backgroundImage = '';
    if (resetBtn) resetBtn.hidden = true;
  }
}

function loadSavedBg() {
  try {
    const saved = localStorage.getItem(BG_KEY);
    if (saved) applyCustomBg(saved);
  } catch (e) {}
}

function triggerBgUpload() {
  const inp = $('#bg-file-input');
  if (inp) {
    inp.value = '';
    inp.click();
  }
}

function resetCustomBg() {
  applyCustomBg(null);
  try {
    localStorage.removeItem(BG_KEY);
  } catch (e) {}
  save();
  toast('Background dikembalikan ke tema awal!', 'up');
}

const bgInputEl = $('#bg-file-input');
if (bgInputEl) {
  bgInputEl.addEventListener('change', function(ev) {
    const file = ev.target.files && ev.target.files[0];
    if (!file) return;

    if (file.type.startsWith('video/')) {
      const reader = new FileReader();
      reader.onload = function(e) {
        const videoData = e.target.result;
        applyCustomBg(videoData);
        try {
          localStorage.setItem(BG_KEY, videoData);
        } catch (err) {
          console.warn('Ukuran video terlalu besar untuk localStorage:', err);
        }
        save();
        toast('Background Video berhasil dipasang!', 'up');
      };
      reader.readAsDataURL(file);
    } else if (file.type.startsWith('image/')) {
      const reader = new FileReader();
      reader.onload = function(e) {
        const img = new Image();
        img.onload = function() {
          const canvas = document.createElement('canvas');
          const maxDim = 1600;
          let w = img.width;
          let h = img.height;
          if (w > maxDim || h > maxDim) {
            if (w > h) {
              h = Math.round((h * maxDim) / w);
              w = maxDim;
            } else {
              w = Math.round((w * maxDim) / h);
              h = maxDim;
            }
          }
          canvas.width = w;
          canvas.height = h;
          const ctx = canvas.getContext('2d');
          ctx.drawImage(img, 0, 0, w, h);
          const compressed = canvas.toDataURL('image/jpeg', 0.85);
          applyCustomBg(compressed);
          try {
            localStorage.setItem(BG_KEY, compressed);
          } catch (err) {
            console.warn('Ukuran gambar terlalu besar untuk localStorage:', err);
          }
          save();
          toast('Background berhasil diganti!', 'up');
        };
        img.onerror = function() {
          toast('Gagal memuat foto yang dipilih.', 'dn');
        };
        img.src = e.target.result;
      };
      reader.readAsDataURL(file);
    } else {
      toast('Pilih file gambar atau video (MP4) yang valid ya!', 'dn');
    }
  });
}

/* ---------- Python Backend API Bridge ---------- */
let pyBridgeReady = false;

async function initPythonBridge() {
  if (pyBridgeReady) return;
  let d = null;
  if (window.pywebview && window.pywebview.api) {
    pyBridgeReady = true;
    try {
      d = await window.pywebview.api.load_game();
    } catch (e) {
      console.warn("Gagal load dari Python API:", e);
    }
  }
  if (!d) {
    try {
      const raw = localStorage.getItem('sle');
      if (raw) d = JSON.parse(raw);
    } catch(e) {}
  }
  if (d) {
    if (d.cfg) cfg = Object.assign(cfg, d.cfg);
    if (cfg.cat && cfg.cat !== 'mat' && cfg.cat !== 'pj' && cfg.cat !== 'sej') cfg.cat = '';
    if (d.snd !== undefined) snd = d.snd;
    if (d.mus !== undefined) mus = d.mus;
    if (d.customBg) {
      applyCustomBg(d.customBg);
      try { localStorage.setItem(BG_KEY, d.customBg); } catch(e) {}
    }
    if (d.S && !d.S.over) {
      S = d.S;
      if (S.cat !== 'mat' && S.cat !== 'pj' && S.cat !== 'sej') S.cat = 'sej';
      $('#resume').hidden = false;
    }
    icons();
  }
}

window.addEventListener('pywebviewready', () => {
  initPythonBridge();
});
setTimeout(initPythonBridge, 200);

const save = () => {
  const data = { S, cfg, snd, mus, customBg: customBgData };
  if (window.pywebview && window.pywebview.api && window.pywebview.api.save_game) {
    window.pywebview.api.save_game(data).catch(e => console.error("Error save ke Python:", e));
  }
  try {
    localStorage.setItem('sle', JSON.stringify(data));
  } catch(e) {}
};

/* ---------- Audio ---------- */
function tone(f,d,ty,w,v){try{AC=AC||new(window.AudioContext||window.webkitAudioContext)();const o=AC.createOscillator(),g=AC.createGain(),t=AC.currentTime+(w||0);o.type=ty||'sine';o.frequency.value=f;g.gain.setValueAtTime(v||.15,t);g.gain.exponentialRampToValueAtTime(.001,t+d);o.connect(g);g.connect(AC.destination);o.start(t);o.stop(t+d)}catch(e){}}
function sfx(k){if(!snd)return;const seq=(a,d,ty,gap,v)=>a.forEach((f,i)=>tone(f,d,ty,i*gap,v));
({roll:()=>seq([300,360,420,480,540],.06,'square',.08,.06),step:()=>tone(660,.05,'triangle',0,.08),ok:()=>seq([523,659,784,1046],.18,'triangle',.1),no:()=>seq([300,220],.25,'sawtooth',.18,.08),up:()=>seq([392,494,587,784,988],.15,'triangle',.09),down:()=>seq([700,600,480,360,240],.12,'sine',.08,.2),win:()=>seq([523,659,784,1046,784,1046,1318],.2,'triangle',.13)})[k]()}
function music(){clearInterval(mi);if(mus){let i=0;const N=[392,440,523,587,659,587,523,440];mi=setInterval(()=>tone(N[i++%8],.3,'sine',0,.04),380)}}
function icons(){$('#bs').textContent=snd?'🔊':'🔇';$('#bm').textContent=mus?'🎵':'🔕'}
function tSnd(){snd=snd?0:1;icons();save()}
function tMus(){mus=mus?0:1;music();icons()}

/* ---------- Screens ---------- */
function show(id){document.querySelectorAll('.scr').forEach(s=>s.classList.toggle('on',s.id===id));$('#qm').classList.remove('on');window.scrollTo(0,0)}
function toast(t,c){const e=$('#toast');e.textContent=t;e.className='on '+(c||'');clearTimeout(e.t);e.t=setTimeout(()=>e.className='',1700)}
function dlg(h,noclose){$('#dbox').innerHTML=h+(noclose?'':'<p><button class="btn g" onclick="cdlg()">TUTUP</button></p>');$('#dlg').classList.add('on')}
function cdlg(){$('#dlg').classList.remove('on')}
function howto(){dlg(`<h2>Cara Bermain</h2><div class="hl"><p>1. Atur 2–5 pemain, pilih kategori dan tingkat kesulitan.</p><p>2. Saat giliranmu, tekan <b>LEMPAR DADU</b>.</p><p>3. Jawab soal dalam 20 detik. Pilih A–D lalu tekan <b>JAWAB</b>.</p><p>4. Jawaban benar: pionmu maju sesuai angka dadu dan soal berikutnya makin menantang. Salah atau waktu habis: pionmu mundur 1 kotak.</p><p>5. Tangga membawamu naik, ular membuatmu turun.</p><p>6. Pemain pertama yang tepat sampai kotak 100 menang. Jika dadu melewati 100, kamu tetap di tempat.</p></div>`)}
function settings(){dlg(`<h2>Pengaturan</h2><p><button class="btn ${snd?'g':'w'}" onclick="snd=snd?0:1;save();settings()">Efek suara: ${snd?'Hidup':'Mati'}</button></p><p><button class="btn ${mus?'g':'w'}" onclick="mus=mus?0:1;music();settings()">Musik latar: ${mus?'Hidup':'Mati'}</button></p>`)}
const HS_KEY='sle_highscores_v1';
function getHighScores(){
  try{
    const data=JSON.parse(localStorage.getItem(HS_KEY)||'[]');
    return Array.isArray(data)?data:[];
  }catch(e){return[]}
}
function renderHighScores(){
  const box=$('#highscore-list');
  if(!box)return;
  const list=getHighScores().sort((a,b)=>b.score-a.score).slice(0,5);
  if(!list.length){box.innerHTML='Belum ada skor. Jadilah pemain pertama!';return;}
  const medals=['🥇','🥈','🥉','🏅','🏅'];
  box.innerHTML=list.map((item,i)=>`<div class="hs-row"><span class="rank">${medals[i]}</span><span class="hs-name">${esc(item.name)}</span><span class="hs-score">${item.score} poin</span></div>`).join('');
}
function recordHighScore(player){
  const score=Math.max(0,100+(player.ok*10)-(player.no*2));
  const list=getHighScores();
  list.push({name:player.n,score:score,correct:player.ok,date:new Date().toLocaleDateString('id-ID')});
  list.sort((a,b)=>b.score-a.score);
  try{localStorage.setItem(HS_KEY,JSON.stringify(list.slice(0,20)));}catch(e){}
  renderHighScores();
}
function home(){clearInterval(tm);cdlg();show('menu');$('#resume').hidden=!(S&&!S.over);renderHighScores()}

/* ---------- Setup ---------- */
function goSetup(){show('setup');drawSetup()}
function drawSetup(){
  $('#cnt').innerHTML=[2,3,4,5].map(n=>`<button class="btn ${n===cfg.n?'p':'w'}" onclick="cfg.n=${n};drawSetup()">${n} pemain</button>`).join('');
  $('#prows').innerHTML=Array.from({length:cfg.n},(_,i)=>`<div class="prow"><button class="avb" style="border-color:${COL[i]}" title="Ganti avatar" onclick="cyc(${i})">${AV[cfg.av[i]]}</button><input maxlength="12" placeholder="Pemain ${i+1}" value="${esc(cfg.names[i]||'')}" oninput="cfg.names[${i}]=this.value"></div>`).join('');
  $('#c-mat').classList.toggle('sel',cfg.cat==='mat');$('#c-pj').classList.toggle('sel',cfg.cat==='pj');$('#c-sej').classList.toggle('sel',cfg.cat==='sej');
  $('#lvl').innerHTML=LV.map((t,i)=>`<button class="btn ${cfg.lvl===i+1?'g':'w'}" onclick="cfg.lvl=${i+1};drawSetup()">${t}</button>`).join('');
}
function cyc(i){let a=cfg.av[i];do{a=(a+1)%AV.length}while(cfg.av.slice(0,cfg.n).includes(a));cfg.av[i]=a;drawSetup()}
function setCat(c){cfg.cat=c;drawSetup()}
function startGame(){
  const missing=[];
  for(let i=0;i<cfg.n;i++){
    cfg.names[i]=String(cfg.names[i]||'').trim();
    if(!cfg.names[i])missing.push(i+1);
  }
  if(missing.length){
    toast('Nama pemain '+missing.join(', ')+' wajib diisi dulu!','dn');
    const first=missing[0]-1;
    const field=document.querySelectorAll('#prows input')[first];
    if(field){field.focus();field.scrollIntoView({behavior:'smooth',block:'center'});}
    return;
  }
  if(!cfg.cat)return toast('Pilih kategori soal dulu ya!');
  newGame();
}
function newGame(){
  clearInterval(tm);busy=0;cdlg();
  S={pl:Array.from({length:cfg.n},(_,i)=>({n:(cfg.names[i]||'').trim()||'Pemain '+(i+1),a:AV[cfg.av[i]],c:COL[i],p:1,ok:0,no:0,streak:0,h:[]})),t:0,cat:cfg.cat,lvl:cfg.lvl,used:[],over:0,paused:0};
  $('#pawns').innerHTML='';$('#dv').textContent='';save();show('game');icons();render()
}
function resumeGame(){busy=0;S.paused=0;show('game');$('#pawns').innerHTML='';icons();render()}
function askRestart(){if(confirm('Ulang permainan dari awal?'))newGame()}

/* ---------- Board ---------- */
function buildBoard(){
  let h='';for(let r=9;r>=0;r--)for(let c=0;c<10;c++){const n=r*10+(r%2?10-c:c+1);h+=`<div class="cell" style="background:${CC[(r+c)%4]}"><small>${n}</small>${n===1?'🚩':n===100?'🏆':''}</div>`}
  $('#grid').innerHTML=h;let s='';
  for(const a in LAD){const[x1,y1]=xy(+a),[x2,y2]=xy(LAD[a]),L=Math.hypot(x2-x1,y2-y1),dx=(x2-x1)/L,dy=(y2-y1)/L,px=-dy*1.5,py=dx*1.5;
    s+=`<line class="rail" x1="${x1+px}" y1="${y1+py}" x2="${x2+px}" y2="${y2+py}"/><line class="rail" x1="${x1-px}" y1="${y1-py}" x2="${x2-px}" y2="${y2-py}"/>`;
    for(let k=3;k<L-1;k+=4){const cx=x1+dx*k,cy=y1+dy*k;s+=`<line class="rung" x1="${cx+px}" y1="${cy+py}" x2="${cx-px}" y2="${cy-py}"/>`}}
  let ci=0;
  for(const a in SNK){const[x1,y1]=xy(+a),[x2,y2]=xy(SNK[a]),dx=x2-x1,dy=y2-y1,px=-dy*.15,py=dx*.15,c=SC[ci++%SC.length];
    const d=`M${x1} ${y1}C${x1+dx*.33+px} ${y1+dy*.33+py} ${x1+dx*.66-px} ${y1+dy*.66-py} ${x2} ${y2}`;
    s+=`<path class="sn" stroke="${c}" d="${d}"/><path class="sn2" d="${d}"/><circle cx="${x2}" cy="${y2}" r="1.2" fill="${c}"/><circle cx="${x1}" cy="${y1}" r="2.5" fill="${c}"/><circle cx="${x1-1}" cy="${y1-.7}" r=".85" fill="#fff"/><circle cx="${x1+1}" cy="${y1-.7}" r=".85" fill="#fff"/><circle cx="${x1-1}" cy="${y1-.6}" r=".4" fill="#2b1b5a"/><circle cx="${x1+1}" cy="${y1-.6}" r=".4" fill="#2b1b5a"/><path d="M${x1-.9} ${y1+.9}q.9.8 1.8 0" stroke="#2b1b5a" stroke-width=".3" fill="none"/>`}
  $('#sv').innerHTML=s;
}
function place(slow){
  const b=$('#pawns');
  if(b.children.length!==S.pl.length)b.innerHTML=S.pl.map(p=>`<div class="pawn" style="background:${p.c}">${p.a}</div>`).join('');
  [...b.children].forEach((e,i)=>{const[x,y]=xy(S.pl[i].p);e.classList.toggle('slow',!!slow);e.style.left=(x+OX[i])+'%';e.style.top=(y+OY[i])+'%';e.style.zIndex=i===S.t?5:1})
}
function render(){
  const p=cur();
  $('#status').innerHTML=`Giliran: <b style="color:${p.c}">${p.a} ${esc(p.n)}</b><br>${S.paused?'Permainan dijeda':busy?'Sedang bermain...':'Tekan LEMPAR DADU!'}`;
  $('#plist2').innerHTML=S.pl.map((q,i)=>`<div class="pr ${i===S.t?'act':''}"><i style="background:${q.c}"></i><span class="av">${q.a}</span><div><b>${esc(q.n)}</b><small>Kotak ${q.p}</small></div><em>✔${q.ok} ✖${q.no}</em></div>`).join('');
  const catNames={mat:'Matematika',pj:'Penjas Orkes',sej:'Sejarah'};
  $('#cinfo').textContent=(catNames[S.cat]||'Sejarah')+' • '+LV[adaptiveLvl(p)-1];
  $('#roll').disabled=!!busy||!!S.paused;place()
}
function nextTurn(){S.t=(S.t+1)%S.pl.length;busy=0;save();render()}

/* ---------- Dice ---------- */
$('#roll').onclick=async()=>{
  if(busy||S.paused||S.over)return;
  busy=1;render();sfx('roll');const d=$('#dice'),F='⚀⚁⚂⚃⚄⚅';d.classList.add('spin');
  for(let i=0;i<8;i++){d.textContent=F[R(0,5)];await wait(90)}
  
  let v = null;
  if (window.pywebview && window.pywebview.api && window.pywebview.api.roll_dice) {
    try {
      v = await window.pywebview.api.roll_dice();
    } catch(e) {
      console.warn("Python roll_dice error:", e);
    }
  }
  if (!v || v < 1 || v > 6) {
    v = R(1, 6);
  }

  d.textContent=F[v-1];d.classList.remove('spin');$('#dv').textContent='Dadu: '+v;
  await wait(500);await ask(v)
};

/* ---------- Questions ---------- */
const wr=a=>{const s=new Set();while(s.size<3){const v=a+R(1,Math.max(3,Math.round(a*.2)))*(R(0,1)?1:-1);if(v>=0&&v!==a)s.add(v)}return[...s]};
const MG={
 add(d){const m=[25,150,999][d-1],a=R(2,m),b=R(2,m);return{q:`${a} + ${b} = ...`,a:a+b,e:`${a} + ${b} = ${a+b}`}},
 sub(d){const m=[25,150,999][d-1],a=R(5,m+10),b=R(2,a-1);return{q:`${a} − ${b} = ...`,a:a-b,e:`${a} − {b} = ${a-b}`.replace('{b}',b)}},
 mul(d){const a=R(2,[6,12,18][d-1]),b=R(2,[6,12,15][d-1]);return{q:`${a} × ${b} = ...`,a:a*b,e:`${a} × ${b} = ${a*b}`}},
 div(d){const b=R(2,[6,10,14][d-1]),c=R(2,[6,12,18][d-1]);return{q:`${b*c} ÷ ${b} = ...`,a:c,e:`${b*c} ÷ ${b} = ${c}, karena ${b} × ${c} = ${b*c}`}},
 frac(d){const n=R(4,[6,10,14][d-1]),a=R(1,n-2),b=R(1,n-1-a),s=a+b,f=x=>x+'/'+n;return{q:`${f(a)} + ${f(b)} = ...`,a:f(s),w:[f(s+1),f(s>1?s-1:s+2),s+'/'+(n*2)],e:`Penyebut sama, jadi pembilang dijumlahkan: ${a} + ${b} = ${s}. Hasilnya ${f(s)}`}},
 shape(d){const s=R(2,[6,12,20][d-1]),p=R(s+1,s+[5,8,12][d-1]),t=R(2,8)*2;return[
  {q:`Luas persegi dengan sisi ${s} cm adalah ... cm²`,a:s*s,e:`Luas persegi = sisi × sisi = ${s} × ${s} = ${s*s}`},
  {q:`Luas persegi panjang dengan p = ${p} cm dan l = ${s} cm adalah ... cm²`,a:p*s,e:`Luas = p × l = ${p} × ${s} = ${p*s}`},
  {q:`Keliling persegi panjang dengan p = ${p} cm dan l = ${s} cm adalah ... cm`,a:2*(p+s),e:`Keliling = 2 × (p + l) = 2 × (${p} + ${s}) = ${2*(p+s)}`},
  {q:`Luas segitiga dengan alas ${p*2} cm dan tinggi ${t} cm adalah ... cm²`,a:p*t,e:`Luas = ½ × alas × tinggi = ½ × ${p*2} × ${t} = ${p*t}`}][R(0,3)]},
 solid(d){const s=R(2,[4,6,10][d-1]),p=R(2,[5,8,12][d-1]),l=R(2,5),t=R(2,5);return[
  {q:`Volume kubus dengan rusuk ${s} cm adalah ... cm³`,a:s**3,e:`Volume kubus = s × s × s = ${s**3}`},
  {q:`Volume balok dengan p = ${p} cm, l = ${l} cm, t = ${t} cm adalah ... cm³`,a:p*l*t,e:`Volume balok = p × l × t = ${p*l*t}`},
  {q:`Luas permukaan kubus dengan rusuk ${s} cm adalah ... cm²`,a:6*s*s,e:`Kubus punya 6 sisi persegi: 6 × ${s} × ${s} = ${6*s*s}`}][R(0,2)]},
 story(d){const m=[12,35,95][d-1],a=R(5,m)+5,b=R(2,a-2),c=R(2,[6,12,16][d-1]),k=R(2,7);return[
  {q:`Rina punya ${a} kelereng. Ia memberi ${b} kelereng kepada Budi. Sisa kelereng Rina adalah ...`,a:a-b,e:`${a} − ${b} = ${a-b}`},
  {q:`Ibu membeli ${k} kantong jeruk. Setiap kantong berisi ${c} buah. Jumlah seluruh jeruk adalah ...`,a:k*c,e:`${k} × ${c} = ${k*c}`},
  {q:`Ani punya ${a} stiker, lalu diberi ${b} stiker oleh kakaknya. Jumlah stiker Ani sekarang ...`,a:a+b,e:`${a} + ${b} = ${a+b}`},
  {q:`Sebuah bus membawa ${a} penumpang. Di halte turun ${b} orang. Penumpang yang tersisa adalah ...`,a:a-b,e:`${a} − ${b} = ${a-b}`}][R(0,3)]},
 mix(d){if(d===1){const a=R(2,10),b=R(2,10),c=R(1,8),ans=a+b-c;return{q:`${a} + ${b} − ${c} = ...`,a:ans,e:`${a} + ${b} = ${a+b}, lalu dikurangi ${c} = ${ans}`}}
  if(d===2){const a=R(2,8),b=R(2,8),c=R(2,15),ans=a*b+c;return{q:`(${a} × ${b}) + ${c} = ...`,a:ans,e:`${a} × ${b} = ${a*b}, lalu ditambah ${c} = ${ans}`}}
  const a=R(4,12),b=R(3,10),c=R(2,9),ans=a*b-c;return{q:`(${a} × ${b}) − ${c} = ...`,a:ans,e:`${a} × ${b} = ${a*b}, lalu dikurangi ${c} = ${ans}`}},
 unit(d){if(d===1){const j=R(1,5),ans=j*60;return{q:`${j} jam sama dengan ... menit`,a:ans,e:`1 jam = 60 menit, jadi ${j} × 60 = ${ans} menit`}}
  if(d===2){const m=R(2,15),ans=m*100;return{q:`${m} meter sama dengan ... cm`,a:ans,e:`1 meter = 100 cm, jadi ${m} × 100 = ${ans} cm`}}
  const kg=R(2,12),g=[250,500,750][R(0,2)],ans=kg*1000+g;return{q:`${kg} kg + ${g} gram = ... gram`,a:ans,e:`${kg} kg = ${kg*1000} gram, ditambah ${g} = ${ans} gram`}}
};
function MQ(lvl){const keys=Object.keys(MG),k=keys[R(0,keys.length-1)],r=MG[k](lvl),w=(r.w||wr(r.a)).map(String);return{q:r.q,o:[String(r.a),...w],e:r.e}}
const SEJ=__SEJ_DATA__;
const PJ=__PJ_DATA__;

async function makeQ(){
  const p=cur();
  const lvl=adaptiveLvl(p);
  if (window.pywebview && window.pywebview.api && window.pywebview.api.get_question) {
    try {
      const q = await window.pywebview.api.get_question(S.cat, lvl, S.used);
      if (q && q.q && q.o && q.o.length >= 4 && !S.used.includes(q.q)) {
        S.used.push(q.q);
        return q;
      }
    } catch(e) {
      console.warn("Python get_question gagal, beralih ke generator JS:", e);
    }
  }

  let q,i=0;
  if(S.cat==='mat'){do{q=MQ(lvl)}while(S.used.includes(q.q)&&++i<100)}
  else{
    const bank=S.cat==='pj'?PJ:SEJ;
    let fr=bank.filter(x=>x.l===lvl&&!S.used.includes(x.q));
    if(!fr.length)fr=bank.filter(x=>x.l<=lvl&&!S.used.includes(x.q));
    if(!fr.length)fr=bank.filter(x=>!S.used.includes(x.q));
    if(!fr.length){S.used=[];fr=bank.filter(x=>x.l<=lvl)}
    const picked=fr[R(0,fr.length-1)];
    q={q:picked.q,o:picked.o.slice(),e:picked.e};
  }
  S.used.push(q.q);return q
}

async function ask(val){
  const q=await makeQ(),o=sh(q.o.map((t,i)=>({t,c:!i}))),L=$('#opts');let sel=-1,left=200;
  $('#qtxt').textContent=q.q;L.innerHTML='';$('#fb').textContent='';$('#fb').className='';$('#ex').textContent='';
  $('#ans').hidden=false;$('#ans').disabled=true;$('#next').hidden=true;$('#tbar').style.width='100%';$('#sec').textContent=20;
  o.forEach((x,i)=>{const b=document.createElement('button');b.className='opt';b.innerHTML=`<b>${'ABCD'[i]}</b><span></span>`;b.lastChild.textContent=x.t;
    b.onclick=()=>{sel=i;[...L.children].forEach((c,j)=>c.classList.toggle('sel',j===i));$('#ans').disabled=false};L.append(b)});
  $('#qm').classList.add('on');
  const fin=async i=>{
    clearInterval(tm);const ok=i>=0&&o[i].c,p=cur();
    [...L.children].forEach((c,j)=>{c.disabled=true;if(o[j].c)c.classList.add('good');else if(j===i)c.classList.add('bad')});
    if(ok){p.ok++;p.streak=(p.streak||0)+1;}else{p.no++;p.streak=0;}
    p.h.push({q:q.q,ok,t:i<0?'(waktu habis)':o[i].t});
    $('#fb').className=ok?'ok':'no';
    $('#fb').textContent=ok?'HEBAT! JAWABAN KAMU BENAR!':(i<0?'WAKTU HABIS! ':'')+'YAH, JAWABAN KURANG TEPAT. KAMU MUNDUR 1 KOTAK!';
    $('#ex').textContent='Jawaban benar: '+q.o[0]+'. '+q.e;
    $('#ans').hidden=true;$('#next').hidden=false;sfx(ok?'ok':'no');save();render();
    $('#next').onclick=()=>{$('#qm').classList.remove('on');ok?move(val):stepBack()}
  };
  $('#ans').onclick=()=>{if(sel>=0)fin(sel)};
  clearInterval(tm);
  tm=setInterval(()=>{if(S.paused)return;left--;$('#tbar').style.width=left/2+'%';$('#sec').textContent=Math.ceil(left/10);if(left<=0)fin(-1)},100)
}

/* ---------- Movement ---------- */
function fx(t,up){const e=$('#toast');e.textContent=t;e.className='on '+(up?'up':'dn');clearTimeout(e.t);e.t=setTimeout(()=>e.className='',1600)}
async function stepBack(){
  const p=cur();
  if(p.p>1){
    p.p--;
    place();
    sfx('down');
    fx('⬅️ Jawaban salah! Mundur 1 kotak ke kotak '+p.p,false);
    await wait(900);
  }else{
    fx('⬅️ Jawaban salah! Tetap di kotak 1',false);
    await wait(900);
  }
  save();
  render();
  nextTurn();
}
async function move(v){
  const p=cur();
  let moveResult = null;
  if (window.pywebview && window.pywebview.api && window.pywebview.api.compute_movement) {
    try {
      moveResult = await window.pywebview.api.compute_movement(p.p, v);
    } catch(e) {
      console.warn("Python compute_movement error:", e);
    }
  }

  if (moveResult) {
    if (moveResult.over_100) {
      toast('Dadu melewati 100, kamu tetap di kotak ' + p.p);
      await wait(1500);
      return nextTurn();
    }
    while (p.p < moveResult.target) {
      p.p++;
      place();
      sfx('step');
      await wait(260);
    }
    render();
    if (moveResult.jump) {
      const up = moveResult.is_ladder;
      await wait(400);
      fx(up ? '🪜 TANGGA! Naik ke kotak ' + moveResult.jump : '🐍 ULAR! Turun ke kotak ' + moveResult.jump, up);
      sfx(up ? 'up' : 'down');
      p.p = moveResult.final_pos;
      place(true);
      await wait(1300);
      render();
    }
    save();
    if (moveResult.is_win) return win();
    nextTurn();
  } else {
    // Fallback jika API backend belum terhubung
    const to=p.p+v;
    if(to>100){toast('Dadu melewati 100, kamu tetap di kotak '+p.p);await wait(1500);return nextTurn()}
    while(p.p<to){p.p++;place();sfx('step');await wait(260)}
    render();
    const j=LAD[p.p]||SNK[p.p];
    if(j){const up=!!LAD[p.p];await wait(400);fx(up?'🪜 TANGGA! Naik ke kotak '+j:'🐍 ULAR! Turun ke kotak '+j,up);sfx(up?'up':'down');p.p=j;place(true);await wait(1300);render()}
    save();
    if(p.p===100)return win();
    nextTurn();
  }
}

/* ---------- Pause, history, win ---------- */
function pause(){if(!S||S.over)return;S.paused=1;render();dlg('<h2>⏸ Permainan dijeda</h2><p><button class="btn g" onclick="resume()">LANJUTKAN</button></p><p><button class="btn p" onclick="cdlg();S.paused=0;askRestart()">ULANG PERMAINAN</button></p>',1)}
function resume(){S.paused=0;cdlg();render()}
function stats(){return`<table><tr><th></th><th>Pemain</th><th>Benar</th><th>Salah</th><th>Akurasi</th></tr>${S.pl.map(p=>{const t=p.ok+p.no;return`<tr><td>${p.a}</td><td>${esc(p.n)}</td><td>${p.ok}</td><td>${p.no}</td><td>${t?Math.round(p.ok/t*100):0}%</td></tr>`}).join('')}</table>`}
function hist(){if(!S)return;dlg(`<h2>Riwayat dan Statistik</h2><div class="hl">${stats()}${S.pl.map(p=>`<h3>${p.a} ${esc(p.n)}</h3>${p.h.slice(-8).reverse().map(x=>`<p>${x.ok?'✔':'✖'} ${esc(x.q)} → ${esc(x.t)}</p>`).join('')||'<p>Belum ada jawaban.</p>'}`).join('')}</div>`)}
function win(){
  S.over=1;busy=0;clearInterval(tm);
  if (window.pywebview && window.pywebview.api && window.pywebview.api.clear_save) {
    window.pywebview.api.clear_save().catch(e=>console.error(e));
  }
  try{localStorage.removeItem('sle')}catch(e){}
  if(customBgData)save();
  recordHighScore(cur());
  $('#wname').textContent=cur().a+' '+cur().n;$('#wstat').innerHTML=stats();show('win');sfx('win');
  const c=$('#cf');c.innerHTML='';for(let i=0;i<70;i++){const e=document.createElement('i');e.style.cssText=`left:${R(0,100)}%;background:${COL[i%5]};animation-delay:${Math.random()*2}s;animation-duration:${2+Math.random()*2}s`;c.append(e)}
}

/* ---------- Init ---------- */
loadSavedBg();
buildBoard();
renderHighScores();


/* =====================================================================
   FITUR "TENTANG APLIKASI"
   >>> EDIT DI SINI: ganti nama kelompok, nama anggota, dan bagian tugasnya. <<<
   ===================================================================== */
const ABOUT_APP={
  nama:'Snake & Ladder Education – Petualangan Cerdas',
  versi:'1.0',
  kelompok:'KELOMPOK 2',
  anggota:[
    {nama:'Muhammad Aziz Ubaydillah',bagian:'Ketua kelompok+Programer'},
    {nama:'Muhammad Danang Pratama',bagian:'Logbook'},
    {nama:'Muhammad Niko Bimantoro',bagian:'Programer'},
    {nama:'Nurul Fadilah',bagian:'Laporan'},
    {nama:'Salma Saniya Wulandari',bagian:'PPT'},
    {nama:'Salsabila Roihatul Habibah',bagian:'PPT'},
    {nama:'Sandy Mayesa',bagian:'Programer'},
    {nama:'Sekar Pudak Wangi',bagian:'Laporan'},
    {nama:'Shyulga Al - Faruq Mundi',bagian:'Logbook'},
    {nama:'Wulan Fahma Arie Anggraini',bagian:'Laporan'}
  ],
  isi:[
    ['🏠','Menu Utama','Mulai bermain, lanjutkan permainan, cara bermain, pengaturan, dan papan high score.'],
    ['👥','Pengaturan Pemain','Pilih 2–5 pemain, avatar, kategori soal, dan tingkat kesulitan.'],
    ['🎲','Papan Permainan','Papan ular tangga 100 kotak dengan dadu dan pion animatif.'],
    ['🧮','Soal Matematika','Hitungan, pecahan, bangun datar dan ruang, serta soal cerita.'],
    ['⚽','Soal Penjas Orkes','Sepak bola, voli, basket, bulu tangkis, atletik, kebugaran, dan kesehatan.'],
    ['🏛️','Materi Sejarah','Kronologi Sejarah Indonesia dari masa kerajaan hingga era reformasi.'],
    ['📜','Riwayat dan Statistik','Catatan jawaban benar dan salah tiap pemain.']
  ]
};
function tentang(){
  const A=ABOUT_APP;
  dlg(`<h2>ℹ️ Tentang Aplikasi</h2><div class="hl ab-box">
    <div class="ab-group"><small>${esc(A.nama)} • v${esc(A.versi)}</small><small>NAMA KELOMPOK</small><b>${esc(A.kelompok)}</b></div>
    <div class="ab-sec">👥 Anggota dan Bagiannya</div>
    ${A.anggota.map((m,i)=>`<div class="ab-row"><div class="ab-no">${i+1}</div><div><b>${esc(m.nama)}</b><span>${esc(m.bagian)}</span></div></div>`).join('')}
    <div class="ab-sec">📦 Bagian-bagian Aplikasi</div>
    ${A.isi.map(x=>`<div class="ab-part"><i>${x[0]}</i><div><b>${esc(x[1])}</b> – ${esc(x[2])}</div></div>`).join('')}
  </div>`)
}

</script>
</body>
</html>""".replace("__SEJ_DATA__", json.dumps(SEJ_DATA, ensure_ascii=False)).replace("__PJ_DATA__", json.dumps(PJ_DATA, ensure_ascii=False))


# ==============================================================================
# FALLBACK HTTP SERVER UNTUK RUNNING STANDALONE BROWSER JIKA DIPERLUKAN
# ==============================================================================
class StandaloneGameHandler(SimpleHTTPRequestHandler):
    backend_instance = None

    def do_GET(self):
        if self.path == "/" or self.path == "/index.html":
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(HTML_CONTENT.encode("utf-8"))
        elif self.path == "/api/load_game":
            data = self.backend_instance.load_game() or {}
            self.send_json_response(data)
        elif self.path == "/api/roll_dice":
            val = self.backend_instance.roll_dice()
            self.send_json_response({"dice": val})
        else:
            self.send_error(404)

    def do_POST(self):
        content_length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_length).decode("utf-8")
        parsed_body = json.loads(body) if body else {}

        if self.path == "/api/save_game":
            res = self.backend_instance.save_game(parsed_body)
            self.send_json_response(res)
        elif self.path == "/api/clear_save":
            res = self.backend_instance.clear_save()
            self.send_json_response(res)
        elif self.path == "/api/get_question":
            cat = parsed_body.get("category", "mat")
            lvl = parsed_body.get("level", 1)
            used = parsed_body.get("used", [])
            q = self.backend_instance.generate_question(cat, lvl, used)
            self.send_json_response(q)
        elif self.path == "/api/compute_movement":
            pos = parsed_body.get("current_pos", 1)
            dice = parsed_body.get("dice_val", 1)
            res = self.backend_instance.compute_movement(pos, dice)
            self.send_json_response(res)
        else:
            self.send_error(404)

    def send_json_response(self, data):
        payload = json.dumps(data).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, format, *args):
        pass  # Supress console spam in CLI


def run_browser_fallback(backend):
    """Fallback ke server lokal + browser jika pywebview tidak tersedia."""
    print("=" * 60)
    print("[INFO] Menjalankan server aplikasi lokal Snake & Ladder...")
    StandaloneGameHandler.backend_instance = backend
    server = HTTPServer(("127.0.0.1", 0), StandaloneGameHandler)
    port = server.server_port
    url = f"http://127.0.0.1:{port}"
    print(f"[INFO] Server aktif di {url}")
    print("[INFO] Membuka browser default...")
    print("=" * 60)
    webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[INFO] Menutup server...")
        server.server_close()


# ==============================================================================
# ENTRY POINT UTAMA
# ==============================================================================
def main():
    backend = SnakeLadderBackend()
    bridge = PyBridge(backend)

    # 1. Coba jalankan sebagai Native Desktop App via pywebview
    try:
        import webview
        print("=" * 60)
        print("Memulai 'Snake & Ladder Education' (Desktop Mode - pywebview)...")
        print("=" * 60)
        
        window = webview.create_window(
            title="Snake & Ladder Education – Petualangan Cerdas",
            html=HTML_CONTENT,
            js_api=bridge,
            width=1120,
            height=860,
            min_size=(920, 680),
            resizable=True
        )
        webview.start(debug=False)
        return

    except ImportError:
        print("[PERINGATAN] Modul 'pywebview' belum terpasang.")
        print("Untuk pengalaman desktop terbaik, jalankan: pip install pywebview")
        print("Beralih ke mode browser otomatis...")
    except Exception as e:
        print(f"[PERINGATAN] Gagal membuka antarmuka GUI pywebview ({e}).")
        print("Beralih ke mode browser lokal otomatis...")

    # 2. Fallback cerdas ke Local Server + Browser
    run_browser_fallback(backend)


if __name__ == "__main__":
    main()