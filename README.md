# Indonesian Tiny TTS Benchmark

[Read this in English](README.en.md)

Mesin suara Indonesia berukuran kecil, diuji dengan kalimat, penilai, dan laptop yang sama.

Yang membuat pengujian ini adalah pembuat [tiny-voca-id](https://github.com/0xNoramiya/tiny-voca-id), salah satu mesin yang diuji. Karena itu kalimat, versi, skrip, dan nilai mentahnya disimpan di sini, supaya hasilnya bisa diulang dan dibantah.

## Hasil

Diukur 26 dan 27 Desember 2026. Angka dalam kurung siku adalah selang kepercayaan 95%.

| Mesin | Ukuran | Kata salah, kalimat sulit | Kata salah, kalimat berita | UTMOS | Beda fonem dari manusia | Suara |
|---|---|---|---|---|---|---|
| tiny-voca-id | 7,1 MB | 5,0% [3,6; 6,5] | 2,4% [1,5; 3,4] | 2,95 | 36% | 4 |
| tiny-voca-id ringan | 4,5 MB | 5,3% [3,7; 6,9] | 2,1% [1,2; 3,0] | 2,78 | 35% | 4 |
| Tutur | 8,0 MB | 94% [90; 101] | 88% [86; 90] | 1,26 | 65% | 1 |
| Piper `news_tts` | 63,2 MB | 8,7% [6,7; 10,9] | 3,3% [2,2; 4,6] | 2,57 | 36% | 1 |
| ArboTTS Nano | 9,0 MB | 14,1% [11,7; 16,6] | 7,1% [5,5; 8,8] | 3,36 | 39% | 1 |
| ArboTTS Nina v3 | 63,5 MB | 6,9% [5,6; 8,2] | 4,2% [3,1; 5,5] | 3,66 | 39% | 1 |
| ArboTTS MCU | 1,6 MB | 24,1% [21,5; 26,8] | 15,4% [12,9; 18,0] | 1,42 | 50% | 1 |
| Rekaman manusia (FLEURS) | | | 5,3% dan 5,7% | 1,85 dan 2,00 | 38% dan 39% | |

| Mesin | Kecepatan, 1 utas | Kecepatan, 4 utas | Memori puncak |
|---|---|---|---|
| tiny-voca-id | 17 kali waktu nyata | 33 kali | 174 MB |
| tiny-voca-id ringan | 34 kali | 62 kali | 131 MB |
| Tutur | 39 kali | 50 kali | 86 MB |
| Piper `news_tts` | 8 kali | 18 kali | 558 MB |
| ArboTTS Nano | 7 kali | 13 kali | 297 MB |
| ArboTTS Nina v3 | 8 kali | 17 kali | 502 MB |
| ArboTTS MCU | 5 kali | tidak mendukung | tidak sebanding |

Nilai huruf dan selang lengkapnya dicetak oleh `table.py`. Nina ditambahkan karena ukurannya sama dengan Piper.

## Cara membacanya

- **Penilaian manusia (MOS) belum ada.** UTMOS adalah tebakan mesin yang dilatih dengan bahasa lain. Rekaman orang asli di FLEURS pun hanya mendapat 1,85 dan 2,00, karena direkam dengan alat seadanya. Jadi UTMOS tidak bisa menggantikan telinga.
- **Kata salah** adalah kata yang didengar lain oleh Whisper large-v3. Kalimat sulit berisi angka, singkatan, dan istilah Inggris. Data latih tiny-voca-id disaring dengan Whisper, sehingga ia mungkin sedikit diuntungkan di sini.
- **Beda fonem** membandingkan bunyi yang dikenali wav2vec2 dengan dua orang yang membaca kalimat yang sama. Dua orang itu sendiri berbeda sekitar 38%, maka angka di sekitar 35 sampai 39% tidak bisa diurutkan. Hanya MCU dan Tutur yang jelas lebih jauh.
- **UTMOS tiny-voca-id** adalah rata-rata empat suara. Pada versi standar: perempuan 3,52, laki-laki 3,17, anak laki-laki 2,86, anak perempuan 2,25. Pada versi ringan, suara laki-laki turun ke 2,22.
- **Memori** termasuk Python dan pustakanya. Pada MCU yang terukur hanya program C pembuat suaranya, 13 MB tanpa pengolah teks, jadi tidak sebanding dengan yang lain.

## Catatan tiap mesin

- **tiny-voca-id** diuji dengan berkas 7,1 MB. Berkas sebelumnya (14,6 MB) mendapat 5,2% dan 2,3% kata salah, dengan UTMOS yang sama. Versi ringan diuji dengan berkas 4,5 MB. Berkas sebelumnya (9,8 MB) mendapat 5,1% dan 2,3%, dengan UTMOS 2,79. Berkas 4,5 MB dinilai tanggal 27 di CPU, yang lain di GPU. Enam belas klip kendali memberi teks Whisper yang sama di keduanya.
- **Tutur** dijalankan sesuai petunjuknya. Hasilnya cocok dengan dua dari tiga contoh suara di halaman modelnya, selain volumenya. Tiga contoh itu sendiri mendapat UTMOS 1,26 sampai 1,30, dan Whisper salah mendengar 58 sampai 92% katanya.
- **ArboTTS MCU** dibuat untuk mikrokontroler, bukan laptop. Program yang disertakan meminta berkas yang tidak diterbitkan, jadi bobotnya dijalankan dengan kode C sanoTTS. Program aslinya punya saringan dengung yang tidak ada di kode itu, sehingga nilai suaranya bisa lebih baik daripada di sini. Model ini juga menolak tanda kutip ganda, maka tanda itu dihapus dari tiga kalimat.
- **ArboTTS Nina** mendapat UTMOS 3,648 pada 120 kalimat ArboTTS. Angka yang mereka terbitkan sendiri 3,652.
- **Piper dan ArboTTS** juga memerlukan espeak-ng, yang tidak dihitung dalam ukuran.

## Mengulang pengujian

Perlu Linux, git, curl, [uv](https://docs.astral.sh/uv/), bubblewrap, dan kompilator C.

```bash
./fetch.sh                                                    # mesin pada versi yang diuji, dicocokkan SHA-256-nya
./sandbox.sh env/tutur/bin/python speak.py tutur --out audio  # tanpa internet, folder home tidak terlihat
mcu/speak.sh
python human.py test.tar.gz                                   # arsip id_id dari google/fleurs
python judge.py text naturalness phonemes voice               # sebaiknya dengan GPU
env/tutur/bin/python table.py engines/bench/arbo_tts_bench/text_metrics.py
```

Untuk kecepatan, tutup program lain, lalu jalankan `speak.py` dengan `--threads 1 --every 4` tanpa `--out`, dan `mcu/speak.sh speed`. Laptopnya Ryzen 5 6600H dengan WSL2.

## Sumber dan lisensi

Kode di sini Apache-2.0, kecuali `mcu/main.c` yang GPL-3.0 karena mengikuti kode sanoTTS. Lisensi kalimatnya ada di [NOTICE](NOTICE). Rekaman suara tidak disertakan.

- 120 kalimat dan penghitung kata dari [ARBO-TTS-Bench-ID](https://github.com/ARBO-TEAM/arbo-tts-bench-id) (MIT)
- 100 kalimat dan rekaman manusia dari [FLEURS](https://huggingface.co/datasets/google/fleurs) (CC BY 4.0)
- [Tutur](https://huggingface.co/sansaks/tutur) (MIT), [ArboTTS](https://github.com/ARBO-TEAM/arboTTS) (kode MIT, Nina Apache-2.0), [sanoTTS](https://github.com/Ampixa/sanoTTS) (GPL-3.0)
- [Piper](https://github.com/OHF-Voice/piper1-gpl) (GPL-3.0) dengan suara [`id_ID-news_tts-medium`](https://huggingface.co/rhasspy/piper-voices), yang dataset latihnya CC BY-NC-SA 4.0
