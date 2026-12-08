import json
import random
from pathlib import Path

import pygame

N = 20            # izgara boyutu (N x N)
HUCRE = 28        # bir hucrenin piksel boyu
UST = 70          # ustteki puan cubugu
GEN = N * HUCRE
YUK = GEN + UST
KAYIT = Path.home() / '.hamsi_avi.json'

DENIZ, IZGARA = (14, 74, 92), (18, 90, 110)
HAMSI, BAS, PLANKTON = (230, 241, 244), (255, 122, 89), (255, 209, 102)
YAZI, KOYU = (233, 243, 241), (11, 47, 58)

YONLER = {
    pygame.K_UP: (0, -1), pygame.K_w: (0, -1),
    pygame.K_DOWN: (0, 1), pygame.K_s: (0, 1),
    pygame.K_LEFT: (-1, 0), pygame.K_a: (-1, 0),
    pygame.K_RIGHT: (1, 0), pygame.K_d: (1, 0),
}


def rekor_oku():
    try:
        return int(json.loads(KAYIT.read_text())['rekor'])
    except (OSError, ValueError, KeyError):
        return 0


def rekor_yaz(deger):
    try:
        KAYIT.write_text(json.dumps({'rekor': deger}))
    except OSError:
        pass


def plankton_yeri(yilan):
    bos = [(x, y) for x in range(N) for y in range(N) if (x, y) not in yilan]
    return random.choice(bos) if bos else None


def yeni_oyun():
    yilan = [(10, 10), (9, 10), (8, 10)]
    return yilan, (1, 0), (1, 0), plankton_yeri(yilan), 0


def yazi_ortala(ekran, font, metin, y, renk=YAZI):
    img = font.render(metin, True, renk)
    ekran.blit(img, ((GEN - img.get_width()) // 2, y))


def ciz(ekran, f_kucuk, f_buyuk, yilan, yon, plankton, puan, rekor, durum):
    ekran.fill(KOYU)
    pygame.draw.rect(ekran, DENIZ, (0, UST, GEN, GEN))
    for i in range(1, N):
        pygame.draw.line(ekran, IZGARA, (i * HUCRE, UST), (i * HUCRE, YUK))
        pygame.draw.line(ekran, IZGARA, (0, UST + i * HUCRE), (GEN, UST + i * HUCRE))

    ekran.blit(f_kucuk.render(f'Puan: {puan}', True, YAZI), (15, 22))
    r = f_kucuk.render(f'En yuksek: {rekor}', True, YAZI)
    ekran.blit(r, (GEN - r.get_width() - 15, 22))

    if plankton:
        px, py = plankton
        pygame.draw.circle(ekran, PLANKTON,
                           (px * HUCRE + HUCRE // 2, UST + py * HUCRE + HUCRE // 2),
                           int(HUCRE * .3))

    for i, (x, y) in enumerate(yilan):
        merkez = (x * HUCRE + HUCRE // 2, UST + y * HUCRE + HUCRE // 2)
        yaricap = int(HUCRE * (.46 if i == 0 else .38))
        pygame.draw.circle(ekran, BAS if i == 0 else HAMSI, merkez, yaricap)
        if i == 0:
            dx, dy = yon
            for yan in (-1, 1):
                gx = merkez[0] + dx * 5 + (yan * 5 if dy else 0)
                gy = merkez[1] + dy * 5 + (yan * 5 if dx else 0)
                pygame.draw.circle(ekran, KOYU, (gx, gy), 3)

    if durum != 'oyun':
        golge = pygame.Surface((GEN, GEN), pygame.SRCALPHA)
        golge.fill((7, 30, 38, 190))
        ekran.blit(golge, (0, UST))
        if durum == 'basla':
            yazi_ortala(ekran, f_buyuk, 'Hamsi Avi', UST + 200)
            yazi_ortala(ekran, f_kucuk, 'Planktonlari ye, duvara carpma', UST + 270)
            yazi_ortala(ekran, f_kucuk, 'Baslamak icin BOSLUK', UST + 310, PLANKTON)
        elif durum == 'dur':
            yazi_ortala(ekran, f_buyuk, 'Duraklatildi', UST + 230)
        else:
            yazi_ortala(ekran, f_buyuk, 'Oyun bitti', UST + 200)
            yazi_ortala(ekran, f_kucuk, f'Puanin: {puan}', UST + 270)
            yazi_ortala(ekran, f_kucuk, 'Tekrar icin BOSLUK', UST + 310, PLANKTON)
    pygame.display.flip()


def main():
    pygame.init()
    ekran = pygame.display.set_mode((GEN, YUK))
    pygame.display.set_caption('Hamsi Avi')
    saat = pygame.time.Clock()
    f_kucuk = pygame.font.SysFont('arial', 22)
    f_buyuk = pygame.font.SysFont('arial', 44, bold=True)

    yilan, yon, sonraki, plankton, puan = yeni_oyun()
    rekor = rekor_oku()
    durum = 'basla'          # basla | oyun | dur | bitti
    sayac = 0

    calisiyor = True
    while calisiyor:
        gecen = saat.tick(60)
        for olay in pygame.event.get():
            if olay.type == pygame.QUIT:
                calisiyor = False
            elif olay.type == pygame.KEYDOWN:
                if olay.key in (pygame.K_ESCAPE, pygame.K_q):
                    calisiyor = False
                elif olay.key == pygame.K_SPACE:
                    if durum in ('basla', 'bitti'):
                        yilan, yon, sonraki, plankton, puan = yeni_oyun()
                        durum, sayac = 'oyun', 0
                    elif durum == 'oyun':
                        durum = 'dur'
                    elif durum == 'dur':
                        durum = 'oyun'
                elif olay.key in YONLER and durum == 'oyun':
                    v = YONLER[olay.key]
                    if (v[0], v[1]) != (-yon[0], -yon[1]):
                        sonraki = v

        if durum == 'oyun':
            sayac += gecen
            if sayac >= max(60, 150 - puan * 4):
                sayac = 0
                yon = sonraki
                bas = (yilan[0][0] + yon[0], yilan[0][1] + yon[1])
                if (not 0 <= bas[0] < N or not 0 <= bas[1] < N
                        or bas in yilan[:-1]):
                    durum = 'bitti'
                    if puan > rekor:
                        rekor = puan
                        rekor_yaz(rekor)
                else:
                    yilan.insert(0, bas)
                    if bas == plankton:
                        puan += 1
                        plankton = plankton_yeri(yilan)
                        if plankton is None:     # tahta doldu, kazandin
                            durum = 'bitti'
                            if puan > rekor:
                                rekor = puan
                                rekor_yaz(rekor)
                    else:
                        yilan.pop()

        ciz(ekran, f_kucuk, f_buyuk, yilan, yon, plankton, puan, rekor, durum)

    pygame.quit()


if __name__ == '__main__':
    main()