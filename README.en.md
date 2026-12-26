# Indonesian Tiny TTS Benchmark

[Baca dalam bahasa Indonesia](README.md)

Small Indonesian speech engines, tested with the same sentences, the same judges and the same laptop.

This test was made by the maker of [tiny-voca-id](https://github.com/0xNoramiya/tiny-voca-id), one of the engines in it. That is why the sentences, versions, scripts and raw scores are all here, so that anyone can repeat the results and dispute them.

## Results

Measured on 26 and 27 December 2026. Brackets hold the 95% confidence interval.

| Engine | Size | Words wrong, difficult | Words wrong, news | UTMOS | Phonemes unlike human | Voices |
|---|---|---|---|---|---|---|
| tiny-voca-id | 7.1 MB | 5.0% [3.6, 6.5] | 2.4% [1.5, 3.4] | 2.95 | 36% | 4 |
| tiny-voca-id light | 4.5 MB | 5.3% [3.7, 6.9] | 2.1% [1.2, 3.0] | 2.78 | 35% | 4 |
| Tutur | 8.0 MB | 94% [90, 101] | 88% [86, 90] | 1.26 | 65% | 1 |
| Piper `news_tts` | 63.2 MB | 8.7% [6.7, 10.9] | 3.3% [2.2, 4.6] | 2.57 | 36% | 1 |
| ArboTTS Nano | 9.0 MB | 14.1% [11.7, 16.6] | 7.1% [5.5, 8.8] | 3.36 | 39% | 1 |
| ArboTTS Nina v3 | 63.5 MB | 6.9% [5.6, 8.2] | 4.2% [3.1, 5.5] | 3.66 | 39% | 1 |
| ArboTTS MCU | 1.6 MB | 24.1% [21.5, 26.8] | 15.4% [12.9, 18.0] | 1.42 | 50% | 1 |
| Human recordings (FLEURS) | | | 5.3% and 5.7% | 1.85 and 2.00 | 38% and 39% | |

| Engine | Speed, 1 thread | Speed, 4 threads | Peak memory |
|---|---|---|---|
| tiny-voca-id | 17 times real time | 33 times | 174 MB |
| tiny-voca-id light | 34 times | 62 times | 131 MB |
| Tutur | 39 times | 50 times | 86 MB |
| Piper `news_tts` | 8 times | 18 times | 558 MB |
| ArboTTS Nano | 7 times | 13 times | 297 MB |
| ArboTTS Nina v3 | 8 times | 17 times | 502 MB |
| ArboTTS MCU | 5 times | not supported | not comparable |

`table.py` prints the character scores and all intervals. Nina was added because it is the same size as Piper.

## How to read this

- **There are no ratings by people (MOS) yet.** UTMOS is a machine's guess, trained on other languages. Even the real people in FLEURS get only 1.85 and 2.00, because they recorded with whatever equipment they had. UTMOS cannot replace ears.
- **Words wrong** are words that Whisper large-v3 heard differently. The difficult sentences hold numbers, abbreviations and English terms. The training data of tiny-voca-id was filtered with Whisper, so it may have a slight advantage here.
- **Phonemes unlike human** compares the sounds that wav2vec2 recognises with two people reading the same sentence. Those two differ from each other by about 38%, so values from 35 to 39% cannot be ranked. Only MCU and Tutur are clearly further away.
- **UTMOS of tiny-voca-id** is the mean of four voices. In the standard version: woman 3.52, man 3.17, boy 2.86, girl 2.25. In the light version the man's voice drops to 2.22.
- **Memory** includes Python and its libraries. For MCU we could only measure the C program that makes the sound, 13 MB without the text processing, so it does not compare with the others.

## Notes on the engines

- **tiny-voca-id** was tested with the 7.1 MB file. The earlier file (14.6 MB) got 5.2% and 2.3% of words wrong, with the same UTMOS. The light version was tested with the 4.5 MB file. The earlier file (9.8 MB) got 5.1% and 2.3%, with a UTMOS of 2.79. The 4.5 MB file was scored on the 27th on a CPU, everything else on a GPU. Sixteen control clips gave the same Whisper text on both.
- **Tutur** was run as its instructions say. Apart from the volume, the output matches two of the three samples on its model page. Those three samples themselves get a UTMOS of 1.26 to 1.30, and Whisper mishears 58 to 92% of their words.
- **ArboTTS MCU** is made for microcontrollers, not laptops. The program that comes with it asks for files that were not published, so its weights ran on the C code of sanoTTS. The original program has a hum filter that this code lacks, so the real voice may score better than it does here. The model also refuses the double quote character, which was removed from three sentences.
- **ArboTTS Nina** gets a UTMOS of 3.648 on the 120 ArboTTS sentences. Their own published figure is 3.652.
- **Piper and ArboTTS** also need espeak-ng, which is not counted in the size.

## Repeating the test

You need Linux, git, curl, [uv](https://docs.astral.sh/uv/), bubblewrap and a C compiler.

```bash
./fetch.sh                                                    # engines at the tested versions, checked against their SHA-256
./sandbox.sh env/tutur/bin/python speak.py tutur --out audio  # without internet, the home folder is hidden
mcu/speak.sh
python human.py test.tar.gz                                   # the id_id archive of google/fleurs
python judge.py text naturalness phonemes voice               # best with a GPU
env/tutur/bin/python table.py engines/bench/arbo_tts_bench/text_metrics.py
```

For speed, close other programs, then run `speak.py` with `--threads 1 --every 4` and without `--out`, and `mcu/speak.sh speed`. The laptop is a Ryzen 5 6600H running WSL2.

## Sources and licences

The code here is Apache-2.0, except `mcu/main.c`, which is GPL-3.0 because it follows sanoTTS code. The licences of the sentences are in [NOTICE](NOTICE). No recordings are included.

- 120 sentences and the word scorer from [ARBO-TTS-Bench-ID](https://github.com/ARBO-TEAM/arbo-tts-bench-id) (MIT)
- 100 sentences and human recordings from [FLEURS](https://huggingface.co/datasets/google/fleurs) (CC BY 4.0)
- [Tutur](https://huggingface.co/sansaks/tutur) (MIT), [ArboTTS](https://github.com/ARBO-TEAM/arboTTS) (code MIT, Nina Apache-2.0), [sanoTTS](https://github.com/Ampixa/sanoTTS) (GPL-3.0)
- [Piper](https://github.com/OHF-Voice/piper1-gpl) (GPL-3.0) with the voice [`id_ID-news_tts-medium`](https://huggingface.co/rhasspy/piper-voices), whose training dataset is CC BY-NC-SA 4.0
