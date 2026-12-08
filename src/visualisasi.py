from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np
import pandas as pd

from kanal_optik import integrasi_keluarga_sinar

WARNA = {"Laser": "#174ea6", "Putih": "#a22b26", "Putih 10 Mbit/s": "#875100"}


def gaya_plot():
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 10,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.labelcolor": "#171717", "text.color": "#171717",
        "xtick.color": "#171717", "ytick.color": "#171717",
        "figure.facecolor": "white", "axes.facecolor": "white",
        "savefig.facecolor": "white", "axes.titleweight": "bold",
        "grid.alpha": 0.18, "grid.color": "#171717",
    })


def simpan_figur(fig, folder, nama):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    fig.savefig(folder/(nama+".png"), dpi=180, bbox_inches="tight")
    fig.savefig(folder/(nama+".pdf"), bbox_inches="tight")


def grafik_pengujian(data):
    gaya_plot()
    fig, axes = plt.subplots(2, 2, figsize=(12, 8), layout="constrained")
    pengaturan = [
        ("Grafik jarak", "Panjang (km)", "P RX bit 1 (dBm)", "Daya terima terhadap panjang"),
        ("Grafik jarak", "Panjang (km)", "Waktu rambat (us)", "Waktu rambat terhadap panjang"),
        ("Grafik jarak", "Panjang (km)", "Delta T RMS (ns)", "Pelebaran pulsa terhadap panjang"),
        ("Grafik atenuasi", "Atenuasi (dB/km)", "P RX bit 1 (dBm)", "Daya terima terhadap atenuasi"),
    ]
    for ax, (nama, x, y, judul) in zip(axes.flat, pengaturan):
        for sumber, subset in data[nama].groupby("Sumber", sort=False):
            ax.plot(subset[x], subset[y], color=WARNA[sumber], label=sumber,
                    linestyle="-" if sumber == "Laser" else "--", linewidth=2)
        ax.set(title=judul, xlabel=x, ylabel=y)
        ax.grid(True)
        ax.legend(frameon=False)
    fig.suptitle("Pengujian serat multimode graded-index", fontsize=16, fontweight="bold")
    return fig


def lintasan_lokal(o, n):
    _, solusi = integrasi_keluarga_sinar(o["delta"], n["jumlah_sinar"], n["rtol_ode"], n["langkah_maks_ode"])
    a = o["radius_core_um"]*1e-6
    panjang = 6*solusi[-1].t_events[0][0]*a
    z = np.linspace(0, panjang, 1600)
    hasil = []
    for index in [2, 9, 19, 29]:
        index = min(index, len(solusi)-1)
        sol = solusi[index]
        half = sol.t_events[0][0]
        jumlah = np.floor((z/a)/half)
        sisa = z/a-jumlah*half
        rho = sol.sol(sisa)[0]*(-1.)**jumlah
        hasil.append(rho*a*1e6)
    return z*1e3, hasil


def panel_kanal(hasil, judul):
    gaya_plot()
    o, n, r, frame = [hasil[key] for key in ("optik", "numerik", "respons", "frame")]
    sumber = r["sumber"]
    warna = WARNA[sumber]
    fig, axes = plt.subplots(2, 2, figsize=(13, 8), layout="constrained")
    ax = axes[0, 0]
    z, lintasan = lintasan_lokal(o, n)
    for kurva, style in zip(lintasan, ["-", "--", "-.", ":"]):
        ax.plot(z, kurva, color=warna, linewidth=1.5, linestyle=style)
    ax.axhline(o["radius_core_um"], color="black", linewidth=1)
    ax.axhline(-o["radius_core_um"], color="black", linewidth=1)
    ax.set(title="Lintasan pada segmen lokal graded-index", xlabel="z lokal (mm)", ylabel="Posisi radial (um)")
    ax.set_ylim(-1.12*o["radius_core_um"], 1.12*o["radius_core_um"])

    ax = axes[0, 1]
    ax.hist((r["delay_s"]-r["rata_s"])*1e9, bins=64, weights=r["bobot"], color=warna, alpha=0.85)
    ax.set(title=f'Distribusi waktu tiba. RMS {r["sigma_s"]*1e9:.3f} ns',
           xlabel="Waktu terhadap rata-rata (ns)", ylabel="Fraksi daya per bin")

    ax = axes[1, 0]
    awal, akhir = 40, 64
    tb = frame["tb"]
    waktu_tx = np.arange(len(frame["x"]))*frame["dt"]
    waktu_rx = frame["asal_s"]+np.arange(len(frame["y"]))*frame["dt"]-r["rata_s"]
    cw = 1e-3*10**(o["daya_tx_dbm"]/10)*r["gain"]
    idx_tx = (waktu_tx >= awal*tb) & (waktu_tx <= akhir*tb)
    idx_rx = (waktu_rx >= awal*tb) & (waktu_rx <= akhir*tb)
    ax.plot(waktu_tx[idx_tx]*1e9, frame["x"][idx_tx]/(cw/r["gain"]), color="#171717", linestyle="--", label="TX", linewidth=1.1)
    ax.plot(waktu_rx[idx_rx]*1e9, frame["y"][idx_rx]/cw, color=warna, label="RX", linewidth=1.8)
    ax.axhline(0.5, color="#171717", linestyle=":", linewidth=1.0, label="Ambang")
    ax.scatter((frame["sampel_s"][awal:akhir]-r["rata_s"])*1e9,
               frame["sampel_w"][awal:akhir]/cw, color=warna, marker="o", s=13, zorder=4)
    ax.set(title="Pulsa paket pertama setelah kompensasi delay", xlabel="Waktu pada frame (ns)", ylabel="Daya ternormalisasi", ylim=(-0.1, 1.15))
    ax.legend(frameon=False, ncol=3, fontsize=9)

    ax = axes[1, 1]
    bit_tx, bit_rx = frame["bit_tx"][awal:akhir], frame["bit_rx"][awal:akhir]
    nilai = np.array([bit_tx, bit_rx])
    ax.imshow(nilai, cmap="Greys", vmin=0, vmax=1, aspect="auto", interpolation="nearest")
    for row in range(2):
        for col in range(24):
            ax.text(col, row, str(nilai[row, col]), ha="center", va="center",
                    color="white" if nilai[row, col] else "black", fontsize=9)
    for col in np.flatnonzero(bit_tx != bit_rx):
        ax.add_patch(Rectangle((col-0.48, 0.52), 0.96, 0.96, fill=False, edgecolor="#a22b26", linewidth=2))
        ax.text(col, 1.76, "x", color="#a22b26", ha="center", fontsize=10)
    ax.set_yticks([0, 1], ["TX", "RX"])
    ax.set_xticks(np.arange(0, 24, 4), np.arange(1, 25, 4))
    ax.set(title=f'Paket pertama. {hasil["paket"][0]["salah_bit"]} salah bit', xlabel="Bit dalam paket", ylim=(2.05, -0.55))
    ax.spines[["left", "bottom"]].set_visible(False)
    fig.suptitle(judul, fontsize=16, fontweight="bold")
    return fig


def diagram_mata(kasus):
    gaya_plot()
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.5), layout="constrained", sharey=True)
    for ax, (key, hasil) in zip(axes, kasus.items()):
        r, frame, o = [hasil[k] for k in ("respons", "frame", "optik")]
        warna = ["#174ea6", "#a22b26", "#875100"][list(kasus).index(key)]
        tb, dt = frame["tb"], frame["dt"]
        cw = 1e-3*10**(o["daya_tx_dbm"]/10)*r["gain"]
        phase = np.linspace(0, 2, hasil["numerik"]["sampel_per_bit"]*2+1)
        for bit in range(8, len(frame["bit_tx"])-8):
            pos = (r["rata_s"]+(bit+phase)*tb-frame["asal_s"])/dt
            y = np.interp(pos, np.arange(len(frame["y"])), frame["y"])/cw
            ax.plot(phase, y, color=warna, alpha=0.08, linewidth=0.8, rasterized=True)
        ax.axhline(0.5, color="black", linestyle=":", linewidth=1)
        ax.axvline(0.5, color="black", linestyle="--", linewidth=1)
        judul = "Laser" if key == "laser" else "Cahaya putih"
        ax.set(title=f'{judul} {hasil["transmisi"]["bitrate_mbps"]:g} Mbit/s', xlabel="Waktu / durasi bit", xlim=(0, 2), ylim=(-0.08, 1.08))
    axes[0].set_ylabel("Daya ternormalisasi")
    fig.suptitle("Diagram mata pada penerima ideal", fontsize=16, fontweight="bold")
    return fig


def grafik_acuan(data, kasus):
    gaya_plot()
    o = kasus["laser"]["optik"]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5), layout="constrained")
    rho = np.linspace(-1.25, 1.25, 501)
    graded = np.sqrt(1-2*o["delta"]*np.minimum(rho*rho, 1))
    step = np.where(np.abs(rho) <= 1, 1., np.sqrt(1-2*o["delta"]))
    axes[0].plot(rho, step, "--", color="#171717", label="Step-index", linewidth=2)
    axes[0].plot(rho, graded, color=WARNA["Laser"], label="Graded-index", linewidth=2)
    axes[0].set(title="Profil indeks dengan NA yang sama", xlabel="Posisi radial / radius inti", ylabel="n(r) / n inti")
    axes[0].legend(frameon=False)
    table = data["Acuan profil"]
    values = table["Delta T modal RMS (ns)"].to_numpy()
    bars = axes[1].bar(["Step-index", "Graded-index"], values, color=["#404040", WARNA["Laser"]], width=0.5)
    axes[1].bar_label(bars, labels=[f"{v:.4f} ns" for v in values], padding=5)
    axes[1].set(title=f'Dispersi modal pada {o["laser_pusat_nm"]:g} nm dan {o["panjang_km"]*1000:g} m',
                ylabel="Lebar RMS waktu tiba (ns)", ylim=(0, values.max()*1.2))
    fig.suptitle("Acuan untuk pengaruh profil indeks", fontsize=16, fontweight="bold")
    return fig


def grafik_gerak(folder):
    gaya_plot()
    folder = Path(folder)
    fig, axes = plt.subplots(1, 2, figsize=(12, 5), layout="constrained")
    for key, nama, warna, style, base in [
        ("laser", "Laser 100 Mbit/s", "#174ea6", "-", -4),
        ("putih", "Putih 100 Mbit/s", "#a22b26", "--", 0),
        ("putih_lambat", "Putih 10 Mbit/s", "#875100", ":", 4),
    ]:
        data = pd.read_csv(folder/(key+"_gerak.csv"))
        axes[0].plot(data["x_m"]-base, data["y_m"], color=warna, linestyle=style, linewidth=2, label=nama)
        axes[0].scatter(data["x_m"].iloc[-1]-base, data["y_m"].iloc[-1], marker="x", color=warna, s=45)
        axes[1].plot(data["t_s"], data["z_m"], color=warna, linestyle=style, linewidth=2, label=nama)
    axes[0].set(title="Lintasan horizontal dari log Webots", xlabel="x terhadap titik awal (m)", ylabel="y (m)")
    axes[0].set_aspect("equal", adjustable="datalim")
    axes[1].set(title="Ketinggian hasil dinamika drone", xlabel="Waktu Webots (s)", ylabel="z (m)")
    for ax in axes:
        ax.grid(True)
        ax.legend(frameon=False, fontsize=9)
    return fig


def simpan_grafik(folder, data, kasus):
    fig = grafik_pengujian(data)
    simpan_figur(fig, folder, "01_Pengujian")
    plt.close(fig)
    for nomor, (key, hasil) in enumerate(kasus.items(), 2):
        judul = f'{hasil["ringkasan"]["Sumber"]} {hasil["transmisi"]["bitrate_mbps"]:g} Mbit/s'
        fig = panel_kanal(hasil, judul)
        simpan_figur(fig, folder, f"0{nomor}_{key}")
        plt.close(fig)
    for nama, fig in [("05_Diagram_mata", diagram_mata(kasus)), ("06_Acuan_profil", grafik_acuan(data, kasus))]:
        simpan_figur(fig, folder, nama)
        plt.close(fig)
    webots = Path(folder).parent/"webots"
    if all((webots/(key+"_gerak.csv")).is_file() for key in kasus):
        fig = grafik_gerak(webots)
        simpan_figur(fig, folder, "07_Gerak_Webots")
        plt.close(fig)
