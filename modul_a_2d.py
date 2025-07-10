import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
import math

# Struktur data untuk menyimpan objek
class Objek2D:
    def __init__(self, tipe, koordinat, warna=(1.0, 1.0, 1.0), ketebalan=1.0):
        self.tipe = tipe  # 'titik', 'garis', 'persegi', 'ellipse'
        self.koordinat = koordinat
        self.warna = warna
        self.ketebalan = ketebalan
        self.transformasi = {'translasi': [0, 0], 'rotasi': 0, 'scaling': [1, 1]}

# Variabel global
objek_list = []
mode_gambar = 'titik'  # 'titik', 'garis', 'persegi', 'ellipse'
warna_aktif = (1.0, 1.0, 1.0)  # Putih
titik_sementara = None
window_aktif = None  # (x1, y1, x2, y2)
objek_terpilih = None

# Tambahan variabel global untuk mode window
mode_window = 'normal'  # 'normal', 'move', 'resize'
window_drag_offset = [0, 0]
window_resize_corner = None

# Tambahan variabel global untuk drag window dengan klik area dalam window
window_dragging = False
window_drag_offset_xy = [0, 0]

# Ukuran tetap untuk setiap objek
UKURAN_TITIK = 3.0
UKURAN_GARIS = 2.0
UKURAN_PERSEGI = 2.0
UKURAN_ELLIPSE = 2.0

# Ukuran default untuk objek
PANJANG_GARIS = 100.0
UKURAN_PERSEGI_SISI = 80.0
UKURAN_ELLIPSE_RADIUS = 50.0

# Konstanta untuk Cohen-Sutherland clipping
INSIDE = 0
LEFT = 1
RIGHT = 2
BOTTOM = 4
TOP = 8

def compute_code(x, y, xmin, ymin, xmax, ymax):
    code = INSIDE
    if x < xmin:
        code |= LEFT
    elif x > xmax:
        code |= RIGHT
    if y < ymin:
        code |= BOTTOM
    elif y > ymax:
        code |= TOP
    return code

def cohen_sutherland_clip(x1, y1, x2, y2, xmin, ymin, xmax, ymax):
    code1 = compute_code(x1, y1, xmin, ymin, xmax, ymax)
    code2 = compute_code(x2, y2, xmin, ymin, xmax, ymax)
    
    while True:
        if not (code1 | code2):
            return x1, y1, x2, y2
        elif code1 & code2:
            return None
        else:
            code_out = code1 if code1 else code2
            if code_out & TOP:
                x = x1 + (x2 - x1) * (ymax - y1) / (y2 - y1)
                y = ymax
            elif code_out & BOTTOM:
                x = x1 + (x2 - x1) * (ymin - y1) / (y2 - y1)
                y = ymin
            elif code_out & RIGHT:
                y = y1 + (y2 - y1) * (xmax - x1) / (x2 - x1)
                x = xmax
            elif code_out & LEFT:
                y = y1 + (y2 - y1) * (xmin - x1) / (x2 - x1)
                x = xmin
            
            if code_out == code1:
                x1, y1 = x, y
                code1 = compute_code(x1, y1, xmin, ymin, xmax, ymax)
            else:
                x2, y2 = x, y
                code2 = compute_code(x2, y2, xmin, ymin, xmax, ymax)

def cek_objeck_dalam_window(objek):
    if window_aktif is None:
        return True
    
    x1, y1, x2, y2 = window_aktif
    xmin, ymin = min(x1, x2), min(y1, y2)
    xmax, ymax = max(x1, x2), max(y1, y2)
    
    if objek.tipe == 'titik':
        x, y = objek.koordinat
        return xmin <= x <= xmax and ymin <= y <= ymax
    elif objek.tipe == 'garis':
        x1_line, y1_line, x2_line, y2_line = objek.koordinat
        return cohen_sutherland_clip(x1_line, y1_line, x2_line, y2_line, xmin, ymin, xmax, ymax) is not None
    elif objek.tipe == 'persegi':
        x1_rect, y1_rect, x2_rect, y2_rect = objek.koordinat
        return not (x2_rect < xmin or x1_rect > xmax or y2_rect < ymin or y1_rect > ymax)
    elif objek.tipe == 'ellipse':
        cx, cy, rx, ry = objek.koordinat
        return cx - rx >= xmin and cx + rx <= xmax and cy - ry >= ymin and cy + ry <= ymax
    
    return True

def gambar_titik(x, y):
    glPointSize(UKURAN_TITIK)
    glBegin(GL_POINTS)
    glVertex2f(x, y)
    glEnd()

def gambar_garis(x1, y1, x2, y2, ketebalan=None):
    if ketebalan is not None:
        glLineWidth(ketebalan)
    else:
        glLineWidth(UKURAN_GARIS)
    glBegin(GL_LINES)
    glVertex2f(x1, y1)
    glVertex2f(x2, y2)
    glEnd()

def gambar_persegi(x1, y1, x2, y2, ketebalan=None):
    if ketebalan is not None:
        glLineWidth(ketebalan)
    else:
        glLineWidth(UKURAN_PERSEGI)
    glBegin(GL_LINE_LOOP)
    glVertex2f(x1, y1)
    glVertex2f(x2, y1)
    glVertex2f(x2, y2)
    glVertex2f(x1, y2)
    glEnd()

def gambar_ellipse(x, y, rx, ry, ketebalan=None):
    if ketebalan is not None:
        glLineWidth(ketebalan)
    else:
        glLineWidth(UKURAN_ELLIPSE)
    glBegin(GL_LINE_LOOP)
    for i in range(360):
        angle = math.radians(i)
        glVertex2f(x + rx * math.cos(angle), y + ry * math.sin(angle))
    glEnd()

def gambar_window():
    if window_aktif:
        x1, y1, x2, y2 = window_aktif
        glColor3f(1.0, 1.0, 0.0)  # Kuning untuk window
        glLineWidth(2.0)
        glBegin(GL_LINE_LOOP)
        glVertex2f(x1, y1)
        glVertex2f(x2, y1)
        glVertex2f(x2, y2)
        glVertex2f(x1, y2)
        glEnd()

def hitung_center_objek(objek):
    """Hitung titik pusat objek untuk rotasi"""
    if objek.tipe == 'titik':
        return objek.koordinat[0], objek.koordinat[1]
    elif objek.tipe == 'garis':
        x1, y1, x2, y2 = objek.koordinat
        return (x1 + x2) / 2, (y1 + y2) / 2
    elif objek.tipe == 'persegi':
        x1, y1, x2, y2 = objek.koordinat
        return (x1 + x2) / 2, (y1 + y2) / 2
    elif objek.tipe == 'ellipse':
        cx, cy, rx, ry = objek.koordinat
        return cx, cy
    return 0, 0

def gambar_persegi_clipped(x1, y1, x2, y2, xmin, ymin, xmax, ymax, ketebalan=None):
    # Gambar persegi dengan clipping per sisi
    sisi = [
        (x1, y1, x2, y1),  # atas
        (x2, y1, x2, y2),  # kanan
        (x2, y2, x1, y2),  # bawah
        (x1, y2, x1, y1)   # kiri
    ]
    for s in sisi:
        clipped = cohen_sutherland_clip(*s, xmin, ymin, xmax, ymax)
        if clipped:
            gambar_garis(*clipped, ketebalan=ketebalan)

def gambar_ellipse_clipped(cx, cy, rx, ry, xmin, ymin, xmax, ymax, ketebalan=None):
    if ketebalan is not None:
        glLineWidth(ketebalan)
    else:
        glLineWidth(UKURAN_ELLIPSE)
    glBegin(GL_LINE_STRIP)
    for i in range(361):
        angle = math.radians(i)
        x = cx + rx * math.cos(angle)
        y = cy + ry * math.sin(angle)
        if xmin <= x <= xmax and ymin <= y <= ymax:
            glVertex2f(x, y)
        else:
            glEnd()
            glBegin(GL_LINE_STRIP)
    glEnd()

def gambar_semua_objek():
    for i, objek in enumerate(objek_list):
        # Cek apakah objek terkena window (baik sepenuhnya di dalam atau terpotong)
        terkena_window = False
        if window_aktif:
            if objek.tipe == 'titik':
                x, y = objek.koordinat
                x1, y1, x2, y2 = window_aktif
                xmin, ymin = min(x1, x2), min(y1, y2)
                xmax, ymax = max(x1, x2), max(y1, y2)
                terkena_window = xmin <= x <= xmax and ymin <= y <= ymax
            elif objek.tipe == 'garis':
                x1, y1, x2, y2 = window_aktif
                xmin, ymin = min(x1, x2), min(y1, y2)
                xmax, ymax = max(x1, x2), max(y1, y2)
                terkena_window = cohen_sutherland_clip(*objek.koordinat, xmin, ymin, xmax, ymax) is not None
            elif objek.tipe == 'persegi':
                x1_rect, y1_rect, x2_rect, y2_rect = objek.koordinat
                x1, y1, x2, y2 = window_aktif
                xmin, ymin = min(x1, x2), min(y1, y2)
                xmax, ymax = max(x1, x2), max(y1, y2)
                terkena_window = not (x2_rect < xmin or x1_rect > xmax or y2_rect < ymin or y1_rect > ymax)
            elif objek.tipe == 'ellipse':
                cx, cy, rx, ry = objek.koordinat
                x1, y1, x2, y2 = window_aktif
                xmin, ymin = min(x1, x2), min(y1, y2)
                xmax, ymax = max(x1, x2), max(y1, y2)
                terkena_window = not (cx + rx < xmin or cx - rx > xmax or cy + ry < ymin or cy - ry > ymax)
        # Default warna biru jika terkena window
        if terkena_window:
            glColor3f(0.0, 0.0, 1.0)
        else:
            glColor3f(*objek.warna)
        center_x, center_y = hitung_center_objek(objek)
        glPushMatrix()
        glTranslatef(center_x, center_y, 0)
        glRotatef(objek.transformasi['rotasi'], 0, 0, 1)
        glScalef(objek.transformasi['scaling'][0], objek.transformasi['scaling'][1], 1)
        glTranslatef(-center_x + objek.transformasi['translasi'][0], -center_y + objek.transformasi['translasi'][1], 0)
        if objek.tipe == 'garis':
            if window_aktif:
                x1, y1, x2, y2 = window_aktif
                xmin, ymin = min(x1, x2), min(y1, y2)
                xmax, ymax = max(x1, x2), max(y1, y2)
                clipped = cohen_sutherland_clip(*objek.koordinat, xmin, ymin, xmax, ymax)
                if clipped:
                    gambar_garis(*clipped, ketebalan=objek.ketebalan)
            else:
                gambar_garis(*objek.koordinat, ketebalan=objek.ketebalan)
        elif objek.tipe == 'persegi':
            if window_aktif:
                x1, y1, x2, y2 = objek.koordinat
                wx1, wy1, wx2, wy2 = window_aktif
                xmin, ymin = min(wx1, wx2), min(wy1, wy2)
                xmax, ymax = max(wx1, wx2), max(wy1, wy2)
                gambar_persegi_clipped(x1, y1, x2, y2, xmin, ymin, xmax, ymax, ketebalan=objek.ketebalan if hasattr(objek, 'ketebalan') else None)
            else:
                gambar_persegi(*objek.koordinat, ketebalan=objek.ketebalan if hasattr(objek, 'ketebalan') else None)
        elif objek.tipe == 'ellipse':
            if window_aktif:
                cx, cy, rx, ry = objek.koordinat
                wx1, wy1, wx2, wy2 = window_aktif
                xmin, ymin = min(wx1, wx2), min(wy1, wy2)
                xmax, ymax = max(wx1, wx2), max(wy1, wy2)
                gambar_ellipse_clipped(cx, cy, rx, ry, xmin, ymin, xmax, ymax, ketebalan=objek.ketebalan if hasattr(objek, 'ketebalan') else None)
            else:
                gambar_ellipse(*objek.koordinat, ketebalan=objek.ketebalan if hasattr(objek, 'ketebalan') else None)
        elif objek.tipe == 'titik':
            gambar_titik(*objek.koordinat)
        glPopMatrix()
    gambar_window()

def pilih_objek_terdekat(x, y):
    min_dist = float('inf')
    idx_terdekat = None
    for idx, obj in enumerate(objek_list):
        cx, cy = hitung_center_objek(obj)
        dist = (cx - x) ** 2 + (cy - y) ** 2
        if dist < min_dist and dist < 900:  # radius klik 30px
            min_dist = dist
            idx_terdekat = idx
    return idx_terdekat

# Tambahan fungsi untuk cek apakah mouse di sudut window (untuk resize)
def mouse_di_sudut_window(x, y):
    if not window_aktif:
        return None
    x1, y1, x2, y2 = window_aktif
    sudut = 10  # radius deteksi sudut
    sudut2 = [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]
    for idx, (sx, sy) in enumerate(sudut2):
        if abs(x - sx) < sudut and abs(y - sy) < sudut:
            return idx
    return None

# Update handle_mouse_click dan event handler
# (tambahkan drag window dan resize window)
def handle_mouse_click(pos):
    global titik_sementara, window_aktif, objek_terpilih, mode_window, window_drag_offset, window_resize_corner, window_dragging, window_drag_offset_xy
    x, y = pos[0], 600 - pos[1]
    # Drag window dengan klik area dalam window (mode normal)
    if mode_window == 'normal' and window_aktif:
        x1, y1, x2, y2 = window_aktif
        xmin, ymin = min(x1, x2), min(y1, y2)
        xmax, ymax = max(x1, x2), max(y1, y2)
        if xmin <= x <= xmax and ymin <= y <= ymax:
            window_dragging = True
            window_drag_offset_xy = [x - x1, y - y1, x - x2, y - y2]
            return
    if mode_window == 'move' and window_aktif:
        x1, y1, x2, y2 = window_aktif
        window_drag_offset = [x - x1, y - y1, x - x2, y - y2]
        return
    elif mode_window == 'resize' and window_aktif:
        idx = mouse_di_sudut_window(x, y)
        if idx is not None:
            window_resize_corner = idx
        return
    idx = pilih_objek_terdekat(x, y)
    if idx is not None:
        objek_terpilih = idx
        return
    if mode_gambar == 'titik':
        objek_list.append(Objek2D('titik', (x, y), (1.0, 1.0, 1.0)))
    elif mode_gambar == 'garis':
        x2 = x + PANJANG_GARIS
        objek_list.append(Objek2D('garis', (x, y, x2, y), (1.0, 1.0, 1.0)))
    elif mode_gambar == 'persegi':
        x2 = x + UKURAN_PERSEGI_SISI
        y2 = y + UKURAN_PERSEGI_SISI
        objek_list.append(Objek2D('persegi', (x, y, x2, y2), (1.0, 1.0, 1.0)))
    elif mode_gambar == 'ellipse':
        objek_list.append(Objek2D('ellipse', (x, y, UKURAN_ELLIPSE_RADIUS, UKURAN_ELLIPSE_RADIUS), (1.0, 1.0, 1.0)))
    elif mode_gambar == 'window':
        if titik_sementara is None:
            titik_sementara = (x, y)
        else:
            window_aktif = (titik_sementara[0], titik_sementara[1], x, y)
            titik_sementara = None

# Tambahkan event handler untuk drag window dan resize window
def handle_mouse_motion(pos, rel, buttons):
    global window_aktif, mode_window, window_drag_offset, window_resize_corner, window_dragging, window_drag_offset_xy
    x, y = pos[0], 600 - pos[1]
    if window_dragging and window_aktif and buttons[0]:
        dx, dy, dx2, dy2 = window_drag_offset_xy
        x2, y2 = x - dx2, y - dy2
        x1, y1 = x - dx, y - dy
        window_aktif = (x1, y1, x2, y2)
        return
    if mode_window == 'move' and window_aktif and buttons[0]:
        dx, dy, dx2, dy2 = window_drag_offset
        x2, y2 = x - dx2, y - dy2
        x1, y1 = x - dx, y - dy
        window_aktif = (x1, y1, x2, y2)
    elif mode_window == 'resize' and window_aktif and window_resize_corner is not None and buttons[0]:
        x1, y1, x2, y2 = window_aktif
        sudut = [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]
        sudut[window_resize_corner] = (x, y)
        window_aktif = (sudut[0][0], sudut[0][1], sudut[2][0], sudut[2][1])

def terapkan_transformasi():
    global objek_terpilih
    
    if objek_terpilih is not None and objek_terpilih < len(objek_list):
        objek = objek_list[objek_terpilih]
        keys = pygame.key.get_pressed()
        
        # Translasi dengan arrow keys
        if keys[K_LEFT]:
            objek.transformasi['translasi'][0] -= 5
        if keys[K_RIGHT]:
            objek.transformasi['translasi'][0] += 5
        if keys[K_DOWN]:
            objek.transformasi['translasi'][1] -= 5
        if keys[K_UP]:
            objek.transformasi['translasi'][1] += 5
        
        # Rotasi dengan Q dan E (bukan R dan L)
        if keys[K_e]:
            objek.transformasi['rotasi'] += 5
        if keys[K_q]:
            objek.transformasi['rotasi'] -= 5
        
        # Scaling dengan S dan D
        if keys[K_s]:
            objek.transformasi['scaling'][0] *= 0.95
            objek.transformasi['scaling'][1] *= 0.95
        if keys[K_d]:
            objek.transformasi['scaling'][0] *= 1.05
            objek.transformasi['scaling'][1] *= 1.05

# Inisialisasi pygame dan OpenGL
def main():
    global mode_gambar, warna_aktif, objek_terpilih, window_aktif, mode_window, window_drag_offset, window_resize_corner, window_dragging
    pygame.init()
    screen = pygame.display.set_mode((800, 600), DOUBLEBUF | OPENGL)
    pygame.display.set_caption('Modul A - Grafika 2D Interaktif')
    gluOrtho2D(0, 800, 0, 600)
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == QUIT:
                running = False
            elif event.type == MOUSEBUTTONDOWN:
                handle_mouse_click(event.pos)
            elif event.type == MOUSEBUTTONUP:
                window_drag_offset = [0, 0]
                window_resize_corner = None
                window_dragging = False
            elif event.type == MOUSEMOTION:
                handle_mouse_motion(event.pos, event.rel, event.buttons)
            elif event.type == KEYDOWN:
                # Shortcut keyboard untuk mode gambar
                if event.key == K_1:
                    mode_gambar = 'titik'
                elif event.key == K_2:
                    mode_gambar = 'garis'
                elif event.key == K_3:
                    mode_gambar = 'persegi'
                elif event.key == K_4:
                    mode_gambar = 'ellipse'
                elif event.key == K_5:
                    mode_gambar = 'window'
                # Mode window: move/resize
                elif event.key == K_m:
                    mode_window = 'move'
                elif event.key == K_r:
                    mode_window = 'resize'
                elif event.key == K_n:
                    mode_window = 'normal'
                # Shortcut untuk warna pada objek terpilih atau semua objek dalam window
                elif event.key == K_g:
                    if window_aktif:
                        x1, y1, x2, y2 = window_aktif
                        xmin, ymin = min(x1, x2), min(y1, y2)
                        xmax, ymax = max(x1, x2), max(y1, y2)
                        for obj in objek_list:
                            cx, cy = hitung_center_objek(obj)
                            if xmin <= cx <= xmax and ymin <= cy <= ymax:
                                obj.warna = (0.0, 1.0, 0.0)  # Hijau
                    elif objek_terpilih is not None and objek_terpilih < len(objek_list):
                        objek_list[objek_terpilih].warna = (0.0, 1.0, 0.0)  # Hijau
                elif event.key == K_b:
                    if window_aktif:
                        x1, y1, x2, y2 = window_aktif
                        xmin, ymin = min(x1, x2), min(y1, y2)
                        xmax, ymax = max(x1, x2), max(y1, y2)
                        for obj in objek_list:
                            cx, cy = hitung_center_objek(obj)
                            if xmin <= cx <= xmax and ymin <= cy <= ymax:
                                obj.warna = (0.0, 0.0, 1.0)  # Biru
                    elif objek_terpilih is not None and objek_terpilih < len(objek_list):
                        objek_list[objek_terpilih].warna = (0.0, 0.0, 1.0)  # Biru
                elif event.key == K_t:
                    if window_aktif:
                        x1, y1, x2, y2 = window_aktif
                        xmin, ymin = min(x1, x2), min(y1, y2)
                        xmax, ymax = max(x1, x2), max(y1, y2)
                        for obj in objek_list:
                            cx, cy = hitung_center_objek(obj)
                            if xmin <= cx <= xmax and ymin <= cy <= ymax:
                                obj.warna = (1.0, 0.0, 0.0)  # Merah (T = merah)
                    elif objek_terpilih is not None and objek_terpilih < len(objek_list):
                        objek_list[objek_terpilih].warna = (1.0, 0.0, 0.0)  # Merah (T = merah)
                # Reset transformasi
                elif event.key == K_SPACE:
                    if objek_terpilih is not None and objek_terpilih < len(objek_list):
                        objek_list[objek_terpilih].transformasi = {'translasi': [0, 0], 'rotasi': 0, 'scaling': [1, 1]}
                # Clear semua objek
                elif event.key == K_c:
                    objek_list.clear()
                    objek_terpilih = None
                    window_aktif = None
                # Ketebalan semua bentuk
                elif event.key == K_RIGHTBRACKET:  # ]
                    if objek_terpilih is not None:
                        objek = objek_list[objek_terpilih]
                        if hasattr(objek, 'ketebalan'):
                            objek.ketebalan = min(100.0, objek.ketebalan + 1.0)
                        else:
                            objek.ketebalan = 2.0
                elif event.key == K_LEFTBRACKET:  # [
                    if objek_terpilih is not None:
                        objek = objek_list[objek_terpilih]
                        if hasattr(objek, 'ketebalan'):
                            objek.ketebalan = max(1.0, objek.ketebalan - 1.0)
                        else:
                            objek.ketebalan = 2.0
        terapkan_transformasi()
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        gambar_semua_objek()
        pygame.display.flip()
        pygame.time.wait(10)
    pygame.quit()

if __name__ == '__main__':
    main()