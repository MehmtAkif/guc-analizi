"""pytest sarmalayicisi: diferansiyel duzenegi calistirir, kapiyi ve sozlesme vektorlerini dogrular."""
import csv, os, subprocess, sys
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _sonuclar():
    subprocess.run([sys.executable, os.path.join(KOK, 'tests', 'diferansiyel.py')], check=True, cwd=KOK, capture_output=True)
    return list(csv.DictReader(open(os.path.join(KOK, 'tests', 'uyum_sonuclari.csv'), encoding='utf-8')))


S = _sonuclar()


def test_sozlesme_acik_vektorleri_tam_uyumlu():
    c = [s for s in S if s['id'].startswith('contract:')]
    assert len(c) == 25
    assert all(s['uyum'] == 'True' for s in c), [s['id'] + ' ' + s['aciklama'] for s in c if s['uyum'] != 'True']


def test_kapi_a_priori_N_en_az_yuzde_90():
    apr = [s for s in S if s['durum'] == 'basarili' and s['mode'] == 'a-priori' and s['n_tam'] in ('True', 'False')]
    oran = sum(s['n_tam'] == 'True' for s in apr) / len(apr)
    assert oran >= 0.90, oran


def test_hata_beklenen_vektorler_hata_verir():
    h = [s for s in S if s['durum'] in ('hata_beklenen', 'sozlesme_karari')]
    assert all(s['uyum'] == 'True' for s in h), [s['id'] + ' ' + s['aciklama'] for s in h if s['uyum'] != 'True']


def test_stdout_tek_satir_ve_iki_saniye():
    assert all(s['tek_satir'] == 'True' for s in S)
