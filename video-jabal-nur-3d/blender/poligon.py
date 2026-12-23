"""Ujian titik dalam poligon (kiraan lintasan)."""


def dalam(P, x, y):
    n, d, j = len(P), False, len(P) - 1
    for i in range(n):
        if (P[i][1] > y) != (P[j][1] > y) and x < (P[j][0] - P[i][0]) * (y - P[i][1]) / (P[j][1] - P[i][1]) + P[i][0]:
            d = not d
        j = i
    return d
