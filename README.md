# Kelompok 3

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org/downloads/)
[![Webots R2025a](https://img.shields.io/badge/Webots-R2025a-red.svg)](https://cyberbotics.com/)
[![Serat Optik: Graded-Index](https://img.shields.io/badge/Serat%20Optik-Graded--Index-green.svg)](#)

| Nama |
| :--- |
| Ceriany Albaqy Kennedy |
| Keisha Nadira Salsabila |
| Sandy Fauzi Amrulloh |
| Nensya Arrum Fadylah |
| Achmad Syarif Maulana |
| Zahrah Amelia Putri Kuswara |

Repositori ini berisi perangkat lunak simulasi untuk Proyek Akhir mata kuliah Optika Modern, Departemen Fisika FMIPA Universitas Padjadjaran, dengan topik **komunikasi serat optik multimode *graded-index* untuk pengiriman perintah kendali ke *drone***.

## Demonstrasi Webots

![Demonstrasi tiga drone di Webots](docs/webots_demo.gif)

Rekaman demonstrasi di atas diputar dengan percepatan dua kali. *Drone* biru menerima perintah melalui sumber laser 100 Mbit/s, *drone* merah melalui cahaya putih 100 Mbit/s, dan *drone* cokelat melalui cahaya putih 10 Mbit/s. *Drone* biru dan *drone* cokelat mengeksekusi rangkaian perintah maju, kiri, mundur, kanan, maju, lalu tahan, sehingga lintasan proyeksinya pada lantai membentuk persegi berukuran 1,2 m. Sebaliknya, *drone* merah tetap bertahan di posisi semula karena seluruh paket perintahnya ditolak pada tahap pemeriksaan penerima.

![Tangkapan layar Webots di akhir demonstrasi](docs/webots_layar.png)

Tangkapan layar ini direkam secara otomatis oleh *controller* pada detik ke-36,4. Label pada bagian atas jendela menampilkan daya terima, pelebaran pulsa RMS, jumlah kesalahan bit, serta status paket terakhir bagi masing-masing *drone*, sedangkan baris bagian bawah menunjukkan panjang serat optik dan waktu simulasi.

![Kamera yang terpasang di setiap drone](docs/webots_kamera_drone.gif)

Rekaman kamera yang terpasang pada masing-masing *drone*, secara berurutan dari kiri ke kanan: *drone* laser 100 Mbit/s, *drone* cahaya putih 100 Mbit/s, dan *drone* cahaya putih 10 Mbit/s.

## Simulasi Komunikasi Serat Optik dan Gerak Drone

Program ini menyimulasikan sebuah *ground station* yang mengirimkan enam perintah gerak menuju *drone* melalui kanal serat optik multimode *graded-index* sepanjang 200 m. Kanal komunikasi dirancang bekerja satu arah (*simplex*) sesuai skenario defensif, sehingga *drone* hanya menerima instruksi gerak tanpa mengirimkan balik data telemetri. Dua jenis sumber cahaya dibandingkan pada laju transmisi 100 Mbit/s, yaitu laser berspektrum sempit dengan pusat panjang gelombang 550 nm dan cahaya putih berspektrum lebar pada rentang 400–700 nm. Meskipun daya optik yang tiba pada penerima untuk kedua sumber hampir setara, setiap komponen panjang gelombang pada cahaya putih merambat dengan indeks bias grup yang berbeda-beda, sehingga pulsa optik mengalami pelebaran dan bit-bit yang berdekatan saling bertumpuk.

Rangkaian bit yang terbaca pada sisi penerima kemudian diverifikasi per paket menggunakan pemeriksaan CRC-8. Paket yang dinyatakan valid diteruskan ke Webots untuk memperbarui target posisi *drone*, sedangkan paket yang mengalami kerusakan ditolak sehingga *drone* tetap mempertahankan posisinya. Melalui alur tersebut, dampak fisis dari perhitungan kanal optik dapat diamati secara langsung pada perbedaan gerak ketiga *drone*, yaitu *drone* laser, *drone* cahaya putih 100 Mbit/s, dan *drone* cahaya putih 10 Mbit/s.

## Isi perhitungan

| Perhitungan | Keterangan |
| :--- | :--- |
| Indeks bias silika | persamaan Sellmeier tiga suku beserta penurunan indeks grup $`n_g = n_1 - \lambda\,dn_1/d\lambda`$ |
| Kopling sumber ke serat | perhitungan apertur numerik, sudut penerimaan, dan efisiensi kopling terhadap sudut masuk berkas |
| Lintasan sinar | integrasi persamaan sinar meridional pada profil indeks parabola untuk 32 sinar |
| Respons impuls kanal | distribusi waktu tiba tiap sinar dan tiap panjang gelombang (256 titik spektrum) yang disusun sebagai filter FIR |
| Pengiriman frame | transmisi 256 bit NRZ-OOK, konvolusi dengan respons impuls kanal, anggaran daya optik, dan pencuplikan bit di tengah slot |
| Protokol perintah | penyusunan paket 24 bit yang memuat nomor urut, kode perintah, dan CRC-8 |
| Matriks pengujian | 10.1 perbandingan laser dan cahaya putih; 10.2 variasi panjang serat 50 m, 200 m, dan 1 km; 10.3 variasi daya TX, atenuasi, laju bit, panjang gelombang, dan sudut masuk |
| Grafik pengujian | pemetaan pengaruh panjang serat terhadap daya RX, waktu rambat, dan pelebaran pulsa, serta pengaruh atenuasi terhadap daya RX |
| Pembanding profil | perbandingan pelebaran modal serat *step-index* dan *graded-index* pada cahaya monokromatik 550 nm |
| Demonstrasi Webots | simulasi dinamika tiga *drone* quadrotor bermassa 1 kg yang bergerak mengikuti paket yang lolos verifikasi |

## Diagram alir program

![Diagram alir program](docs/flowchart_program.png)

Diagram alir di atas disusun menggunakan notasi standar ISO 5807 dan dibagi ke dalam dua kolom kerja. Kolom A menggambarkan tahapan simulasi kanal optik pada Python, dimulai dari pemasukan parameter serat optik, pengulangan perhitungan untuk tiga skenario uji (laser 100 Mbit/s, cahaya putih 100 Mbit/s, dan cahaya putih 10 Mbit/s), hingga penyimpanan hasil ke berkas `misi_webots.json`. Kolom B menggambarkan sistem kendali *drone* pada Webots yang membaca berkas tersebut, lalu pada setiap selang waktu 8 ms membaca keluaran sensor, memeriksa paket yang telah mencapai jadwal eksekusinya, dan menghitung kecepatan sudut keempat motor hingga simulasi mencapai detik ke-36. Kedua kolom dihubungkan melalui konektor A, sehingga keluaran perhitungan dari Python langsung berperan sebagai masukan kendali bagi Webots.

## Struktur proyek

```text
Final_Kelompok_3/
├── README.md                       # dokumentasi
├── LICENSE                         # lisensi MIT
├── requirements.txt                # daftar dependensi Python
├── .gitignore                      # berkas yang tidak ikut diunggah
├── main.py                         # titik masuk: hitung ulang, buka Webots, atau uji Webots
├── Final_Kelompok_3.ipynb          # notebook: parameter, simulasi, tabel, grafik, dan analisis
├── Hitung_Ulang.bat                # pintasan Windows untuk python main.py --hitung
├── Jalankan_Webots.bat             # pintasan Windows untuk python main.py --webots
├── src/                            # modul perhitungan
│   ├── protokol.py                 # paket perintah, CRC-8, dan susunan frame 256 bit
│   ├── kanal_optik.py              # Sellmeier, lintasan sinar, respons FIR, pembacaan bit, dan matriks uji
│   ├── hasil_simulasi.py           # penyusunan tabel CSV, Excel, dan misi Webots
│   └── visualisasi.py              # grafik pengujian, panel kanal, diagram mata, dan gerak drone
├── webots/                         # proyek Webots R2025a
│   ├── worlds/
│   │   └── komunikasi_drone.wbt    # dunia dengan tiga drone
│   └── controllers/
│       └── drone_optik/
│           ├── drone_optik.py      # pemeriksa paket dan kendali motor drone
│           └── runtime.ini         # perintah Python yang dipakai Webots
├── tests/
│   └── uji_proyek.py               # uji protokol, kanal optik, dan log gerak Webots
├── docs/                           # gambar untuk README
│   ├── flowchart_program.png       # diagram alir program
│   ├── webots_demo.gif             # rekaman tiga drone di Webots
│   ├── webots_kamera_drone.gif     # rekaman kamera di setiap drone
│   └── webots_layar.png            # tangkapan layar Webots di akhir demonstrasi
└── hasil/                          # data hasil simulasi
    ├── 10.1_Sumber.csv             # matriks 10.1: laser dan cahaya putih
    ├── 10.2_Jarak.csv              # matriks 10.2: panjang serat 50 m, 200 m, dan 1 km
    ├── Angka_variasi.csv           # matriks 10.3: variasi daya TX, atenuasi, laju bit, panjang gelombang, dan sudut
    ├── Grafik_jarak.csv            # sapuan panjang serat 0,05–1 km
    ├── Grafik_atenuasi.csv         # sapuan atenuasi 0–10 dB/km
    ├── Acuan_profil.csv            # pembanding step-index dan graded-index
    ├── Uji_numerik.csv             # galat uji numerik
    ├── Webots.csv                  # bit kirim dan bit terima tiap paket untuk ketiga kasus
    ├── misi_webots.json            # paket yang dibaca controller Webots
    ├── grafik/                     # grafik keluaran program
    │   ├── 01_Pengujian.png        # empat grafik pengujian panjang serat dan atenuasi
    │   ├── 02_laser.png            # panel kanal laser 100 Mbit/s
    │   ├── 03_putih.png            # panel kanal cahaya putih 100 Mbit/s
    │   ├── 04_putih_lambat.png     # panel kanal cahaya putih 10 Mbit/s
    │   ├── 05_Diagram_mata.png     # diagram mata ketiga kasus
    │   ├── 06_Acuan_profil.png     # pembanding step-index dan graded-index
    │   └── 07_Gerak_Webots.png     # lintasan dan ketinggian drone dari log Webots
    └── webots/                     # log demonstrasi Webots
        ├── *_gerak.csv             # posisi, target, dan sikap drone setiap 0,1 detik
        ├── *_perintah.csv          # waktu eksekusi dan status setiap paket
        └── *_selesai.json          # jumlah paket diterima serta posisi dan target akhir
```

Ketergantungan antarmodul tersusun secara berurutan: `protokol` → `kanal_optik` → `hasil_simulasi` dan `visualisasi` → `main.py`. *Controller* Webots hanya mengimpor modul `protokol`, sehingga proses verifikasi CRC pada Webots memanfaatkan fungsi yang identik dengan penerima di Python. Direktori `hasil` turut menyimpan data CSV, JSON, dan grafik PNG dari perhitungan optik maupun demonstrasi Webots, sehingga *notebook*, `tests/uji_proyek.py`, serta berkas dunia Webots dapat langsung dijalankan setelah repositori diunduh tanpa memerlukan penghitungan ulang terlebih dahulu. Seluruh berkas keluaran di dalam direktori tersebut akan diperbarui secara otomatis setiap kali `main.py` atau simulasi Webots dijalankan kembali. Selain itu, program menghasilkan berkas Excel `Hasil_Kelompok_3.xlsx`, salinan PDF untuk setiap grafik, serta tangkapan layar Webots beresolusi penuh pada direktori yang sama, namun ketiganya dikecualikan dari repositori melalui `.gitignore`. Gambar tangkapan layar yang ditampilkan pada dokumen README ini merupakan versi terkompresi yang disimpan di direktori `docs`.

## Kebutuhan sistem

- Python 3.12 (program telah diuji menggunakan Python 3.12.5)
- NumPy 2.4.6, SciPy 1.17.1, pandas 3.0.3, Matplotlib 3.10.9, dan openpyxl 3.1.5, sesuai rincian pada `requirements.txt`
- Jupyter beserta `ipykernel`, hanya diperlukan apabila hendak membuka *notebook*
- Webots R2025a untuk menjalankan simulasi demonstrasi *drone*
- Tidak memerlukan GPU

Pemasangan dependensi dilakukan melalui perintah berikut:

```bash
pip install -r requirements.txt
```

`main.py` menelusuri lokasi instalasi Webots secara berurutan melalui variabel lingkungan `WEBOTS_HOME`, direktori `C:\Program Files\Webots`, lalu daftar aplikasi terpasang pada *registry* Windows. Apabila Webots terpasang pada direktori lain dan belum terdeteksi, variabel `WEBOTS_HOME` perlu diarahkan ke direktori instalasi tersebut.

## Cara menjalankan

Jalankan perintah berikut dari direktori utama repositori:

```bash
python main.py --hitung
python main.py --webots
```

Perintah pertama mengeksekusi seluruh matriks pengujian beserta pembuatan grafik, lalu menyimpan seluruh keluarannya ke direktori `hasil`. Perintah kedua membuka dunia Webots dalam mode *realtime*; apabila `hasil/misi_webots.json` belum tersedia, `main.py` akan menjalankan tahap perhitungan secara otomatis terlebih dahulu. Simulasi akan terjeda (*pause*) secara otomatis setelah demonstrasi tuntas pada detik ke-36, lalu tombol *Reset Simulation* dapat digunakan untuk mengulanginya dari awal. Pada sistem operasi Windows, kedua perintah tersebut juga dapat dieksekusi dengan mengeklik ganda berkas `Hitung_Ulang.bat` atau `Jalankan_Webots.bat`.

Untuk melihat alur prosesnya secara lebih terperinci, urutan kerja program berjalan melalui tahapan berikut yang bersesuaian dengan diagram alir di atas:

1. `protokol.py` menyusun *frame* sepanjang 256 bit yang terdiri atas preambule 40 bit, enam paket perintah masing-masing 24 bit (Maju, Kiri, Mundur, Kanan, Maju, Tahan), serta 72 bit acak dengan *seed* 3 sebagai pengisi.
2. `kanal_optik.py` mendiskretkan spektrum sumber cahaya menjadi 256 titik panjang gelombang, lalu menghitung efisiensi kopling untuk setiap panjang gelombang berdasarkan sudut masuk berkas cahaya.
3. Persamaan lintasan sinar diintegrasikan untuk 32 sinar dengan amplitudo berbeda sehingga diperoleh waktu tiba untuk setiap pasangan sinar dan panjang gelombang. Distribusi waktu tiba tersebut kemudian disusun menjadi respons impuls FIR beserta penguatan (*gain*) kanal.
4. Sinyal *frame* dikonvolusikan dengan respons impuls kanal, lalu daya optik terima dibandingkan terhadap ambang sensitivitas detektor. Setelah tahap tersebut, sinyal dicuplik tepat di tengah setiap slot bit dan dibandingkan dengan ambang keputusan setengah daya bit 1.
5. Rangkaian bit terima dipisahkan kembali per paket, lalu masing-masing paket diperiksa kesesuaian CRC-8 dan nomor urutnya. Sebuah paket hanya dinyatakan diterima apabila tautan (*link*) tersambung, CRC cocok, kode perintah dikenali, dan nomor urutnya sesuai.
6. `hasil_simulasi.py` menjalankan seluruh matriks pengujian dan menyimpan tabel CSV, berkas `Hasil_Kelompok_3.xlsx`, serta `misi_webots.json`, sedangkan `visualisasi.py` menyimpan seluruh grafik keluaran ke direktori `hasil/grafik`.
7. Di dalam lingkungan Webots, `drone_optik.py` membaca `misi_webots.json` dan memverifikasi ulang satu paket setiap interval 4 detik terhitung mulai detik ke-6. Paket yang lolos pemeriksaan menggeser target posisi *drone* sejauh 1,2 m, sedangkan paket yang ditolak menyebabkan *drone* tetap mempertahankan posisinya. Data posisi dan sikap *drone* juga direkam setiap 0,1 detik ke dalam direktori `hasil/webots`.

Verifikasi ulang keseluruhan sistem dapat dijalankan melalui perintah berikut:

```bash
python main.py --uji-webots
python tests/uji_proyek.py
```

Opsi `--uji-webots` menjalankan Webots dalam mode cepat dengan jendela diperkecil, lalu menutup aplikasi secara otomatis setelah demonstrasi selesai dan memperbarui berkas log pada `hasil/webots`. Log tersebut dibaca oleh `tests/uji_proyek.py` serta oleh sel grafik gerak *drone* di dalam *notebook*. Karena berkas log hasil demonstrasi telah disertakan di dalam repositori, kedua pengujian tersebut tetap dapat dijalankan tanpa harus membuka Webots terlebih dahulu. *Notebook* perlu dibuka dari direktori utama repositori karena sel inisiasinya menggunakan direktori kerja aktif untuk mengakses `src` dan `hasil`.

Berkas dunia `webots/worlds/komunikasi_drone.wbt` juga dapat dibuka secara langsung melalui Webots tanpa perantaraan `main.py`. *Controller* akan membaca `hasil/misi_webots.json` dari direktori utama repositori dan memanggil perintah `python` yang terdaftar pada `PATH` sesuai konfigurasi `runtime.ini`.

## Teori singkat

Seluruh persamaan matematis pada bagian ini merujuk langsung pada implementasi kode dalam `src/kanal_optik.py`, `src/protokol.py`, dan `webots/controllers/drone_optik/drone_optik.py`. Parameter acuan yang digunakan meliputi panjang serat $L = 200$ m, jari-jari inti $a = 25$ µm, beda indeks bias relatif $\Delta = 0{,}01$, daya kirim $P_{TX} = 0$ dBm, koefisien atenuasi $\alpha = 3$ dB/km, rugi tetap 1 dB, sensitivitas detektor −20 dBm, sudut masuk berkas 2°, serta efisiensi kopling maksimum 0,8.

### 1. Indeks bias silika dan profil graded-index (`kanal_optik.py`)

Indeks bias inti serat dihitung berdasarkan persamaan Sellmeier untuk silika lebur (*fused silica*) dengan panjang gelombang $\lambda$ dalam satuan µm:

```math
n_1^2(\lambda) = 1 + \sum_{i=1}^{3} \frac{B_i\,\lambda^2}{\lambda^2 - \lambda_i^2}
```

dengan koefisien $`B_i = (0{,}6961663;\ 0{,}4079426;\ 0{,}8974794)`$ dan $`\lambda_i = (0{,}0684043;\ 0{,}1162414;\ 9{,}896161)`$ µm. Karena selubung pulsa optik merambat pada kecepatan grup, waktu tempuh dihitung menggunakan indeks bias grup:

```math
n_g(\lambda) = n_1 - \lambda\frac{dn_1}{d\lambda}
```

Turunan $dn_1/d\lambda$ dievaluasi secara analitik langsung dari persamaan Sellmeier. Distribusi indeks bias di dalam inti serat berubah secara parabolik terhadap jari-jari $r$:

```math
n^2(r) = n_1^2\left[1 - 2\Delta\left(\frac{r}{a}\right)^2\right], \qquad r \le a
```

sehingga diperoleh indeks bias selubung $n_2 = n_1\sqrt{1-2\Delta}$ dan apertur numerik $NA = n_1\sqrt{2\Delta}$.

### 2. Kopling cahaya ke serat (`kanal_optik.py`)

Sudut penerimaan serat dinyatakan oleh $\theta_a = \arcsin(NA)$. Berkas cahaya yang memasuki ujung serat pada sudut $\theta$ terkopel dengan efisiensi:

```math
\eta(\lambda) = \begin{cases}
\eta_{\mathrm{maks}}\exp\!\left[-2\left(\dfrac{\theta}{\theta_a}\right)^2\right], & \theta < \theta_a \\
0, & \theta \ge \theta_a
\end{cases}
```

Pada sudut masuk 15°, nilai $\theta$ telah melampaui $\theta_a$ (sekitar 12°), sehingga tidak ada daya cahaya yang berhasil terkopel ke dalam inti serat dan tautan langsung terputus.

### 3. Persamaan sinar dan waktu tiba (`kanal_optik.py`)

Lintasan sinar meridional ditelusuri menggunakan variabel tak berdimensi $\rho = r/a$ dan $s = z/a$. Dari persamaan eikonal sinar $`\frac{d}{d\ell}\left(n\frac{d\mathbf{r}}{d\ell}\right) = \nabla n`$, trayektori pada profil indeks parabola memenuhi persamaan diferensial berikut:

```math
\frac{d^2\rho}{ds^2} = -\frac{2\Delta\,\rho\,(1+\rho'^2)}{1-2\Delta\rho^2}
```

Waktu tempuh rambat dihitung secara bersamaan melalui panjang lintasan optik ternormalisasi $\tau$:

```math
\frac{d\tau}{ds} = \sqrt{1-2\Delta\rho^2}\,\sqrt{1+\rho'^2}, \qquad t = \frac{a\,n_g(\lambda)}{c}\,\tau\!\left(\frac{L}{a}\right)
```

Setiap sinar dimulai tepat dari sumbu serat, $\rho(0) = 0$, dengan kemiringan awal:

```math
\rho'(0) = \sqrt{\frac{2\Delta u_k^2}{1-2\Delta u_k^2}}, \qquad u_k^2 = \frac{k-\tfrac{1}{2}}{N}, \quad k = 1, \dots, N
```

dengan $u_k$ menyatakan jari-jari titik balik sinar indeks $k$ dan jumlah sinar $N = 32$. Integrasi numerik dihentikan ketika sinar kembali memotong sumbu serat, sehingga diperoleh panjang serta waktu tempuh untuk satu setengah siklus. Karena lintasan sinar berulang secara periodik di sepanjang inti, total waktu tempuh sepanjang $L$ dihitung dari kelipatan setengah siklus penuh ditambah sisa lintasannya yang dievaluasi melalui *dense output*. Sebagai pembanding untuk serat *step-index*, waktu tiba sinar dihitung secara langsung melalui hubungan:

```math
t = \frac{L\,n_g}{c\sqrt{1-2\Delta u_k^2}}
```

### 4. Respons impuls dan pembacaan bit (`kanal_optik.py`)

Spektrum sumber laser dimodelkan mengikuti distribusi Gaussian berpusat pada 550 nm dengan lebar spektral $\sigma = 1$ nm (dicuplik hingga $\pm 5\sigma$), sedangkan spektrum cahaya putih dimodelkan merata pada rentang 400–700 nm. Kedua spektrum didiskretkan menjadi 256 titik dengan bobot daya $p_j$. Setiap pasangan panjang gelombang $j$ dan sinar $k$ selanjutnya memperoleh bobot kontribusi:

```math
w_{jk} = \frac{p_j\,\eta_j}{N \sum_j p_j\,\eta_j}
```

Penguatan kanal (*gain*), waktu tiba rata-rata, dan pelebaran pulsa RMS dirumuskan sebagai:

```math
\begin{aligned}
G &= \left(\sum_j p_j\,\eta_j\right) 10^{-(L_{\mathrm{tetap}} + \alpha L)/10}, \\
\bar{t} &= \sum_{j,k} w_{jk}\,t_{jk}, \qquad \sigma_t = \sqrt{\sum_{j,k} w_{jk}\,(t_{jk}-\bar{t})^2}
\end{aligned}
```

Respons impuls diskret disusun pada selang pencuplikan $\Delta t = T_b/128$. Waktu tiba $t_{jk}$ yang jatuh di antara indeks sampel $m$ dan $m+1$ didistribusikan secara linear ke kedua sampel tersebut dengan fraksi pembobot $f$:

```math
h[m] \leftarrow h[m] + G\,w_{jk}(1-f), \qquad h[m+1] \leftarrow h[m+1] + G\,w_{jk}\,f
```

sehingga jumlah seluruh komponen $h$ tetap konservatif dan bernilai sama dengan $G$. Sinyal kirim NRZ-OOK $`x[n] = P_{TX}\,b_{\lfloor n/128 \rfloor}`$ kemudian dikonvolusikan dengan respons impuls kanal:

```math
y[n] = \sum_m x[n-m]\,h[m]
```

Daya optik terima beserta syarat keterhubungan tautan dinyatakan oleh:

```math
P_{RX} = P_{TX} + 10\log_{10} G \quad (\mathrm{dBm}), \qquad P_{RX} \ge -20\ \mathrm{dBm}
```

Penerima mencuplik sinyal keluaran $y$ tepat pada titik tengah setiap slot bit, lalu menetapkan keputusan logika bit menggunakan ambang setengah daya bit 1:

```math
t_i = \bar{t} + \left(i + \tfrac{1}{2}\right)T_b, \qquad
\hat{b}_i = \begin{cases}
1, & y(t_i) \ge \tfrac{1}{2}P_{TX}\,G \\
0, & \text{lainnya}
\end{cases}
```

Pada laju 100 Mbit/s, lebar satu slot bit $T_b$ hanya sebesar 10 ns. Apabila nilai $\sigma_t$ telah mendekati orde $T_b$, energi pulsa dari bit 1 akan meluber ke slot bit yang berdekatan sehingga hasil pencuplikan dapat jatuh pada sisi ambang yang keliru.

### 5. Paket perintah dan CRC-8 (`protokol.py`)

Setiap paket perintah terdiri atas tiga byte yang berturut-turut memuat nomor urut, kode perintah, dan nilai CRC-8 yang dihitung dari dua byte pertama.

| Bit | 1–8 | 9–16 | 17–24 |
| :--- | :---: | :---: | :---: |
| Isi | nomor urut | kode perintah | CRC-8 |

Perhitungan CRC-8 menggunakan polinomial pembangkit $x^8 + x^2 + x + 1$ (`0x07`) dengan nilai inisialisasi 0. Pemetaan kode perintah ditetapkan sebagai 0 (Tahan), 1 (Maju), 2 (Kiri), 3 (Mundur), dan 4 (Kanan). Sebuah paket dinyatakan valid apabila keempat syarat berikut terpenuhi secara serentak:

```math
P_{RX} \ge -20\ \mathrm{dBm} \ \land\ \text{CRC cocok} \ \land\ \text{kode dikenal} \ \land\ \text{nomor terima} = \text{nomor kirim}
```

### 6. Gerak drone di Webots (`drone_optik.py`)

Masing-masing *drone* dimodelkan sebagai benda tegar bermassa 1 kg dengan empat propeler, dan simulasi fisika Webots dijalankan pada selang waktu 8 ms. *Controller* membaca data dari GPS, IMU, serta giroskop, lalu menghitung percepatan acuan berdasarkan galat posisi:

```math
a_{x,y} = 1{,}4\,(x_{\mathrm{target}} - x) - 2{,}2\,\dot{x}, \qquad a_z = 6{,}0\,(z_{\mathrm{target}} - z) - 4{,}0\,\dot{z}
```

dengan batas saturasi $a_{x,y}$ sebesar ±1,8 m/s² dan $a_z$ pada rentang −4 hingga 5 m/s². Percepatan horizontal selanjutnya dikonversi menjadi sudut target *roll* dan *pitch* sebesar $a/g$ (dibatasi maksimal 0,22 rad), lalu torsi kendali dihitung dari galat sikap serta laju sudut giroskop. Gaya angkat total:

```math
T = \frac{m\,(g + a_z)}{\cos\phi\,\cos\theta}
```

didistribusikan ke keempat motor bersama komponen torsi *roll*, *pitch*, dan *yaw*, dengan nilai penyebut $\cos\phi\cos\theta$ dibatasi minimal 0,7. Kecepatan sudut setiap motor kemudian ditentukan melalui hubungan $\omega_i = \sqrt{F_i / k_T}$ dengan konstanta gaya dorong $k_T = 10^{-5}$.

Target ketinggian jelajah 1,5 m dicapai secara bertahap pada fase lepas landas. Paket urutan $k$ ($k = 0, \dots, 5$) diperiksa pada waktu $t = 6 + 4k$ detik; apabila lolos verifikasi, posisi target digeser sejauh 1,2 m sesuai kode perintahnya (Maju ke $+x$, Kiri ke $+y$, Mundur ke $-x$, Kanan ke $-y$, sedangkan Tahan mempertahankan koordinat). Interval jeda 4 detik ini semata-mata mengatur ritme visual demonstrasi dan berdiri terpisah dari waktu rambat optik yang berorde sekitar 0,99 µs.

### Pilihan metode numerik

| Komponen | Pendekatan | Modul |
| :--- | :--- | :--- |
| Indeks grup | turunan analitik persamaan Sellmeier | `kanal_optik.py` |
| Spektrum sumber | kuadratur aturan titik tengah, 256 panjang gelombang | `kanal_optik.py` |
| Persamaan sinar | Runge–Kutta orde 8 Dormand–Prince (`solve_ivp`, DOP853), `rtol` $10^{-11}$, `atol` $10^{-13}$, langkah maksimum 0,5 | `kanal_optik.py` |
| Akhir setengah siklus | deteksi *event* saat $\rho$ melintasi nol dari positif ke negatif | `kanal_optik.py` |
| Waktu sepanjang serat | pemanfaatan periodisitas setengah siklus dan *dense output* | `kanal_optik.py` |
| Respons impuls | filter FIR dengan interpolasi linear ke dua sampel berdekatan, $\Delta t = T_b/128$ | `kanal_optik.py` |
| Konvolusi | transformasi Fourier cepat / FFT (`scipy.signal.fftconvolve`) | `kanal_optik.py` |
| Sampel bit | interpolasi linear (`numpy.interp`) tepat di tengah slot bit | `kanal_optik.py` |
| Deteksi galat | CRC-8 dengan polinomial `0x07` | `protokol.py` |
| Dinamika drone | mesin fisika Webots (ODE), langkah waktu 8 ms | `drone_optik.py` |

## Pengujian dan validasi

Skrip `tests/uji_proyek.py` mengeksekusi tiga kelompok pengujian terverifikasi:

- **Protokol.** Nilai CRC-8 untuk urutan uji standar `123456789` harus menghasilkan `0xF4`, dan setiap gangguan satu bit tunggal pada keenam paket perintah wajib terdeteksi.
- **Kanal optik.** Seluruh uji numerik pada tabel di bawah wajib memenuhi batas toleransi, dan ketiga skenario Webots harus menghasilkan jumlah paket diterima sebesar 6, 0, dan 6 paket. Selain itu, kenaikan daya TX sebesar 3 dB harus menaikkan daya terima tepat sebesar 3 dB tanpa mengubah hasil pembacaan bit, sudut masuk 15° wajib memutus tautan, serta daya TX sebesar −30 dBm tidak boleh meloloskan satu paket pun.
- **Log Webots.** Setiap *drone* harus merekam sedikitnya 300 baris data hingga detik ke-36, menjaga ketinggian di atas 1,3 m sesudah detik ke-5, mempertahankan sudut *roll* dan *pitch* di bawah 0,30 rad, serta berakhir pada jarak kurang dari 2 cm dari target akhirnya. *Drone* cahaya putih 100 Mbit/s tidak boleh bergeser melebihi 2 cm dari titik awal, sedangkan kedua *drone* lainnya harus menempuh perpindahan lebih dari 1,1 m pada sumbu $x$ maupun sumbu $y$.

Uji numerik (`uji_numerik` pada `kanal_optik.py`) membandingkan waktu rambat sinar hasil integrasi numerik terhadap solusi analitik eksak untuk profil indeks parabola:

```math
\begin{aligned}
t &= \frac{L\,n_g}{c\,q}\left[1 - \Delta u^2 + \Delta u^2\,\frac{\sin 2kL}{2kL}\right], \\
q &= \sqrt{1-2\Delta u^2}, \qquad k = \frac{\sqrt{2\Delta}}{a\,q}
\end{aligned}
```

| Uji | Galat relatif | Batas |
| :--- | :---: | :---: |
| Waktu sinar terhadap solusi eksak | $8{,}4 \times 10^{-16}$ | $10^{-8}$ |
| Konservasi gain FIR, laser / putih | $4{,}2 \times 10^{-16}$ / $2{,}1 \times 10^{-16}$ | $10^{-10}$ |
| Momen pertama FIR, laser / putih | $2{,}2 \times 10^{-16}$ / $2{,}2 \times 10^{-16}$ | $10^{-10}$ |
| Konvergensi $\sigma_t$ saat jumlah panjang gelombang, sinar, dan sampel digandakan, laser / putih | $1{,}7 \times 10^{-5}$ / $1{,}1 \times 10^{-5}$ | $10^{-3}$ |
| Perubahan keputusan bit saat grid digandakan | 0 bit | 0 bit |
| FFT terhadap konvolusi langsung | $5{,}6 \times 10^{-17}$ | $10^{-12}$ |

Cuplikan keluaran eksekusi ketiga perintah utama:

```text
> python main.py --hitung
Sumber Spektrum (nm)  P TX (dBm)  P RX bit 1 (dBm)  Delta T RMS (ns)  Waktu rambat (us)  Salah bit  Paket diterima  Perintah benar               Status
 Laser 550 (sigma 1)         0.0         -2.813824          0.079776           0.989440          0               6               6 Semua paket diterima
 Putih       400-700         0.0         -2.813532          7.818831           0.991403         49               0               0    Ada paket ditolak
Perhitungan selesai dalam 8.4 s.

> python main.py --uji-webots
laser selesai paket 6 posisi [-2.8, 0.0, 1.5]
putih selesai paket 0 posisi [0.0, 0.0, 1.5]
putih_lambat selesai paket 6 posisi [5.2, 0.0, 1.5]

> python tests/uji_proyek.py
Uji optik, protokol, dan log dinamika Webots lulus.
```

## Hasil utama

Ringkasan skenario demonstrasi pada serat optik *graded-index* sepanjang 200 m:

| Besaran | Laser 100 Mbit/s | Cahaya putih 100 Mbit/s | Cahaya putih 10 Mbit/s |
| :--- | :---: | :---: | :---: |
| Spektrum | 550 nm ($\sigma = 1$ nm) | 400–700 nm | 400–700 nm |
| Daya terima bit 1 (dBm) | −2,814 | −2,814 | −2,814 |
| Waktu rambat rata-rata (µs) | 0,989 | 0,991 | 0,991 |
| Pelebaran RMS $\sigma_t$ (ns) | 0,080 | 7,819 | 7,819 |
| Bit salah dari 256 bit | 0 | 49 | 0 |
| Paket diterima | 6 dari 6 | 0 dari 6 | 6 dari 6 |
| Posisi akhir drone di Webots (m) | (−2,8; 0; 1,5) | (0; 0; 1,5) | (5,2; 0; 1,5) |

Daya optik terima pada ketiga skenario bernilai hampir identik karena penguatan kanal hanya dipengaruhi oleh efisiensi kopling dan redaman serat. Perbedaan kinerja muncul pada pelebaran pulsa, sebab nilai $\sigma_t$ cahaya putih sebesar 7,819 ns hampir menyamai durasi satu slot bit 10 ns pada laju 100 Mbit/s, sehingga 49 bit terbaca keliru dan seluruh enam paket gagal melewati verifikasi CRC. Akibatnya, *drone* cahaya putih 100 Mbit/s hanya bertahan diam pada koordinat awal. Ketika laju data diturunkan menjadi 10 Mbit/s, durasi satu slot bit meluas menjadi 100 ns, sehingga pelebaran pulsa yang sama tidak lagi memicu kesalahan bit dan *drone* kembali mampu mengeksekusi keenam perintah secara lengkap.

Mekanisme fisis tersebut diperlihatkan melalui panel kanal untuk ketiga skenario berikut. Setiap panel menampilkan lintasan sejumlah sinar di dalam inti serat, distribusi waktu tiba beserta nilai pelebaran RMS-nya, bentuk pulsa paket pertama setelah kompensasi tunda terhadap ambang pembacaan, serta perbandingan urutan bit kirim (TX) dan bit terima (RX) pada paket pertama.

**Laser 100 Mbit/s**

![Panel kanal laser 100 Mbit/s](hasil/grafik/02_laser.png)

**Cahaya putih 100 Mbit/s**

![Panel kanal cahaya putih 100 Mbit/s](hasil/grafik/03_putih.png)

**Cahaya putih 10 Mbit/s**

![Panel kanal cahaya putih 10 Mbit/s](hasil/grafik/04_putih_lambat.png)

Diagram mata merangkum fenomena yang sama ke dalam satu visualisasi terpadu. Pada skenario laser, bukaan mata terlihat lebar tepat di titik pencuplikan 0,5 durasi bit. Pada skenario cahaya putih 100 Mbit/s, ekor pulsa dari bit-bit sebelumnya masih tersisa ketika bit berikutnya dicuplik, sehingga jejak sinyal menyebar di sekitar ambang keputusan dan bukaan mata tertutup. Setelah laju transmisi diturunkan ke 10 Mbit/s, pulsa sempat mencapai level amplitudo penuh sebelum dicuplik, sehingga bukaan mata kembali terbuka jelas.

![Diagram mata ketiga kasus](hasil/grafik/05_Diagram_mata.png)

Hasil variasi panjang serat (matriks 10.2):

| Panjang serat | Daya terima (dBm) | $\sigma_t$ laser (ns) | $\sigma_t$ putih (ns) | Bit salah laser / putih | Paket diterima laser / putih |
| :--- | :---: | :---: | :---: | :---: | :---: |
| 50 m | −2,364 | 0,020 | 1,955 | 0 / 0 | 6 / 6 |
| 200 m | −2,814 | 0,080 | 7,819 | 0 / 49 | 6 / 0 |
| 1 km | −5,214 | 0,399 | 39,094 | 0 / 86 | 6 / 1 |

Pelebaran pulsa meningkat secara proporsional terhadap panjang serat. Pada jarak 1 km, tercatat satu paket cahaya putih yang lolos pemeriksaan CRC meskipun kode perintah di dalamnya keliru, sehingga hal ini menunjukkan bahwa CRC-8 tidak dapat menjamin seluruh kesalahan terdeteksi apabila jumlah bit yang rusak berlangsung serentak dalam jumlah besar.

Keempat grafik pengujian di bawah diperoleh dari sapuan panjang serat pada rentang 0,05–1 km (20 titik) dan variasi atenuasi pada rentang 0–10 dB/km (21 titik). Daya terima menurun secara linear terhadap panjang serat mengikuti koefisien atenuasi 3 dB/km, sedangkan pada serat sepanjang 200 m daya terima turun sebesar 0,2 dB untuk setiap kenaikan atenuasi 1 dB/km, yakni dari −2,21 dBm menjadi −4,21 dBm. Waktu rambat meningkat linear sekitar 4,95 µs per km. Pada ketiga grafik tersebut, kurva laser dan cahaya putih tampak hampir berimpit, sehingga perbedaan karakteristik kedua sumber cahaya baru terlihat mencolok pada grafik pelebaran pulsa. Pelebaran pulsa cahaya putih meningkat hingga 39 ns pada panjang serat 1 km, sementara pelebaran pulsa laser tetap berada di bawah 0,4 ns.

![Empat grafik pengujian](hasil/grafik/01_Pengujian.png)

Pada pembanding sumber monokromatik 550 nm sepanjang 200 m, pelebaran modal RMS serat *step-index* mencapai 2,898 ns (selisih waktu tiba 9,731 ns), sedangkan serat *graded-index* hanya sebesar 0,015 ns (selisih waktu tiba 0,049 ns). Profil indeks parabola mampu menekan pelebaran modal hingga sekitar 190 kali lebih kecil, namun cahaya putih tetap mengalami dispersi kromatik karena indeks grupnya bergantung pada panjang gelombang.

![Pembanding profil step-index dan graded-index](hasil/grafik/06_Acuan_profil.png)

Grafik gerak hasil pencatatan log Webots memperlihatkan konsekuensi langsung dari proses pembacaan paket tersebut. Lintasan horizontal *drone* laser dan *drone* cahaya putih 10 Mbit/s saling berimpit membentuk persegi 1,2 m dan berhenti 1,2 m di depan titik asal, sedangkan *drone* cahaya putih 100 Mbit/s tetap berada pada titik awalnya. Ketinggian ketiga *drone* naik menuju 1,5 m dalam kurun sekitar 5 detik pertama, lalu bertahan stabil hingga akhir simulasi.

![Lintasan dan ketinggian drone dari log Webots](hasil/grafik/07_Gerak_Webots.png)

Sebagai batasan pemodelan, simulasi ini mengasumsikan serat optik lurus tanpa tekukan, spektrum cahaya putih seragam, sinkronisasi *clock* ideal, serta detektor dengan respons datar tanpa derau. Selain itu, panjang serat dipertahankan konstan dan tidak berubah mengikuti pergeseran posisi *drone*, sehingga hasil penerimaan paket hanya berlaku untuk *frame* 256 bit yang diuji.

## Referensi

1. I. H. Malitson, "Interspecimen comparison of the refractive index of fused silica", *Journal of the Optical Society of America*, vol. 55, no. 10, 1965. Sumber koefisien Sellmeier silika.
2. A. W. Snyder dan J. D. Love, *Optical Waveguide Theory*, Chapman and Hall, 1983.
3. G. P. Agrawal, *Fiber-Optic Communication Systems*, edisi ke-4, Wiley, 2010.
4. B. E. A. Saleh dan M. C. Teich, *Fundamentals of Photonics*, edisi ke-2, Wiley, 2007.
5. E. Hairer, S. P. Nørsett, dan G. Wanner, *Solving Ordinary Differential Equations I: Nonstiff Problems*, edisi ke-2, Springer, 1993. Dasar metode DOP853.
6. W. W. Peterson dan D. T. Brown, "Cyclic codes for error detection", *Proceedings of the IRE*, vol. 49, no. 1, 1961.
7. O. Michel, "Cyberbotics Ltd. Webots™: Professional Mobile Robot Simulation", *International Journal of Advanced Robotic Systems*, vol. 1, no. 1, 2004.
8. P. Virtanen dkk., "SciPy 1.0: fundamental algorithms for scientific computing in Python", *Nature Methods*, vol. 17, 2020.

## Kontak

Sandy Fauzi Amrulloh (sandy24001@mail.unpad.ac.id)

## Lisensi

Kode pada `main.py`, `src/`, `tests/`, `webots/`, dan *notebook* menggunakan lisensi MIT (rincian terdapat pada berkas `LICENSE`).
