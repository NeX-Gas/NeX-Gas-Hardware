# Wadah gas (gas chamber) MQ-136

Wadah silinder kedap gas untuk sensor MQ-136. Tutupnya pakai ulir dan O-ring. Gas masuk
dari samping dekat dasar dan keluar lewat tutup. Seluruh tabung besi MQ-136 masuk ke tutup, sedangkan
PCB-nya duduk rata di atas tutup. Modelnya dibuat dengan CadQuery di `gas_chamber.py`. Parameter ada di bagian atas
file. Saat dijalankan, skrip otomatis mengecek ukuran, lubang tembus, dan tabrakan ulir.

```bash
~/.local/share/3d-print-skill/venv/bin/python gas_chamber.py          # Ø100 dengan MQ-136
~/.local/share/3d-print-skill/venv/bin/python gas_chamber.py mini55   # Ø55, hanya inlet + outlet
```

## File

| File | Isi |
|---|---|
| `gas_chamber.py` | Model parametrik + cek |
| `gas_chamber_body.stl` | Body, **sudah pose cetak** (berdiri, bukaan ke atas) |
| `gas_chamber_lid.stl` | Tutup, **sudah pose cetak** (muka atas di bed) |
| `gas_chamber_neck_test_ring.stl` | Potongan bahu + leher body untuk uji ulir |
| `gas_chamber_assembly.step` | Rakitan untuk CAD lain |
| `gas_chamber55_*` | Varian **mini55**: file yang sama untuk wadah Ø55 tanpa lubang MQ |

## Ukuran

| | |
|---|---|
| Volume dalam | 0.61 L |
| Body | Ø100 × 91 mm (lebar 108 dengan boss inlet), dinding 2, lantai 2, bahu kerucut 45° |
| Leher | dinding 2.4, ujung atas dimiringkan 45° jadi rim selebar 6 mm untuk O-ring |
| Tutup | Ø100 × 18.4 mm, plafon 2.4 (3.6 di jalur O-ring), skirt 2.4 |
| Ulir tutup | Ø92, pitch 4, 3 putaran, sisi 45° (tanpa support), celah radial 0.35 |
| O-ring | **NBR 80 × 3 mm** (ID × tebal), alur Ø78–86 × 2.3 di tutup, tekan 23% |
| Lubang MQ-136 | Ø20.4 (`mq_d` = 20.0 + 0.4), berupa selongsong 9 mm: 5 mm untuk celah kaki + 4 mm menjepit tabung besi. **Ukur diameter tabung besi dulu.** |
| Lubang fitting PC8-02 (R 1/4) | Pilot **tirus Ø12.4 → Ø11.8** sepanjang 10 mm (inlet: samping Z=11, outlet: boss di tutup) |

**Kenapa dinding 2 mm cukup:** pada 2 kPa, tegangan dinding = P·r/t ≈ 0.06 MPa, jauh di
bawah kekuatan PETG (~50 MPa). Yang menentukan tebal dinding adalah kerapatan gas, bukan
kekuatan. Dinding 2 mm = 5 perimeter solid.

**Kenapa ulirnya cukup:** gaya terbesar di ulir datang dari menekan O-ring (±500 N),
bukan dari tekanan gas (±25 N). Tegangan geser ulir < 0.5 MPa.

**Pemasangan MQ-136:** tabung besinya tergantung ±5 mm di bawah PCB pada kaki-kakinya.
Karena itu PCB diletakkan rata di atas tutup, dan lubangnya dibuat sebagai selongsong
sepanjang 9 mm. Bagian atas selongsong menampung celah kaki, 4 mm sisanya menjepit tabung
besi, dan segelnya berupa lem silikon RTV di ujung selongsong dari dalam tutup. Tepi
selongsong ada di r 24.6, jauh di dalam rim (r 38.5). PCB modul (±32 × 22) masih
berjarak 3.9 mm dari hex fitting outlet. Drat R 1/4 sepanjang ±10 mm terisi penuh di lubang 10 mm. Hex fitting
(16.2 mm antar-sudut) muat di muka boss inlet yang lebarnya 18 mm.

**Ukuran lubang fitting.** Drat R 1/4 (ISO 7) punya diameter luar 13.157 mm, diameter inti
11.445 mm, pitch 1.337 mm (19 TPI), dan tirus 1:16. Lubang lama Ø11.2 lebih kecil dari
diameter inti, padahal lubang hasil FDM biasanya tercetak 0.2–0.3 mm lebih kecil. Pantas
saja kekecilan saat dites. Lubang sekarang dibuat tirus mengikuti drat: Ø12.4 di mulut,
Ø11.8 di kedalaman 10 mm. Setelah susut cetak, drat fitting menggigit ±0.4–0.5 mm per
sisi. Kalau masih seret atau malah longgar, ubah `fit_d_mouth` / `fit_d_deep`.

Drat R 1/4 sengaja **tidak** dicetak. Drat 19 TPI hasil FDM kasar dan bisa bocor.
Fitting kuningan tirus akan memotong dratnya sendiri di PETG, atau lubangnya bisa di-tap
R 1/4 dulu kalau ada tap.

## Varian mini55

| | |
|---|---|
| Volume dalam | 0.12 L |
| Body | Ø55 × 71 mm (lebar 63 dengan boss inlet), dinding 2, lantai 2 |
| Tutup | Ø55 × 18.4 mm, outlet di tengah, tanpa lubang MQ |
| Ulir tutup | Ø47, pitch 4, 3 putaran, celah 0.35 |
| O-ring | **NBR 36 × 3 mm**, alur Ø34–42 × 2.3 |
| Slice (5 wall, 6 shell, PETG) | body 37 g / 1h 45m, tutup 18 g / 1h 30m, ring uji 12 g / 38m |

## Cetak (Bambu A1 mini, PETG)

**Setting kedap gas.** Di Bambu Studio, ubah: wall loops **5**, top/bottom shell **6**,
support OFF. Hasil slice dengan setting itu (0.20 Standard, PETG Basic):

| Part | Filamen | Waktu |
|---|---|---|
| Body | 91 g | 2h 34m |
| Tutup | 43 g | 2h 35m |
| Ring uji leher | 24 g | 49m |

Body + tutup = 134 g.

- Flow ratio 1.03–1.05 dan outer wall lebih lambat membantu kerapatan.
- Pakai PETG, bukan PLA. PETG tahan H2S dan Tg-nya ±80 °C, aman untuk heater MQ yang hangat.

Urutan cetak yang disarankan: **tutup + ring uji dulu.** Cek ulir masuk enak, tabung
besi MQ-136 pas di selongsong, dan fitting bisa diputar masuk. Kalau ulir seret, naikkan `clr`.
Kalau lubang MQ tidak pas, ubah `mq_d`. Jalankan ulang skrip, baru cetak body.

## Rakit

1. Lilit PTFE tape di fitting PC8-02, lalu putar ke lubang inlet (body) dan outlet (tutup).
2. Masukkan MQ-136 dari atas sampai PCB rata di atas tutup. Dari sisi dalam tutup, beri
   lem silikon RTV melingkar di antara tabung besi dan ujung selongsong. Tunggu kering.
3. Pasang O-ring 80 × 3 di alur dalam tutup. Putar tutup sampai rapat dengan tangan.
   Kalau rim body sudah menempel plafon tutup, O-ring sudah tertekan pas.

## Uji bocor

Tutup lubang outlet. Beri tekanan kecil (±1–2 kPa, sesuai ambang ±1 kPa di rencana
digester) lewat inlet dengan spuit/selang. Olesi atau celupkan ke air sabun. Tidak boleh
ada gelembung di dinding, sambungan tutup, fitting, dan sekitar sensor. Kalau dinding
merembes, tambah wall loops atau flow, atau lapisi bagian dalam dengan epoxy.
