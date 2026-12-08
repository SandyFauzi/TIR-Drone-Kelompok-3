from pathlib import Path

import numpy as np
import pandas as pd
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from kanal_optik import (
    acuan_profil, ekspor_misi, kasus_webots, matriks_jarak, matriks_parameter,
    matriks_sumber, sapuan, uji_numerik,
)


def hitung_semua(o, n, t):
    data = {
        "10.1 Sumber": matriks_sumber(o, n, t),
        "10.2 Jarak": matriks_jarak(o, n, t),
        "Angka variasi": matriks_parameter(o, n, t),
        "Grafik jarak": sapuan(o, n, t, "panjang_km", np.linspace(0.05, 1.0, 20)),
        "Grafik atenuasi": sapuan(o, n, t, "atenuasi_db_km", np.linspace(0, 10, 21)),
        "Acuan profil": acuan_profil(o, n, t),
        "Uji numerik": uji_numerik(o, n, t),
    }
    kasus = kasus_webots(o, n, t)
    data["Webots"] = pd.DataFrame([
        {"Kasus": key, **paket} for key, hasil in kasus.items() for paket in hasil["paket"]
    ])
    return data, kasus


def tulis_tabel(buku, nama, data):
    sheet = buku.create_sheet(nama)
    sheet.sheet_view.showGridLines = True
    sheet.sheet_view.zoomScale = 85
    sheet.freeze_panes = "B3"
    hitam = Side(style="thin", color="000000")
    for kolom, label in enumerate(data.columns, 1):
        cell = sheet.cell(2, kolom, str(label))
        cell.font = Font(name="Arial", size=11, bold=True, color="000000")
        cell.fill = PatternFill("solid", fgColor="FFFFFF")
        cell.alignment = Alignment(wrap_text=True, vertical="center")
        cell.border = Border(bottom=hitam)
        width = 23 if len(str(label)) > 13 else 18
        sheet.column_dimensions[get_column_letter(kolom)].width = width
    sheet.row_dimensions[2].height = 42
    for row, values in enumerate(data.itertuples(index=False, name=None), 3):
        for col, value in enumerate(values, 1):
            if isinstance(value, np.generic):
                value = value.item()
            if isinstance(value, float) and not np.isfinite(value):
                value = None
            cell = sheet.cell(row, col, value)
            cell.font = Font(name="Arial", size=11, color="000000")
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            if isinstance(value, float):
                cell.number_format = "0" if data.columns[col-1] in ("Salah bit", "Jumlah bit", "Paket diterima", "Perintah benar", "Jumlah paket") else "0.000"
        sheet.row_dimensions[row].height = 32
    sheet.auto_filter.ref = f"A2:{get_column_letter(len(data.columns))}{len(data)+2}"
    return sheet


def ekspor_excel(path, data, o, n, t):
    path = Path(path)
    catatan = {}
    if path.exists():
        lama = load_workbook(path)
        if "10.3 Parameter" in lama:
            sheet = lama["10.3 Parameter"]
            catatan = {sheet.cell(r, 1).value: (sheet.cell(r, 4).value, sheet.cell(r, 5).value) for r in range(3, 8)}
        lama.close()
    buku = Workbook()
    buku.remove(buku.active)
    for nama in ("10.1 Sumber", "10.2 Jarak"):
        tulis_tabel(buku, nama, data[nama])
    baris = []
    for label, subset in data["Angka variasi"].groupby("Parameter", sort=False):
        awal = subset.loc[subset["Keadaan"] == "Awal"].iloc[0]
        variasi = subset.loc[subset["Keadaan"] == "Variasi"].iloc[0]
        pengamatan, penjelasan = catatan.get(label, (None, None))
        baris.append({"Parameter": label, "Nilai awal": f'{awal["Nilai"]:g} {awal["Satuan"]}',
                      "Nilai variasi": f'{variasi["Nilai"]:g} {variasi["Satuan"]}',
                      "Hasil pengamatan": pengamatan, "Penjelasan fisis": penjelasan})
    sheet = tulis_tabel(buku, "10.3 Parameter", pd.DataFrame(baris))
    sheet.column_dimensions["D"].width = 57
    sheet.column_dimensions["E"].width = 60
    for row in range(3, 8):
        sheet.row_dimensions[row].height = 92
    for nama, tabel in data.items():
        if nama not in ("10.1 Sumber", "10.2 Jarak"):
            tulis_tabel(buku, nama, tabel)
    parameter = pd.DataFrame([
        {"Bagian": bagian, "Parameter": key, "Nilai": value}
        for bagian, pengaturan in [("Optik", o), ("Numerik", n), ("Transmisi", t)]
        for key, value in pengaturan.items()
    ])
    tulis_tabel(buku, "Parameter", parameter)
    checks = buku["Uji numerik"]
    for row in checks.iter_rows(min_row=3, min_col=2, max_col=3):
        for cell in row:
            cell.number_format = "0.000E+00"
    path.parent.mkdir(parents=True, exist_ok=True)
    buku.save(path)
    return path


def simpan_hasil(folder, data, kasus, o, n, t):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    for nama, tabel in data.items():
        tabel.to_csv(folder/(nama.replace(" ", "_")+".csv"), index=False, encoding="utf-8-sig")
    ekspor_excel(folder/"Hasil_Kelompok_3.xlsx", data, o, n, t)
    ekspor_misi(folder/"misi_webots.json", kasus)
    return folder
