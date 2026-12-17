"""G*Power 3.1.9.7 GUI kahin surucusu (Win32 mesajlari ile).
Yalnizca G*Power'in ekranda gosterdigi degerleri okur; binary'ye dokunmaz."""
import ctypes, ctypes.wintypes as W, time, subprocess, os

u32 = ctypes.WinDLL('user32', use_last_error=True)
gdi = ctypes.WinDLL('gdi32')
WM_SETTEXT, WM_GETTEXT, WM_GETTEXTLENGTH, WM_COMMAND, WM_CLOSE = 0x000C, 0x000D, 0x000E, 0x0111, 0x0010
BM_CLICK = 0x00F5
CB_GETCOUNT, CB_GETLBTEXT, CB_GETLBTEXTLEN, CB_SETCURSEL, CB_GETCURSEL = 0x0146, 0x0148, 0x0149, 0x014E, 0x0147
CBN_SELCHANGE = 1
EnumProc = ctypes.WINFUNCTYPE(W.BOOL, W.HWND, W.LPARAM)
u32.SendMessageW.argtypes = [W.HWND, W.UINT, W.WPARAM, W.LPARAM]
u32.SendMessageW.restype = W.LPARAM
u32.PostMessageW.argtypes = [W.HWND, W.UINT, W.WPARAM, W.LPARAM]
u32.SendMessageTimeoutW.argtypes = [W.HWND, W.UINT, W.WPARAM, W.LPARAM, W.UINT, W.UINT, ctypes.POINTER(ctypes.c_size_t)]

EXE = r"C:\Users\akif_\tools\GPower_3.1.9.7\GPowerNT.exe"

def cls(h):
    b = ctypes.create_unicode_buffer(256); u32.GetClassNameW(h, b, 256); return b.value

def text(h):
    n = ctypes.c_size_t()
    u32.SendMessageTimeoutW(h, WM_GETTEXTLENGTH, 0, 0, 2, 2000, ctypes.byref(n))
    b = ctypes.create_unicode_buffer(n.value + 2)
    u32.SendMessageTimeoutW(h, WM_GETTEXT, n.value + 2, ctypes.addressof(b), 2, 2000, ctypes.byref(ctypes.c_size_t()))
    return b.value

def rect(h):
    r = W.RECT(); u32.GetWindowRect(h, ctypes.byref(r)); return (r.left, r.top, r.right, r.bottom)

def children(h):
    out = []
    def cb(c, _):
        out.append(c); return True
    u32.EnumChildWindows(h, EnumProc(cb), 0)
    return out

def top_windows(pid):
    out = []
    def cb(h, _):
        p = W.DWORD(); u32.GetWindowThreadProcessId(h, ctypes.byref(p))
        if p.value == pid and u32.IsWindowVisible(h): out.append(h)
        return True
    u32.EnumWindows(EnumProc(cb), 0)
    return out

class GPower:
    def __init__(self):
        self.proc = subprocess.Popen([EXE])
        for _ in range(100):
            time.sleep(0.2)
            ws = [h for h in top_windows(self.proc.pid) if text(h).startswith('G*Power')]
            if ws: self.main = ws[0]; break
        else: raise RuntimeError('G*Power penceresi bulunamadi')
        time.sleep(1.0)

    def close(self):
        self.proc.kill()

    def ctrls(self):
        res = []
        for c in children(self.main):
            if not u32.IsWindowVisible(c): continue
            res.append(dict(h=c, cls=cls(c), text=text(c), rect=rect(c), id=u32.GetDlgCtrlID(c)))
        return res

    def combos(self):
        cs = [c for c in self.ctrls() if c['cls'] == 'ComboBox']
        return sorted(cs, key=lambda c: (c['rect'][1], c['rect'][0]))

    def combo_items(self, h):
        n = u32.SendMessageW(h, CB_GETCOUNT, 0, 0); items = []
        for i in range(n):
            L = u32.SendMessageW(h, CB_GETLBTEXTLEN, i, 0)
            b = ctypes.create_unicode_buffer(L + 2); u32.SendMessageW(h, CB_GETLBTEXT, i, ctypes.addressof(b)); items.append(b.value)
        return items

    def select(self, h, prefix):
        items = self.combo_items(h)
        idx = next((i for i, s in enumerate(items) if s.startswith(prefix)), None)
        if idx is None: raise KeyError(f'{prefix!r} yok: {items}')
        u32.SendMessageW(h, CB_SETCURSEL, idx, 0)
        parent = u32.GetParent(h); cid = u32.GetDlgCtrlID(h)
        u32.SendMessageW(parent, WM_COMMAND, (CBN_SELCHANGE << 16) | (cid & 0xFFFF), h)
        time.sleep(0.4)

    def setup(self, family, test, mode_prefix):
        cs = self.combos()  # [family, test] on first row, [mode] second row
        fam, tst = cs[0], cs[1]
        self.select(fam['h'], family)
        cs = self.combos(); self.select(cs[1]['h'], test)
        cs = self.combos(); self.select(cs[2]['h'], mode_prefix)

    def fields(self):
        """Etiket -> (edit/combo hwnd) eslemesi; giris ve cikis gruplari ayri."""
        cs = self.ctrls()
        statics = [c for c in cs if c['cls'] == 'Static' and c['text'].strip()]
        edits = [c for c in cs if c['cls'] in ('Edit', 'ComboBox')]
        inp, out = {}, {}
        for s in statics:
            sy = s['rect'][1]
            cands = [e for e in edits if abs(e['rect'][1] - sy) <= 3 and e['rect'][0] > s['rect'][0] and e['rect'][0] - s['rect'][2] < 40]
            if not cands: continue
            e = min(cands, key=lambda e: e['rect'][0])
            ox = next((c['rect'][0] for c in cs if c['cls'] == 'Button' and c['text'].startswith('Output Parameters')), None)
            (out if ox is not None and s['rect'][0] > ox else inp)[s['text'].strip()] = e
        return inp, out

    def set_input(self, label_prefix, value, exact=False):
        inp, _ = self.fields()
        key = next(k for k in inp if (k == label_prefix if exact else k.startswith(label_prefix)))
        e = inp[key]
        if e['cls'] == 'ComboBox': self.select(e['h'], str(value))
        else:
            b = ctypes.create_unicode_buffer(str(value)); u32.SendMessageW(e['h'], WM_SETTEXT, 0, ctypes.addressof(b))

    def dialogs(self):
        return [h for h in top_windows(self.proc.pid) if h != self.main and cls(h) == '#32770']

    def calculate(self, timeout=20):
        _, out = self.fields()
        for v in out.values():  # eski sonucu temizle (salt-okunur edit'e WM_SETTEXT calisir)
            b = ctypes.create_unicode_buffer('~'); u32.SendMessageW(v['h'], WM_SETTEXT, 0, ctypes.addressof(b))
        btn = next(c for c in self.ctrls() if c['cls'] == 'Button' and c['text'] == 'Calculate')
        u32.PostMessageW(btn['h'], BM_CLICK, 0, 0)
        self._msgs = []
        t0 = time.time()
        while time.time() - t0 < timeout:
            time.sleep(0.15)
            ds = self.dialogs()
            if ds:
                time.sleep(0.2)
                for d in self.dialogs():
                    m = ' '.join(t for t in (text(c) for c in children(d)) if t and t not in ('OK', 'Tamam')).strip()
                    if m and m not in self._msgs: self._msgs.append(m)
                self.dismiss()
                continue
            vals = {k: text(v['h']) for k, v in self.fields()[1].items()}
            if vals and all(x != '~' for x in vals.values()):
                time.sleep(0.1)
                return {k: text(v['h']) for k, v in self.fields()[1].items()}, self._msgs
            if self._msgs and time.time() - t0 > 2.5:
                break  # hata penceresi kapandi, sonuc gelmedi
        vals = {k: text(v['h']) for k, v in self.fields()[1].items()}
        return vals, self._msgs + ([] if self._msgs else ['TIMEOUT'])

    def dismiss(self):
        for d in self.dialogs():
            ok = [c for c in children(d) if cls(c) == 'Button']
            if ok: u32.SendMessageW(ok[0], BM_CLICK, 0, 0)
            else: u32.PostMessageW(d, WM_CLOSE, 0, 0)
        time.sleep(0.2)

    def screenshot(self, path):
        from PIL import Image
        l, t, r, b = rect(self.main); w, h = r - l, b - t
        hdc = u32.GetWindowDC(self.main); mdc = gdi.CreateCompatibleDC(hdc)
        bmp = gdi.CreateCompatibleBitmap(hdc, w, h); gdi.SelectObject(mdc, bmp)
        u32.PrintWindow(self.main, mdc, 2)
        class BIH(ctypes.Structure):
            _fields_ = [('biSize', W.DWORD), ('biWidth', W.LONG), ('biHeight', W.LONG), ('biPlanes', W.WORD), ('biBitCount', W.WORD), ('biCompression', W.DWORD), ('biSizeImage', W.DWORD), ('biXPelsPerMeter', W.LONG), ('biYPelsPerMeter', W.LONG), ('biClrUsed', W.DWORD), ('biClrImportant', W.DWORD)]
        bi = BIH(ctypes.sizeof(BIH), w, -h, 1, 32, 0, 0, 0, 0, 0, 0)
        buf = ctypes.create_string_buffer(w * h * 4)
        gdi.GetDIBits(mdc, bmp, 0, h, buf, ctypes.byref(bi), 0)
        Image.frombuffer('RGBA', (w, h), buf, 'raw', 'BGRA', 0, 1).convert('RGB').save(path)
        gdi.DeleteObject(bmp); gdi.DeleteDC(mdc); u32.ReleaseDC(self.main, hdc)
