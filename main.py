import struct
import threading
import time
import requests
import moderngl
import pygame
import ctypes
import win32gui
import win32con
from win32api import GetSystemMetrics
import pystray
from PIL import Image, ImageDraw
import sys
import os

try:
    ctypes.windll.user32.SetProcessDPIAware()
except AttributeError:
    pass

WINDOW_SIZE = (GetSystemMetrics(0), GetSystemMetrics(1))
GLOBAL_INTERVAL = 0.2

print(WINDOW_SIZE)


def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)


def load_shader(path):
    full_path = resource_path(path)
    with open(full_path, 'r') as f:
        return f.read()


bg_vertex_source = load_shader("shaders/bg_vertex.glsl")
bg_fragment_source = load_shader("shaders/bg_fragment.glsl")
ui_vertex_source = load_shader("shaders/ui_vertex.glsl")
ui_fragment_source = load_shader("shaders/ui_fragment.glsl")


def make_wallpaper(window_handle):
    win32gui.ShowWindow(window_handle, win32con.SW_HIDE)

    style = win32gui.GetWindowLong(window_handle, win32con.GWL_EXSTYLE)
    style = style & ~win32con.WS_EX_APPWINDOW
    style = style | win32con.WS_EX_TOOLWINDOW
    win32gui.SetWindowLong(window_handle, win32con.GWL_EXSTYLE, style)

    progman = win32gui.FindWindow("Progman", None)
    win32gui.SendMessageTimeout(progman, 0x052C, 0, 0, win32con.SMTO_NORMAL, 1000)

    workerw = 0

    def find_workerw(hwnd, extra):
        nonlocal workerw
        p = win32gui.FindWindowEx(hwnd, 0, "SHELLDLL_DefView", None)
        if p:
            workerw = win32gui.FindWindowEx(0, hwnd, "WorkerW", None)
        return True

    win32gui.EnumWindows(find_workerw, None)
    win32gui.SetParent(window_handle, workerw)

    win32gui.ShowWindow(window_handle, win32con.SW_SHOW)


def create_tray_image():
    width = 64
    height = 64
    image = Image.new('RGB', (width, height), (30, 30, 30))
    dc = ImageDraw.Draw(image)
    dc.rectangle((16, 16, 48, 48), fill=(255, 100, 100))
    return image


class WallpaperApp:
    def __init__(self):
        pygame.init()
        pygame.font.init()
        self.font = pygame.font.SysFont("Arial", 36, bold=True)

        pygame.display.gl_set_attribute(pygame.GL_CONTEXT_MAJOR_VERSION, 3)
        pygame.display.gl_set_attribute(pygame.GL_CONTEXT_MINOR_VERSION, 3)
        pygame.display.gl_set_attribute(pygame.GL_CONTEXT_PROFILE_MASK, pygame.GL_CONTEXT_PROFILE_CORE)

        self.screen = pygame.display.set_mode(WINDOW_SIZE, pygame.OPENGL | pygame.DOUBLEBUF | pygame.NOFRAME)

        hwnd = pygame.display.get_wm_info()["window"]
        make_wallpaper(hwnd)

        self.ctx = moderngl.create_context()
        self.ctx.viewport = (0, 0, WINDOW_SIZE[0], WINDOW_SIZE[1])

        self.prog = self.ctx.program(vertex_shader=bg_vertex_source, fragment_shader=bg_fragment_source)

        vertices = [
            -1.0, -1.0,
            1.0, -1.0,
            -1.0, 1.0,
            1.0, 1.0,
        ]
        self.vbo = self.ctx.buffer(struct.pack('8f', *vertices))
        self.vao = self.ctx.simple_vertex_array(self.prog, self.vbo, 'in_vert')

        self.prog_ui = self.ctx.program(vertex_shader=ui_vertex_source, fragment_shader=ui_fragment_source)

        self.start_time = time.time()
        self.visual_time = 0.0

        self.cpu_temp = 50.0
        self.display_temp = 50.0

        self.running = True
        self.paused = False
        self.show_ui = True

        self.thread = threading.Thread(target=self.update_temp_loop, daemon=True)
        self.thread.start()

        self.setup_tray()

    def setup_tray(self):
        def quit_action(icon, item):
            self.running = False
            icon.stop()

        def toggle_pause(icon, item):
            self.paused = not self.paused

        def toggle_ui(icon, item):
            self.show_ui = not self.show_ui

        menu = pystray.Menu(
            pystray.MenuItem('Show/Hide Temp', toggle_ui),
            pystray.MenuItem('Pause/Resume', toggle_pause),
            pystray.MenuItem('Quit', quit_action)
        )

        self.icon = pystray.Icon("PyCPUGL", create_tray_image(), "PyCPUGL Control", menu)

        tray_thread = threading.Thread(target=self.icon.run, daemon=True)
        tray_thread.start()

    def scrape_data(self):
        try:
            URL = "http://localhost:8085/data.json"
            response = requests.get(URL, timeout=0.5)
            data = response.json()

            def search(nodes):
                for node in nodes:
                    if 'cpu' in str(node.get('ImageURL', '')).lower() or 'intel' in node['Text'].lower() or 'amd' in \
                            node['Text'].lower():
                        for child in node['Children']:
                            if child['Text'] == 'Temperatures':
                                val = child['Children'][0]['Value']
                                return float(val.split()[0].replace(',', '.'))
                    if 'Children' in node:
                        res = search(node['Children'])
                        if res: return res
                return None

            return search(data['Children'])

        except:
            return None

    def update_temp_loop(self):
        while self.running:
            if not self.paused:
                t = self.scrape_data()
                if t:
                    self.cpu_temp = t
            time.sleep(GLOBAL_INTERVAL)

    def render_text(self):
        text = f"{self.display_temp:.1f} C"
        text_surface = self.font.render(text, True, (255, 255, 255))

        data = pygame.image.tostring(text_surface, 'RGBA', True)
        texture = self.ctx.texture(text_surface.get_size(), 4, data)
        texture.use(location=0)

        w, h = text_surface.get_size()
        scr_w, scr_h = WINDOW_SIZE

        pad_x = 20 / scr_w * 2
        pad_y = 20 / scr_h * 2

        ndc_w = (w / scr_w) * 2
        ndc_h = (h / scr_h) * 2

        x1 = 1.0 - ndc_w - pad_x
        y1 = 1.0 - ndc_h - pad_y
        x2 = 1.0 - pad_x
        y2 = 1.0 - pad_y

        vertices = [
            x1, y1, 0.0, 0.0,
            x2, y1, 1.0, 0.0,
            x1, y2, 0.0, 1.0,
            x2, y2, 1.0, 1.0,
        ]

        vbo = self.ctx.buffer(struct.pack('16f', *vertices))
        vao = self.ctx.simple_vertex_array(self.prog_ui, vbo, 'in_vert', 'in_uv')

        self.ctx.enable(moderngl.BLEND)
        vao.render(moderngl.TRIANGLE_STRIP)
        self.ctx.disable(moderngl.BLEND)

        texture.release()
        vbo.release()
        vao.release()

    def render(self):
        self.ctx.clear(0.1, 0.1, 0.1)

        actual_time = time.time() - self.start_time

        if not self.paused:
            self.visual_time += (actual_time - self.visual_time) * 0.05
            self.display_temp = (self.display_temp * 0.95) + (self.cpu_temp * 0.05)

        min_temp = 40.0
        max_temp = 85.0
        t = (self.display_temp - min_temp) / (max_temp - min_temp)
        t = max(0.0, min(1.0, t))

        cold_color = (0.6, 0.85, 1.0)
        hot_color = (0.6, 0.0, 0.0)

        r = cold_color[0] + (hot_color[0] - cold_color[0]) * t
        g = cold_color[1] + (hot_color[1] - cold_color[1]) * t
        b = cold_color[2] + (hot_color[2] - cold_color[2]) * t

        if 'u_resolution' in self.prog:
            self.prog['u_resolution'].value = WINDOW_SIZE
        if 'u_time' in self.prog:
            self.prog['u_time'].value = self.visual_time
        if 'u_temp' in self.prog:
            self.prog['u_temp'].value = self.display_temp
        if 'u_color' in self.prog:
            self.prog['u_color'].value = (r, g, b)

        self.vao.render(moderngl.TRIANGLE_STRIP)

        if self.show_ui:
            self.render_text()

        pygame.display.flip()

    def run(self):
        clock = pygame.time.Clock()
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.VIDEORESIZE:
                    self.ctx.viewport = (0, 0, event.w, event.h)

            self.render()
            clock.tick(60)

        pygame.quit()


if __name__ == "__main__":
    app = WallpaperApp()
    app.run()
