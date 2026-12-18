"""60 saniyelik CLI demo videosu: docs/demo.mp4

Komutlar GERCEKTEN calistirilir; cikti ve cikis kodu yakalanir ve terminal goruntusu olarak cizilir (yazilan komut
animasyonu + cikti). Hicbir cikti elle yazilmaz. Gerekenler: .venv (pip install -e .), ffmpeg, Pillow, ag (ajan adimi).
Kullanim: python tools/demo_video.py                          -> docs/demo.mp4 (1280x720)
          python tools/demo_video.py --olcek 1.5 --cikti x.mp4 -> 1920x1080 (YouTube), ayni duzen 1.5 kat"""
import json, os, shutil, subprocess, sys, tempfile, textwrap

from PIL import Image, ImageDraw, ImageFont

for _akis in (sys.stdout, sys.stderr):  # Windows cp1254 konsolunda "→" gibi karakterler cokmesin
    if hasattr(_akis, 'reconfigure'):
        _akis.reconfigure(encoding='utf-8')

KOK = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
BIN = os.path.join(KOK, '.venv', 'Scripts')
OLCEK = float(sys.argv[sys.argv.index('--olcek') + 1]) if '--olcek' in sys.argv else 1.0
HEDEF = sys.argv[sys.argv.index('--cikti') + 1] if '--cikti' in sys.argv else os.path.join(KOK, 'docs', 'demo.mp4')
W, H, FPS = round(1280 * OLCEK), round(720 * OLCEK), 10
FONT = ImageFont.truetype('C:/Windows/Fonts/consola.ttf', round(19 * OLCEK))
FONT_B = ImageFont.truetype('C:/Windows/Fonts/consolab.ttf', round(19 * OLCEK))
O = lambda v: round(v * OLCEK)  # 1280x720 duzenindeki piksel degerlerini olcekle
SATIR, SUTUN = 25, 108
BG, FG, PROMPT, DIM, OK, ERR, BASLIK = (24, 26, 33), (220, 223, 228), (110, 190, 255), (140, 146, 160), (120, 210, 140), (240, 120, 110), (255, 205, 110)

ADIMLAR = [
    ('Sürüm ve sözleşme', ['gpower-clone', '--version'], 4),
    ('K3 a-priori (sözleşme açık vektörü): N grup sayısının katına yuvarlanır',
     ['gpower-clone', '--test', 'anova-oneway', '--mode', 'a-priori', '--f', '0.25', '--alpha', '0.05', '--power', '0.95', '--groups', '5'], 5),
    ('N grup sayısının katı değil: G*Power gibi hesap + uyarı',
     ['gpower-clone', '--test', 'anova-oneway', '--mode', 'post-hoc', '--f', '0.25', '--alpha', '0.05', '--n_total', '101', '--groups', '5'], 5),
    ('Eşit olmayan oran r=7: n1 yarım-yukarı, n2 = ceil(N - n1) → güç hedefin altında',
     ['gpower-clone', '--test', 't2-indep', '--mode', 'a-priori', '--tails', '2', '--d', '1', '--alpha', '0.05', '--power', '0.8', '--ratio', '7'], 5),
    ('Geçersiz girdi: tek satır JSON hata, çıkış kodu 2',
     ['gpower-clone', '--test', 'anova-oneway', '--mode', 'a-priori', '--f', '0.25', '--alpha', '0.05', '--groups', '3'], 5),
    ('AI ajanı (MCP aracı power_analysis üzerinden; hesap motordan gelir)',
     ['gpower-clone-ajan', 'Üç fizyoterapi protokolünü karşılaştıracağız. f = 0.25, α = 0.05, güç %80. Toplam kaç hasta gerekir?'], 9),
    ('Diferansiyel test: G*Power 3.1.9.7 kâhinine karşı', ['python', 'tests/diferansiyel.py'], 7),
]


def calistir(argv):
    exe = argv[0]
    if exe == 'python':
        cmd = [os.path.join(BIN, 'python.exe')] + argv[1:]
    else:
        cmd = [os.path.join(BIN, exe + '.exe')] + argv[1:]
    env = dict(os.environ, PYTHONIOENCODING='utf-8')
    p = subprocess.run(cmd, cwd=KOK, capture_output=True, env=env)
    out = p.stdout.decode('utf-8', 'replace').strip()
    if exe == 'python':  # diferansiyel: yalnizca ozet tablo
        out = '\n'.join(l for l in out.splitlines() if l.startswith('| ') and ('kapı' in l or 'tam uyum' in l or 'K3' in l
                        or 'Hata beklenen' in l or 'Sözleşme kararı' in l or 'tek satır' in l))
    return out, p.returncode


def kab(a):
    return ' '.join(f'"{x}"' if ' ' in x else x for x in a)


def sar(metin):
    L = []
    for par in metin.splitlines() or ['']:
        L += textwrap.wrap(par, SUTUN, break_long_words=True, replace_whitespace=False) or ['']
    return L


def ciz(satirlar):
    im = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, O(30)], fill=(40, 43, 54))
    d.text((O(14), O(5)), 'gpower-clone — 60 sn CLI demosu (YZM301 Ödev 5, G*Power davranışının temiz oda yeniden yazımı)', font=FONT, fill=DIM)
    y = O(44)
    for renk, kalin, s in satirlar[-SATIR:]:
        d.text((O(18), y), s, font=FONT_B if kalin else FONT, fill=renk); y += O(26)
    return im


def main():
    tmp = tempfile.mkdtemp(prefix='demo_')
    kareler = []; ekran = []
    for baslik, argv, bekle in ADIMLAR:
        out, rc = calistir(argv)
        print(baslik, rc, out[:120].replace('\n', ' '), flush=True)
        ekran.append((BASLIK, True, '# ' + baslik))
        komut = '$ ' + kab(argv)
        parca = sar(komut)
        yazilan = ''
        for i in range(0, len(komut) + 1, 4):  # ~40 karakter/sn
            yazilan = komut[:i]
            kareler.append(ciz(ekran + [(PROMPT, False, s) for s in sar(yazilan)]))
        ekran += [(PROMPT, False, s) for s in parca]
        renk = ERR if rc else FG
        ekran += [(renk, False, s) for s in sar(out)] + [(OK if rc == 0 else ERR, False, f'(çıkış kodu {rc})'), (FG, False, '')]
        kareler += [ciz(ekran)] * (bekle * FPS)
    for i, im in enumerate(kareler):
        im.save(os.path.join(tmp, f'{i:05d}.png'))
    hedef = HEDEF
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', os.path.join(tmp, '%05d.png'),
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '28' if OLCEK == 1.0 else '18', '-movflags', '+faststart',
                    hedef], check=True)
    shutil.rmtree(tmp)
    print(hedef, f'{len(kareler) / FPS:.1f} s', os.path.getsize(hedef) // 1024, 'KB')


if __name__ == '__main__':
    main()
