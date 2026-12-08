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

Repositori ini memuat program simulasi untuk Proyek Akhir mata kuliah Optika Modern, Departemen Fisika FMIPA Universitas Padjadjaran, dengan topik **komunikasi serat optik multimode graded-index untuk mengirim perintah ke drone**.

## Demonstrasi Webots

![Demonstrasi tiga drone di Webots](docs/webots_demo.gif)

Rekaman di atas diputar dua kali lebih cepat. Drone biru menerima perintah lewat laser 100 Mbit/s, drone merah lewat cahaya putih 100 Mbit/s, dan drone cokelat lewat cahaya putih 10 Mbit/s. Drone biru dan cokelat menjalankan urutan maju, kiri, mundur, kanan, maju, lalu tahan, sehingga jejaknya di lantai membentuk persegi 1,2 m. Drone merah tetap diam di tempat karena semua paketnya ditolak penerima.

![Tangkapan layar Webots di akhir demonstrasi](docs/webots_layar.png)

Tangkapan layar ini diambil otomatis oleh controller pada detik ke-36,4. Label di bagian atas layar menampilkan daya terima, pelebaran RMS, jumlah bit salah, dan status paket terakhir untuk setiap drone, sedangkan baris bawah menampilkan panjang serat dan waktu simulasi.

![Kamera yang terpasang di setiap drone](docs/webots_kamera_drone.gif)

Rekaman kamera yang terpasang di setiap drone, dari kiri ke kanan: drone laser 100 Mbit/s, drone cahaya putih 100 Mbit/s, dan drone cahaya putih 10 Mbit/s.

## Simulasi Komunikasi Serat Optik dan Gerak Drone

Program ini menyimulasikan ground station yang mengirim enam perintah gerak ke drone melalui serat optik multimode graded-index sepanjang 200 m. Kanal bekerja satu arah (simplex) sesuai skenario defensif, sehingga drone hanya menerima perintah dan tidak mengirim balik telemetri. Dua sumber cahaya dibandingkan pada laju 100 Mbit/s, yaitu laser dengan spektrum sempit di 550 nm dan cahaya putih dengan spektrum 400–700 nm. Daya yang sampai ke penerima untuk kedua sumber hampir sama, tetapi setiap panjang gelombang pada cahaya putih merambat dengan indeks grup yang berbeda, sehingga pulsanya melebar dan bit-bit yang berdekatan saling bertumpuk.

Bit yang terbaca di penerima lalu diperiksa per paket menggunakan CRC-8. Paket yang lolos dikirim ke Webots untuk menggeser target posisi drone, sedangkan paket yang rusak ditolak dan drone tetap menahan posisinya. Dengan begitu, hasil perhitungan optik bisa dilihat langsung sebagai gerak tiga drone, yaitu drone laser, drone cahaya putih 100 Mbit/s, dan drone cahaya putih 10 Mbit/s.

## Isi perhitungan

| Perhitungan | Keterangan |
| :--- | :--- |
| Indeks bias silika | persamaan Sellmeier tiga suku beserta indeks grup $n_g = n_1 - \lambda\,dn_1/d\lambda$ |
| Kopling sumber ke serat | apertur numerik, sudut penerimaan, dan efisiensi kopling terhadap sudut masuk cahaya |
| Lintasan sinar | persamaan sinar meridional pada profil indeks parabola untuk 32 sinar |
| Respons impuls kanal | waktu tiba tiap sinar dan tiap panjang gelombang (256 titik spektrum) yang disusun menjadi FIR |
| Pengiriman frame | 256 bit NRZ-OOK, konvolusi dengan respons kanal, anggaran daya, dan pembacaan bit di tengah slot |
| Protokol perintah | paket 24 bit berisi nomor urut, kode perintah, dan CRC-8 |
| Matriks pengujian | 10.1 laser dan cahaya putih; 10.2 panjang serat 50 m, 200 m, dan 1 km; 10.3 variasi daya TX, atenuasi, laju bit, panjang gelombang, dan sudut masuk |
| Grafik pengujian | pengaruh panjang serat terhadap daya RX, waktu rambat, dan pelebaran pulsa, serta pengaruh atenuasi terhadap daya RX |
| Pembanding profil | pelebaran modal step-index dan graded-index pada cahaya monokromatik 550 nm |
| Demonstrasi Webots | tiga drone quadrotor 1 kg yang bergerak berdasarkan paket yang lolos pemeriksaan |

## Diagram alir program

![Diagram alir program](docs/flowchart_program.png)

Diagram alir di atas digambar dengan simbol ISO 5807 dan dibagi menjadi dua kolom. Kolom A adalah simulasi kanal optik di Python, mulai dari memasukkan parameter serat, mengulang perhitungan untuk tiga kasus (laser 100 Mbit/s, cahaya putih 100 Mbit/s, dan cahaya putih 10 Mbit/s), sampai menyimpan `misi_webots.json`. Kolom B adalah kendali drone di Webots yang membaca berkas tersebut, lalu pada setiap langkah 8 ms membaca sensor, memeriksa paket yang sudah waktunya dieksekusi, dan menghitung kecepatan keempat motor sampai simulasi mencapai detik ke-36. Kedua kolom dihubungkan oleh konektor A, sehingga keluaran dari Python menjadi masukan bagi Webots.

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

Alur ketergantungan antarmodul berjalan berurutan: `protokol` → `kanal_optik` → `hasil_simulasi` dan `visualisasi` → `main.py`. Controller Webots hanya mengimpor `protokol`, sehingga pemeriksaan CRC di Webots memakai fungsi yang sama dengan penerima di Python. Folder `hasil` menyimpan data CSV, JSON, dan grafik PNG dari perhitungan serta demonstrasi Webots, sehingga notebook, `tests/uji_proyek.py`, dan dunia Webots bisa langsung dipakai setelah repositori diunduh tanpa perlu menghitung ulang. Isinya akan ditimpa dengan hasil baru setiap kali `main.py` atau Webots dijalankan. Program juga membuat berkas Excel `Hasil_Kelompok_3.xlsx`, salinan PDF setiap grafik, dan tangkapan layar Webots berukuran penuh di folder yang sama, tetapi ketiganya diabaikan oleh `.gitignore`. Tangkapan layar yang tampil di README adalah versi terkompresi di folder `docs`.

## Kebutuhan sistem

- Python 3.12 (program diuji menggunakan Python 3.12.5)
- NumPy 2.4.6, SciPy 1.17.1, pandas 3.0.3, Matplotlib 3.10.9, dan openpyxl 3.1.5, mengikuti daftar di `requirements.txt`
- Jupyter dengan ipykernel, hanya untuk membuka notebook
- Webots R2025a untuk demonstrasi drone
- Tidak membutuhkan GPU

Pasang dependensi dengan perintah berikut:

```bash
pip install -r requirements.txt
```

`main.py` mencari Webots dari variabel lingkungan `WEBOTS_HOME`, folder `C:\Program Files\Webots`, lalu daftar aplikasi terpasang di registry Windows. Jika Webots dipasang di lokasi lain dan belum ditemukan, isi `WEBOTS_HOME` dengan folder instalasinya.

## Cara menjalankan

Jalankan perintah berikut dari folder utama repositori:

```bash
python main.py --hitung
python main.py --webots
```

Perintah pertama menghitung semua matriks pengujian dan grafik, lalu menyimpannya ke folder `hasil`. Perintah kedua membuka dunia Webots secara realtime, dan jika `hasil/misi_webots.json` belum ada, `main.py` akan menjalankan perhitungan terlebih dahulu. Simulasi berhenti sendiri (pause) setelah demonstrasi selesai pada detik ke-36, lalu tombol Reset Simulation dapat dipakai untuk mengulangnya. Di Windows, kedua perintah ini juga bisa dijalankan dengan mengklik dua kali `Hitung_Ulang.bat` atau `Jalankan_Webots.bat`.

Untuk lebih detailnya, urutan kerja program dapat disimak pada tahapan berikut, yang juga digambarkan pada diagram alir di atas:

1. `protokol.py` menyusun frame 256 bit yang terdiri dari preambule 40 bit, enam paket perintah 24 bit (Maju, Kiri, Mundur, Kanan, Maju, Tahan), dan 72 bit acak dengan seed 3 sebagai pengisi.
2. `kanal_optik.py` membagi spektrum sumber menjadi 256 panjang gelombang, lalu menghitung efisiensi kopling setiap panjang gelombang berdasarkan sudut masuk cahaya.
3. Persamaan sinar diintegrasikan untuk 32 sinar dengan amplitudo berbeda, sehingga diperoleh waktu tiba setiap pasangan sinar dan panjang gelombang. Waktu tiba tersebut lalu disusun menjadi respons impuls FIR beserta gain kanal.
4. Frame dikonvolusikan dengan respons impuls, lalu daya terima dibandingkan dengan sensitivitas detektor. Setelah itu, sinyal dibaca di tengah setiap slot bit dan dibandingkan dengan ambang setengah daya bit 1.
5. Bit terima dipotong per paket, lalu setiap paket diperiksa CRC-8 dan nomor urutnya. Paket hanya dianggap diterima jika link tersambung, CRC cocok, kode perintahnya dikenal, dan nomor urutnya sesuai.
6. `hasil_simulasi.py` menjalankan semua matriks pengujian dan menyimpan tabel CSV, `Hasil_Kelompok_3.xlsx`, serta `misi_webots.json`, sedangkan `visualisasi.py` menyimpan grafik ke `hasil/grafik`.
7. Di Webots, `drone_optik.py` membaca `misi_webots.json` dan memeriksa ulang satu paket setiap 4 detik mulai detik ke-6. Paket yang lolos menggeser target drone sejauh 1,2 m, sedangkan paket yang ditolak membuat drone menahan posisinya. Posisi dan sikap drone juga dicatat setiap 0,1 detik ke `hasil/webots`.

Pemeriksaan ulang dapat dijalankan dengan perintah berikut:

```bash
python main.py --uji-webots
python tests/uji_proyek.py
```

`--uji-webots` menjalankan Webots dalam mode cepat dengan jendela diperkecil, lalu menutup Webots sendiri setelah demonstrasi selesai dan menimpa log di `hasil/webots`. Log tersebut dibaca oleh `tests/uji_proyek.py` dan oleh sel grafik gerak drone pada notebook. Karena log hasil demonstrasi sudah ikut tersimpan di repositori, kedua bagian itu tetap bisa dijalankan tanpa membuka Webots terlebih dahulu. Notebook perlu dibuka dari folder utama repositori karena sel inisiasinya memakai folder kerja untuk menemukan `src` dan `hasil`.

Dunia `webots/worlds/komunikasi_drone.wbt` juga bisa dibuka langsung dari Webots tanpa `main.py`. Controller akan membaca `hasil/misi_webots.json` dari folder utama repositori dan menjalankan perintah `python` yang ada di PATH sesuai `runtime.ini`.

## Teori singkat

Semua persamaan di bagian ini mengikuti kode pada `src/kanal_optik.py`, `src/protokol.py`, dan `webots/controllers/drone_optik/drone_optik.py`. Parameter acuannya adalah panjang serat $L = 200$ m, jari-jari inti $a = 25$ µm, beda indeks relatif $\Delta = 0{,}01$, daya kirim $P_{TX} = 0$ dBm, atenuasi $\alpha = 3$ dB/km, rugi tetap 1 dB, sensitivitas detektor −20 dBm, sudut masuk 2°, dan efisiensi kopling maksimum 0,8.

### 1. Indeks bias silika dan profil graded-index (`kanal_optik.py`)

Indeks bias inti dihitung dari persamaan Sellmeier silika lebur dengan $\lambda$ dalam µm:

$$n_1^2(\lambda) = 1 + \sum_{i=1}^{3} \frac{B_i\,\lambda^2}{\lambda^2 - \lambda_i^2}$$

dengan $B_i = (0{,}6961663;\ 0{,}4079426;\ 0{,}8974794)$ dan $\lambda_i = (0{,}0684043;\ 0{,}1162414;\ 9{,}896161)$ µm. Pulsa merambat dengan kecepatan grup, sehingga waktu tempuh dihitung memakai indeks grup:

$$n_g(\lambda) = n_1 - \lambda\frac{dn_1}{d\lambda}$$

Turunan $dn_1/d\lambda$ dihitung secara analitik dari persamaan Sellmeier. Indeks bias di dalam inti berubah secara parabola terhadap jari-jari:

$$n^2(r) = n_1^2\left[1 - 2\Delta\left(\frac{r}{a}\right)^2\right], \qquad r \le a$$

sehingga indeks selubung $n_2 = n_1\sqrt{1-2\Delta}$ dan apertur numerik $NA = n_1\sqrt{2\Delta}$.

### 2. Kopling cahaya ke serat (`kanal_optik.py`)

Sudut penerimaan serat adalah $\theta_a = \arcsin(NA)$. Cahaya yang masuk dengan sudut $\theta$ terkopel dengan efisiensi

$$\eta(\lambda) = \begin{cases} \eta_{\mathrm{maks}}\exp\left[-2\left(\dfrac{\theta}{\theta_a}\right)^2\right], & \theta < \theta_a \\ 0, & \theta \ge \theta_a \end{cases}$$

Pada sudut masuk 15°, nilai $\theta$ sudah melewati $\theta_a$ (sekitar 12°), sehingga tidak ada cahaya yang terkopel dan link langsung terputus.

### 3. Persamaan sinar dan waktu tiba (`kanal_optik.py`)

Sinar meridional ditelusuri dengan variabel tak berdimensi $\rho = r/a$ dan $s = z/a$. Dari persamaan sinar $\frac{d}{d\ell}\left(n\frac{d\mathbf{r}}{d\ell}\right) = \nabla n$, lintasan pada profil parabola memenuhi

$$\frac{d^2\rho}{ds^2} = -\frac{2\Delta\,\rho\,(1+\rho'^2)}{1-2\Delta\rho^2}$$

Waktu tempuh dihitung bersamaan melalui panjang lintasan optik ternormalisasi $\tau$:

$$\frac{d\tau}{ds} = \sqrt{1-2\Delta\rho^2}\,\sqrt{1+\rho'^2}, \qquad t = \frac{a\,n_g(\lambda)}{c}\,\tau\!\left(\frac{L}{a}\right)$$

Setiap sinar dimulai dari sumbu serat, $\rho(0) = 0$, dengan kemiringan awal

$$\rho'(0) = \sqrt{\frac{2\Delta u_k^2}{1-2\Delta u_k^2}}, \qquad u_k^2 = \frac{k-\tfrac{1}{2}}{N}, \quad k = 1, \dots, N$$

dengan $u_k$ adalah jari-jari titik balik sinar ke-$k$ dan $N = 32$. Integrasi dihentikan saat sinar kembali ke sumbu, sehingga diperoleh panjang dan waktu setengah siklus. Karena lintasannya berulang secara periodik, waktu sepanjang $L$ dihitung dari jumlah setengah siklus penuh ditambah sisa lintasan yang dibaca dari dense output. Untuk pembanding step-index, waktu tiba sinar dihitung langsung dari

$$t = \frac{L\,n_g}{c\sqrt{1-2\Delta u_k^2}}$$

### 4. Respons impuls dan pembacaan bit (`kanal_optik.py`)

Spektrum laser berbentuk Gaussian dengan pusat 550 nm dan $\sigma = 1$ nm (diambil sampai ±5σ), sedangkan spektrum cahaya putih rata pada 400–700 nm. Keduanya dibagi menjadi 256 titik dengan bobot daya $p_j$. Setiap pasangan panjang gelombang $j$ dan sinar $k$ lalu mendapat bobot

$$w_{jk} = \frac{p_j\,\eta_j}{N \sum_j p_j\,\eta_j}$$

Gain kanal, waktu tiba rata-rata, dan pelebaran RMS dihitung sebagai

$$G = \left(\sum_j p_j\,\eta_j\right) 10^{-(L_{\mathrm{tetap}} + \alpha L)/10}, \qquad \bar{t} = \sum_{j,k} w_{jk}\,t_{jk}, \qquad \sigma_t = \sqrt{\sum_{j,k} w_{jk}\,(t_{jk}-\bar{t})^2}$$

Respons impuls disusun pada langkah $\Delta t = T_b/128$. Waktu tiba $t_{jk}$ yang jatuh di antara sampel $m$ dan $m+1$ dibagi secara linear ke kedua sampel tersebut dengan fraksi $f$:

$$h[m] \leftarrow h[m] + G\,w_{jk}(1-f), \qquad h[m+1] \leftarrow h[m+1] + G\,w_{jk}\,f$$

sehingga jumlah seluruh $h$ tetap sama dengan $G$. Sinyal kirim NRZ-OOK $x[n] = P_{TX}\,b_{\lfloor n/128 \rfloor}$ kemudian dikonvolusikan dengan respons impuls:

$$y[n] = \sum_m x[n-m]\,h[m]$$

Daya terima dan syarat link tersambung adalah

$$P_{RX} = P_{TX} + 10\log_{10} G \quad (\mathrm{dBm}), \qquad P_{RX} \ge -20\ \mathrm{dBm}$$

Penerima membaca $y$ di tengah setiap slot bit, lalu memutuskan nilai bit dengan ambang setengah daya bit 1:

$$t_i = \bar{t} + \left(i + \tfrac{1}{2}\right)T_b, \qquad \hat{b}_i = \begin{cases} 1, & y(t_i) \ge \tfrac{1}{2}P_{TX}\,G \\ 0, & \text{lainnya} \end{cases}$$

Pada 100 Mbit/s, satu slot bit $T_b$ hanya 10 ns. Jika $\sigma_t$ sudah mendekati orde $T_b$, energi pulsa bit 1 tumpah ke slot sebelahnya sehingga nilai sampel bisa berada di sisi ambang yang salah.

### 5. Paket perintah dan CRC-8 (`protokol.py`)

Setiap paket berisi tiga byte, yaitu nomor urut, kode perintah, dan CRC-8 dari dua byte pertama.

| Bit | 1–8 | 9–16 | 17–24 |
| :--- | :---: | :---: | :---: |
| Isi | nomor urut | kode perintah | CRC-8 |

CRC-8 memakai polinomial $x^8 + x^2 + x + 1$ (0x07) dengan nilai awal 0. Kode perintahnya adalah 0 Tahan, 1 Maju, 2 Kiri, 3 Mundur, dan 4 Kanan. Paket dianggap diterima jika keempat syarat berikut terpenuhi:

$$P_{RX} \ge -20\ \mathrm{dBm} \ \land\ \text{CRC cocok} \ \land\ \text{kode dikenal} \ \land\ \text{nomor terima} = \text{nomor kirim}$$

### 6. Gerak drone di Webots (`drone_optik.py`)

Setiap drone adalah benda tegar 1 kg dengan empat propeler, dan dunia Webots berjalan dengan langkah 8 ms. Controller membaca GPS, IMU, dan gyro, lalu menghitung percepatan yang diinginkan dari galat posisi:

$$a_{x,y} = 1{,}4\,(x_{\mathrm{target}} - x) - 2{,}2\,\dot{x}, \qquad a_z = 6{,}0\,(z_{\mathrm{target}} - z) - 4{,}0\,\dot{z}$$

dengan $a_{x,y}$ dibatasi ±1,8 m/s² dan $a_z$ dibatasi −4 sampai 5 m/s². Percepatan horizontal diubah menjadi target roll dan pitch sebesar $a/g$ (dibatasi 0,22 rad), lalu torsi dihitung dari galat sikap dan laju gyro. Gaya angkat total

$$T = \frac{m\,(g + a_z)}{\cos\phi\,\cos\theta}$$

dibagi ke empat motor bersama torsi roll, pitch, dan yaw, dengan penyebut $\cos\phi\cos\theta$ dibatasi minimal 0,7. Kecepatan sudut tiap motor kemudian diperoleh dari $\omega_i = \sqrt{F_i / k_T}$ dengan $k_T = 10^{-5}$.

Target ketinggian 1,5 m dicapai secara bertahap saat lepas landas. Paket ke-$k$ ($k = 0, \dots, 5$) diperiksa pada $t = 6 + 4k$ detik, dan jika lolos, target bergeser 1,2 m sesuai kodenya (Maju ke +x, Kiri ke +y, Mundur ke −x, Kanan ke −y, Tahan tidak bergeser). Jeda 4 detik ini hanya mengatur tempo demonstrasi dan terpisah dari waktu rambat optik yang besarnya sekitar 0,99 µs.

### Pilihan metode numerik

| Komponen | Pendekatan | Modul |
| :--- | :--- | :--- |
| Indeks grup | turunan analitik persamaan Sellmeier | `kanal_optik.py` |
| Spektrum sumber | aturan titik tengah, 256 panjang gelombang | `kanal_optik.py` |
| Persamaan sinar | Runge–Kutta orde 8 Dormand–Prince (`solve_ivp`, DOP853), rtol $10^{-11}$, atol $10^{-13}$, langkah maksimum 0,5 | `kanal_optik.py` |
| Akhir setengah siklus | deteksi event saat $\rho$ melewati nol dari positif ke negatif | `kanal_optik.py` |
| Waktu sepanjang serat | periodisitas setengah siklus dan dense output | `kanal_optik.py` |
| Respons impuls | FIR dengan pembagian linear ke dua sampel, $\Delta t = T_b/128$ | `kanal_optik.py` |
| Konvolusi | FFT (`scipy.signal.fftconvolve`) | `kanal_optik.py` |
| Sampel bit | interpolasi linear (`numpy.interp`) di tengah slot | `kanal_optik.py` |
| Deteksi galat | CRC-8 polinomial 0x07 | `protokol.py` |
| Dinamika drone | mesin fisika Webots (ODE), langkah 8 ms | `drone_optik.py` |

## Pengujian dan validasi

`tests/uji_proyek.py` menjalankan tiga kelompok uji:

- **Protokol.** CRC-8 dari teks `123456789` harus bernilai 0xF4, dan setiap kesalahan satu bit pada keenam paket harus terdeteksi.
- **Kanal optik.** Uji numerik pada tabel di bawah harus lulus dan kasus Webots harus menghasilkan 6, 0, dan 6 paket diterima. Kenaikan daya TX 3 dB juga harus menaikkan daya terima tepat 3 dB tanpa mengubah bit terima, sudut masuk 15° harus memutus link, dan daya TX −30 dBm tidak boleh meloloskan paket apa pun.
- **Log Webots.** Setiap drone harus tercatat minimal 300 baris sampai detik ke-36, tetap di atas 1,3 m setelah detik ke-5, memiliki roll dan pitch di bawah 0,30 rad, dan berakhir kurang dari 2 cm dari targetnya. Drone cahaya putih 100 Mbit/s tidak boleh bergeser lebih dari 2 cm dari titik awal, sedangkan dua drone lainnya harus bergerak lebih dari 1,1 m pada sumbu x maupun y.

Uji numerik (`uji_numerik` di `kanal_optik.py`) membandingkan waktu sinar hasil integrasi dengan solusi eksak untuk profil parabola:

$$t = \frac{L\,n_g}{c\,q}\left[1 - \Delta u^2 + \Delta u^2\,\frac{\sin 2kL}{2kL}\right], \qquad q = \sqrt{1-2\Delta u^2}, \qquad k = \frac{\sqrt{2\Delta}}{a\,q}$$

| Uji | Galat relatif | Batas |
| :--- | :---: | :---: |
| Waktu sinar terhadap solusi eksak | $8{,}4 \times 10^{-16}$ | $10^{-8}$ |
| Konservasi gain FIR, laser / putih | $4{,}2 \times 10^{-16}$ / $2{,}1 \times 10^{-16}$ | $10^{-10}$ |
| Momen pertama FIR, laser / putih | $2{,}2 \times 10^{-16}$ / $2{,}2 \times 10^{-16}$ | $10^{-10}$ |
| Konvergensi $\sigma_t$ saat jumlah panjang gelombang, sinar, dan sampel digandakan, laser / putih | $1{,}7 \times 10^{-5}$ / $1{,}1 \times 10^{-5}$ | $10^{-3}$ |
| Perubahan keputusan bit saat grid digandakan | 0 bit | 0 bit |
| FFT terhadap konvolusi langsung | $5{,}6 \times 10^{-17}$ | $10^{-12}$ |

Cuplikan keluaran ketiga perintah:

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

Kasus demonstrasi pada serat graded-index 200 m:

| Besaran | Laser 100 Mbit/s | Cahaya putih 100 Mbit/s | Cahaya putih 10 Mbit/s |
| :--- | :---: | :---: | :---: |
| Spektrum | 550 nm ($\sigma$ = 1 nm) | 400–700 nm | 400–700 nm |
| Daya terima bit 1 (dBm) | −2,814 | −2,814 | −2,814 |
| Waktu rambat rata-rata (µs) | 0,989 | 0,991 | 0,991 |
| Pelebaran RMS $\sigma_t$ (ns) | 0,080 | 7,819 | 7,819 |
| Bit salah dari 256 bit | 0 | 49 | 0 |
| Paket diterima | 6 dari 6 | 0 dari 6 | 6 dari 6 |
| Posisi akhir drone di Webots (m) | (−2,8; 0; 1,5) | (0; 0; 1,5) | (5,2; 0; 1,5) |

Daya terima ketiga kasus hampir sama karena gain kanal hanya ditentukan oleh kopling dan redaman. Perbedaannya ada pada pelebaran pulsa, karena $\sigma_t$ cahaya putih sebesar 7,819 ns sudah hampir menyamai satu slot bit 10 ns pada 100 Mbit/s, sehingga 49 bit terbaca salah dan keenam paket gagal CRC. Drone cahaya putih 100 Mbit/s akhirnya hanya diam di titik awal. Ketika laju diturunkan ke 10 Mbit/s, satu slot bit menjadi 100 ns, sehingga pelebaran yang sama tidak lagi membuat bit salah dan drone kembali menjalankan keenam perintah.

Proses tersebut dapat dilihat pada panel kanal ketiga kasus di bawah. Setiap panel berisi lintasan beberapa sinar di dalam inti, distribusi waktu tiba beserta nilai RMS-nya, pulsa paket pertama setelah kompensasi delay terhadap ambang pembacaan, serta perbandingan bit kirim (TX) dan bit terima (RX) pada paket pertama.

**Laser 100 Mbit/s**

![Panel kanal laser 100 Mbit/s](hasil/grafik/02_laser.png)

**Cahaya putih 100 Mbit/s**

![Panel kanal cahaya putih 100 Mbit/s](hasil/grafik/03_putih.png)

**Cahaya putih 10 Mbit/s**

![Panel kanal cahaya putih 10 Mbit/s](hasil/grafik/04_putih_lambat.png)

Diagram mata merangkum hal yang sama dalam satu gambar. Pada laser, mata terbuka lebar di titik sampel 0,5 durasi bit. Pada cahaya putih 100 Mbit/s, sisa pulsa dari bit-bit sebelumnya masih ada ketika bit berikutnya dibaca, sehingga garis-garisnya menyebar di sekitar ambang dan mata tertutup. Ketika laju diturunkan ke 10 Mbit/s, pulsa sempat mencapai level penuh sebelum dibaca, sehingga mata kembali terbuka.

![Diagram mata ketiga kasus](hasil/grafik/05_Diagram_mata.png)

Variasi panjang serat (matriks 10.2):

| Panjang serat | Daya terima (dBm) | $\sigma_t$ laser (ns) | $\sigma_t$ putih (ns) | Bit salah laser / putih | Paket diterima laser / putih |
| :--- | :---: | :---: | :---: | :---: | :---: |
| 50 m | −2,364 | 0,020 | 1,955 | 0 / 0 | 6 / 6 |
| 200 m | −2,814 | 0,080 | 7,819 | 0 / 49 | 6 / 0 |
| 1 km | −5,214 | 0,399 | 39,094 | 0 / 86 | 6 / 1 |

Pelebaran pulsa bertambah sebanding dengan panjang serat. Pada 1 km, satu paket cahaya putih lolos pemeriksaan CRC tetapi kode perintahnya keliru, sehingga CRC-8 tidak bisa menjamin semua kesalahan terdeteksi ketika banyak bit rusak sekaligus.

Empat grafik pengujian di bawah dihitung dari sapuan panjang serat 0,05–1 km (20 titik) dan atenuasi 0–10 dB/km (21 titik). Daya terima turun lurus terhadap panjang serat sesuai atenuasi 3 dB/km, dan pada serat 200 m daya terima turun 0,2 dB setiap kenaikan atenuasi 1 dB/km, yaitu dari −2,21 dBm menjadi −4,21 dBm. Waktu rambat naik lurus sekitar 4,95 µs per km. Pada ketiga grafik tersebut, garis laser dan cahaya putih hampir berimpit, sehingga perbedaan kedua sumber hanya terlihat jelas pada grafik pelebaran pulsa. Pelebaran pulsa cahaya putih naik sampai 39 ns pada 1 km, sedangkan laser tetap di bawah 0,4 ns.

![Empat grafik pengujian](hasil/grafik/01_Pengujian.png)

Pada pembanding monokromatik 550 nm sepanjang 200 m, pelebaran modal RMS step-index sebesar 2,898 ns (selisih tiba 9,731 ns), sedangkan graded-index hanya 0,015 ns (selisih tiba 0,049 ns). Profil parabola memperkecil pelebaran modal sekitar 190 kali, tetapi cahaya putih tetap mengalami dispersi kromatik karena indeks grupnya berbeda untuk setiap panjang gelombang.

![Pembanding profil step-index dan graded-index](hasil/grafik/06_Acuan_profil.png)

Grafik gerak dari log Webots memperlihatkan akibat dari hasil pembacaan paket tersebut. Lintasan horizontal drone laser dan drone cahaya putih 10 Mbit/s berimpit membentuk persegi 1,2 m dan berakhir 1,2 m di depan titik awal, sedangkan drone cahaya putih 100 Mbit/s tetap di titik awal. Ketinggian ketiga drone naik ke 1,5 m dalam sekitar 5 detik pertama, lalu tetap stabil sampai simulasi selesai.

![Lintasan dan ketinggian drone dari log Webots](hasil/grafik/07_Gerak_Webots.png)

Model ini memakai serat lurus tanpa lekukan, spektrum cahaya putih yang rata, sinkronisasi clock ideal, dan detektor dengan respons datar tanpa derau. Panjang serat juga tetap dan tidak berubah mengikuti posisi drone, sehingga hasil paket hanya berlaku untuk frame 256 bit yang diuji.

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

Kode pada `main.py`, `src/`, `tests/`, `webots/`, dan notebook menggunakan lisensi MIT (rincian ada di berkas `LICENSE`).
