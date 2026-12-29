"""Set laluan: peta 3D Makkah - Madinah - Laut Merah. 1 unit = 1 km, asalan Masjid Nabawi; ketinggian ditegaskan TEGAS kali supaya gunung kelihatan dari udara."""
import os
import bahan as bh
from asas import grid, mesh
from badar import muat

TEGAS = 2.2


def build():
    bh.build_laluan(os.environ['BADAR_OLAH'])
    f = muat('laluan')
    grid('peta', f['gx'] / 1000.0, f['gy'] / 1000.0, f['z'] / 1000.0 * TEGAS, 'peta')
    x0, y0, x1, y1 = f['tepi_ekst'] / 1000.0
    V = [(-1600, -1300, -.03), (1400, -1300, -.03), (1400, 1500, -.03), (-1600, 1500, -.03)]
    mesh('lautan', V, [0, 1, 2, 3], [0], 'lautan')            # laut di bawah seluruh peta
    utara = [(x0 + .5, -6.0), (-236, 69), (-316, 199), (-388, 324), (-470, 470), (-470, 1500), (1400, 1500), (1400, -1300), (420, -1300), (300, -900), (150, -640), (float(x0 + 288), float(y0) + .5)]      # pesisir Yanbu - Umluj - al-Wajh - Duba, dan al-Lith di selatan (anggaran)
    V = [(a, b, -.012) for a, b in utara][::-1]
    mesh('daratan', V, list(range(len(V))), [0], 'daratan')
