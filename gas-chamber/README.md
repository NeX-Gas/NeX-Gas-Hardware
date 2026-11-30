# Wadah gas (gas chamber) MQ-136

Wadah silinder kedap gas untuk sensor MQ-136. Tutup ulir dengan O-ring, gas masuk dari
samping dekat dasar dan keluar dari tutup, hanya kepala bulat MQ-136 yang masuk ke wadah.
Model dibuat dengan CadQuery: `gas_chamber.py` (parameter di bagian atas, assert + cek
lubang tembus + cek tabrakan ulir jalan otomatis).

```bash
~/.local/share/3d-print-skill/venv/bin/python gas_chamber.py
```

## File

| File | Isi |
|---|---|
| `gas_chamber.py` | Model parametrik + cek |
| `gas_chamber_body.stl` | Body, **sudah pose cetak** (berdiri, bukaan ke atas) |
| `gas_chamber_lid.stl` | Tutup, **sudah pose cetak** (muka atas di bed) |
| `gas_chamber_neck_test_ring.stl` | Potongan leher body 20 mm untuk uji ulir |
| `gas_chamber_assembly.step` | Rakitan untuk CAD lain |

## Ukuran

| | |
|---|---|
| Volume dalam | 1.31 L |
| Body | Ø130 (boss inlet 136) × 125 mm, dinding 4, lantai 4 |
| Tutup | Ø136 (+rib grip) × 22 mm, plafon 5 |
| Ulir tutup | Ø120, pitch 6, sisi 45° (tanpa support), celah radial 0.35 |
| O-ring | **NBR 100 × 3 mm** (ID × tebal), alur Ø98–106 × 2.3 di tutup, tekan 23% |
| Lubang MQ-136 | Ø17.4 (`mq_d` = 17.0 + 0.4) — **ukur kepala sensor dulu** |
| Lubang fitting PC8-02 (R 1/4) | Ø11.2 pilot, panjang ≥ 10 (inlet: samping Z=15, outlet: tutup) |

Drat R 1/4 sengaja **tidak** dicetak: drat 19 TPI dari FDM kasar dan bocor. Fitting
kuningan tirus memotong drat sendiri di PETG (atau di-tap R 1/4 dulu kalau ada tap).

## Cetak (Bambu A1 mini, PETG)

Hasil slice profil default (0.20 Standard, PETG Basic, 3 wall, 15% infill, support OFF):

| Part | Filamen | Waktu |
|---|---|---|
| Body | 210 g | 6h 00m |
| Tutup | 77 g | 3h 00m |
| Ring uji leher | 42 g | 1h 30m |

**Wajib untuk kedap gas** — ubah di Bambu Studio sebelum cetak body & tutup:
- Wall loops **10** (dinding 4 mm jadi solid), top/bottom shell **6**.
- Flow ratio 1.03–1.05, outer wall lebih lambat. Filamen & waktu akan naik.
- PETG, bukan PLA (tahan H2S, Tg ~80 °C — heater MQ hangat).

Urutan cetak yang disarankan: **tutup + ring uji dulu** → cek ulir masuk enak, kepala
MQ-136 pas di lubang, fitting bisa diputar masuk. Kalau ulir seret, naikkan `clr`;
kalau lubang MQ tidak pas, ubah `mq_d`, jalankan ulang skrip. Baru cetak body.

## Rakit

1. Lilit PTFE tape di fitting PC8-02, putar ke lubang inlet (body) dan outlet (tutup).
2. Masukkan kepala MQ-136 dari atas ke lubang tutup, segel sekelilingnya dengan lem
   silikon RTV (isi juga celah kalau trimpot/komponen PCB mengganjal), tunggu kering.
3. Pasang O-ring 100 × 3 di alur dalam tutup, putar tutup sampai rapat tangan
   (rim body menempel plafon tutup = O-ring tertekan pas).

## Uji bocor

Tutup outlet, beri tekanan kecil (~1–2 kPa, sesuai ambang ±1 kPa di rencana digester)
lewat inlet dengan spuit/selang, olesi/celup air sabun. Tidak boleh ada gelembung di
dinding, sambungan tutup, fitting, dan sekitar sensor. Kalau dinding merembes: tambah
wall loops / flow, atau lapisi dalam dengan epoxy.
