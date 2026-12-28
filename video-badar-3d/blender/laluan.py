"""Set laluan: peta 3D Madinah - Badar - Laut Merah. 1 unit = 1 km; ketinggian ditegaskan TEGAS kali supaya gunung kelihatan dari udara."""
import os
import numpy as np
import bahan as bh
from asas import grid, mesh
from badar import muat

TEGAS = 1.8


def build():
    bh.build_laluan(os.environ['BADAR_OLAH'])
    f = muat('laluan')
    grid('peta', f['gx'] / 1000.0, f['gy'] / 1000.0, f['z'] / 1000.0 * TEGAS, 'peta')
    V = [(-1500, -900, -.02), (-150, -900, -.02), (-150, 900, -.02), (-1500, 900, -.02), (-150, -900, -.02), (900, -900, -.02), (900, -121, -.02), (-150, -121, -.02)]
    mesh('lautan', V, [0, 1, 2, 3, 4, 5, 6, 7], [0, 4], 'lautan')       # laut di barat dan selatan peta
