# Wadah gas (gas chamber) MQ-136

Wadah silinder kedap gas untuk sensor MQ-136. Tutupnya pakai ulir dan O-ring. Gas masuk
dari samping dekat dasar dan keluar lewat tutup. Hanya kepala bulat MQ-136 yang masuk ke
wadah. Modelnya dibuat dengan CadQuery di `gas_chamber.py`. Parameter ada di bagian atas
file. Saat dijalankan, skrip otomatis mengecek ukuran, lubang tembus, dan tabrakan ulir.

```bash
~/.local/share/3d-print-skill/venv/bin/python gas_chamber.py
```

## File

| File | Isi |
|---|---|
| `gas_chamber.py` | Model parametrik + cek |
| `gas_chamber_body.stl` | Body, **sudah pose cetak** (berdiri, bukaan ke atas) |
| `gas_chamber_lid.stl` | Tutup, **sudah pose cetak** (muka atas di bed) |
| `gas_chamber_neck_test_ring.stl` | Potongan bahu + leher body untuk uji ulir |
| `gas_chamber_assembly.step` | Rakitan untuk CAD lain |

## Ukuran

| | |
|---|---|
| Volume dalam | 1.06 L |
| Body | Ø130 × 91 mm (lebar 138 dengan boss inlet), dinding 2, lantai 2, bahu kerucut 45° |
| Leher | dinding 2.4, ujung atas dimiringkan 45° jadi rim selebar 6 mm untuk O-ring |
| Tutup | Ø130 × 18.5 mm, plafon 2.4 (3.6 di jalur O-ring), skirt 2.4 |
| Ulir tutup | Ø122, pitch 4, 3 putaran, sisi 45° (tanpa support), celah radial 0.35 |
| O-ring | **NBR 110 × 3 mm** (ID × tebal), alur Ø108–116 × 2.3 di tutup, tekan 23% |
| Lubang MQ-136 | Ø17.4 (`mq_d` = 17.0 + 0.4). **Ukur kepala sensor dulu.** |
| Lubang fitting PC8-02 (R 1/4) | Pilot Ø11.2, panjang 10 (inlet: samping Z=11, outlet: boss di tutup) |

**Kenapa dinding 2 mm cukup:** pada 2 kPa, tegangan dinding = P·r/t ≈ 0.06 MPa, jauh di
bawah kekuatan PETG (~50 MPa). Yang menentukan tebal dinding adalah kerapatan gas, bukan
kekuatan. Dinding 2 mm = 5 perimeter solid.

**Kenapa ulirnya cukup:** gaya terbesar di ulir datang dari menekan O-ring (±500 N),
bukan dari tekanan gas (±25 N). Tegangan geser ulir < 0.5 MPa.

**Muat atau tidak:** kepala MQ-136 berada di r ≤ 30.5 mm. Di bawah plafon masih ada
ruang bebas sampai r 53.5 mm dan sedalam 16 mm. PCB modul (±32 × 22) di sisi atas tutup
tidak menabrak hex fitting outlet: jarak antar sumbu 44 mm, sedangkan yang dibutuhkan
16 + 8.1 mm. Drat R 1/4 sepanjang ±10 mm terisi penuh di lubang 10 mm. Hex fitting
(16.2 mm antar-sudut) muat di muka boss inlet yang lebarnya 18 mm.

Drat R 1/4 sengaja **tidak** dicetak. Drat 19 TPI hasil FDM kasar dan bisa bocor.
Fitting kuningan tirus akan memotong dratnya sendiri di PETG, atau lubangnya bisa di-tap
R 1/4 dulu kalau ada tap.

## Cetak (Bambu A1 mini, PETG)

**Setting kedap gas.** Di Bambu Studio, ubah: wall loops **5**, top/bottom shell **6**,
support OFF. Hasil slice dengan setting itu (0.20 Standard, PETG Basic):

| Part | Filamen | Waktu |
|---|---|---|
| Body | 126 g | 3h 04m |
| Tutup | 64 g | 3h 04m |
| Ring uji leher | 33 g | 59m |

Body + tutup = 190 g. Versi sebelumnya 287 g, dan itu pun belum kedap gas.

- Flow ratio 1.03–1.05 dan outer wall lebih lambat membantu kerapatan.
- Pakai PETG, bukan PLA. PETG tahan H2S dan Tg-nya ±80 °C, aman untuk heater MQ yang hangat.

Urutan cetak yang disarankan: **tutup + ring uji dulu.** Cek ulir masuk enak, kepala
MQ-136 pas di lubang, dan fitting bisa diputar masuk. Kalau ulir seret, naikkan `clr`.
Kalau lubang MQ tidak pas, ubah `mq_d`. Jalankan ulang skrip, baru cetak body.

## Rakit

1. Lilit PTFE tape di fitting PC8-02, lalu putar ke lubang inlet (body) dan outlet (tutup).
2. Masukkan kepala MQ-136 dari atas ke lubang tutup. Segel sekelilingnya dengan lem
   silikon RTV. Isi juga celahnya kalau trimpot/komponen PCB mengganjal. Tunggu kering.
3. Pasang O-ring 110 × 3 di alur dalam tutup. Putar tutup sampai rapat dengan tangan.
   Kalau rim body sudah menempel plafon tutup, O-ring sudah tertekan pas.

## Uji bocor

Tutup lubang outlet. Beri tekanan kecil (±1–2 kPa, sesuai ambang ±1 kPa di rencana
digester) lewat inlet dengan spuit/selang. Olesi atau celupkan ke air sabun. Tidak boleh
ada gelembung di dinding, sambungan tutup, fitting, dan sekitar sensor. Kalau dinding
merembes, tambah wall loops atau flow, atau lapisi bagian dalam dengan epoxy.
