"""Pygame output, input and sound for small framebuffer LCDs (panel-mipi-dbi driver).

Supported devices (detected from the framebuffer size):
  * Waveshare 1.44" LCD HAT  - 128x128, joystick + KEY1-3 (gpio-key)
  * PicoCalc with a Zero 2 W - 320x320, I2C keyboard, PWM sound
  * a monitor through SDL with LCD_DISPLAY=kms (full screen, e.g. a kiosk), full (full screen on a desktop -
    Wayland / X11, e.g. the uConsole) or window, LCD_SIZE=640x640

Usage:
    import lcd, pygame
    screen = lcd.init()          # pygame Surface, always 128x128 *logical* pixels
    while True:
        for ev in pygame.event.get(): ...   # buttons / keyboard arrive as KEYDOWN/KEYUP
        ... draw on screen ...
        lcd.flip()
    lcd.play("hit")              # short sound effect (no-op without a speaker)

Apps draw in a 128x128 coordinate space. On a bigger display everything is
drawn at the real resolution (not upscaled): pygame.draw.*, Surface.blit/fill
and pygame.font.Font are wrapped so positions, sizes and fonts are multiplied
by lcd.S (2.5 on the PicoCalc). Images keep their native pixels; text and
lcd.Surface objects report their size in logical pixels.

While an app runs it grabs the buttons and keyboards (EVIOCGRAB), so key
presses don't also land in a text console.
"""
import array
import fcntl
import glob
import os
import struct
import select
import time

import numpy as np

# LCD_DISPLAY=kms (or window): draw on a real display through SDL (a monitor on HDMI, e.g. the aquarium as a
# kiosk) instead of an LCD framebuffer; LCD_SIZE gives the size drawn in, scaled up to the screen by the GPU
DISPLAY_MODE = os.environ.get("LCD_DISPLAY", "")
if not DISPLAY_MODE:
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
elif DISPLAY_MODE == "kms":
    os.environ.setdefault("SDL_VIDEODRIVER", "kmsdrm")


def _find_fb():
    for path in sorted(glob.glob("/sys/class/graphics/fb[0-9]*")):
        try:
            with open(path + "/name") as f:
                if "mipi" in f.read():
                    return path
        except OSError:
            pass
    return None


def _fb_size(path):
    try:
        with open(path + "/virtual_size") as f:
            w, h = (int(v) for v in f.read().split(","))
        return w, h
    except (OSError, TypeError, ValueError):
        return 128, 128


_FB_SYS = None if DISPLAY_MODE else _find_fb()
NATIVE_W, NATIVE_H = (int(v) for v in os.environ["LCD_SIZE"].split("x")) if "LCD_SIZE" in os.environ \
    else _fb_size(_FB_SYS)
WIDTH = HEIGHT = 128                     # logical size every app draws in
S = NATIVE_H / HEIGHT                    # 1 on the HAT, 2.5 on the PicoCalc
SCREEN_W = NATIVE_W / S                  # the logical width: 128, wider on a monitor (LCD_SIZE=1024x640)
FONT_K = max(1.0, S / 2.5)               # fonts sized in the PicoCalc's pixels grow on a bigger screen (uConsole 2.25)
DEVICE = "picocalc" if NATIVE_W >= 240 else "hat144"

# key names shown in on-screen hints
if DEVICE == "picocalc":
    OK, ALT, BACK = "Enter", "2", "Esc"
else:
    OK, ALT, BACK = "PRESS", "KEY2", "KEY3"

SOUND_FLAG = os.path.expanduser("~/.config/lcdtoy/sound-off")
SOUND = DEVICE == "picocalc" and os.environ.get("LCD_SOUND", "1") != "0"
VOLUME = float(os.environ.get("LCD_VOLUME", "0.5"))
os.environ.setdefault("SDL_AUDIODRIVER", "alsa" if SOUND else "dummy")
import pygame  # noqa: E402

# evdev keycode -> pygame key
KEYMAP = {
    103: pygame.K_UP, 108: pygame.K_DOWN, 105: pygame.K_LEFT, 106: pygame.K_RIGHT,
    28: pygame.K_RETURN, 2: pygame.K_1, 3: pygame.K_2, 4: pygame.K_3,
    # extra keys from a keyboard
    1: pygame.K_ESCAPE, 57: pygame.K_SPACE, 96: pygame.K_RETURN, 15: pygame.K_TAB,
    14: pygame.K_BACKSPACE, 104: pygame.K_PAGEUP, 109: pygame.K_PAGEDOWN,
    102: pygame.K_HOME, 107: pygame.K_END, 12: pygame.K_MINUS, 13: pygame.K_EQUALS,
    59: pygame.K_F1, 60: pygame.K_F2, 61: pygame.K_F3, 62: pygame.K_F4, 63: pygame.K_F5,
    # digits 4-0, "." and k / m (number entry, e.g. 2.5k in the generator)
    5: pygame.K_4, 6: pygame.K_5, 7: pygame.K_6, 8: pygame.K_7, 9: pygame.K_8, 10: pygame.K_9,
    11: pygame.K_0, 52: pygame.K_PERIOD, 37: pygame.K_k, 50: pygame.K_m,
    # the other latin letters and Del (names typed in the generator's display tester)
    **{code: getattr(pygame, "K_" + ch) for code, ch in zip(
        (16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 30, 31, 32, 33, 34, 35, 36, 38, 44, 45, 46, 47, 48, 49),
        "qwertyuiopasdfghjlzxcvbn")},
    111: pygame.K_DELETE,
    # punctuation (text typed in the calculator)
    26: pygame.K_LEFTBRACKET, 27: pygame.K_RIGHTBRACKET, 39: pygame.K_SEMICOLON,
    40: pygame.K_QUOTE, 41: pygame.K_BACKQUOTE, 43: pygame.K_BACKSLASH, 51: pygame.K_COMMA,
    53: pygame.K_SLASH, 55: pygame.K_KP_MULTIPLY, 74: pygame.K_KP_MINUS, 78: pygame.K_KP_PLUS,
    98: pygame.K_KP_DIVIDE, 117: pygame.K_KP_EQUALS, 179: pygame.K_LEFTPAREN,
    180: pygame.K_RIGHTPAREN,
}

# evdev keycode -> (character, with Shift) of a US keyboard: ev.unicode of the posted events
CHARS = {
    **{code: (d, s) for code, d, s in zip(range(2, 12), "1234567890", "!@#$%^&*()")},
    **{code: (ch, ch.upper()) for code, ch in zip(
        (16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 30, 31, 32, 33, 34, 35, 36, 37, 38,
         44, 45, 46, 47, 48, 49, 50), "qwertyuiopasdfghjklzxcvbnm")},
    12: ("-", "_"), 13: ("=", "+"), 26: ("[", "{"), 27: ("]", "}"), 39: (";", ":"),
    40: ("'", '"'), 41: ("`", "~"), 43: ("\\", "|"), 51: (",", "<"), 52: (".", ">"),
    53: ("/", "?"), 57: (" ", " "), 55: ("*", "*"), 74: ("-", "-"), 78: ("+", "+"),
    98: ("/", "/"), 117: ("=", "="), 179: ("(", "("), 180: (")", ")"),
}
SHIFT_CODES = (42, 54)
CTRL_CODES = (29, 97)
# key debugging: with this file present every key code from the kernel goes to /tmp/lcd-keys.log
KEYLOG_FLAG = os.path.expanduser("~/.config/lcdtoy/keylog")
KEYLOG = os.path.exists(KEYLOG_FLAG)
CAPSLOCK = 58

_fb = None
_screen = None
_inputs = []
_input_paths = {}  # fd -> /dev/input/eventN
_last_scan = 0.0
RESCAN_SECONDS = 2  # pick up keyboards plugged in later
_EVENT = struct.Struct("llHHi")  # struct input_event
EVIOCGRAB = 0x40044590
_grabbing = True      # grab inputs at all (False while a child app runs)
_grab_keyboards = True  # False while the USB keyboard is lent to the HDMI console
_hat_fds = set()      # HAT buttons (gpio-key), as opposed to keyboards
_sounds = {}
GAIN = 1.0           # play()'s sounds quieter (STAR TRADER's demo)
_held_arrows = set()  # pygame arrow keys currently held on a keyboard
_shift = set()        # Shift keys held (evdev codes)
_ctrl = set()         # Ctrl keys held
_caps = False         # Caps Lock toggled
_sound_ok = False


# ---------------------------------------------------------------- scaling (S != 1)

def sc(v):
    """Logical length -> native pixels."""
    return int(round(v * S))


def _pt(p):
    return (int(round(p[0] * S)), int(round(p[1] * S)))


def _rect(r):
    r = pygame.Rect(r) if not isinstance(r, pygame.Rect) else r
    x0, y0 = int(round(r.x * S)), int(round(r.y * S))
    x1, y1 = int(round((r.x + r.w) * S)), int(round((r.y + r.h) * S))
    return pygame.Rect(x0, y0, x1 - x0, y1 - y0)


def _frect(x, y, w, h):
    """Like _rect, but keeps fractional logical coordinates (floats from games)."""
    x0, y0 = int(round(x * S)), int(round(y * S))
    return pygame.Rect(x0, y0, int(round((x + w) * S)) - x0, int(round((y + h) * S)) - y0)


def _width(w):
    return 0 if not w else max(1, int(round(w * S)))


class Surface(pygame.Surface):
    """A surface whose coordinates are logical: size, blit/fill positions and
    pygame.draw calls on it are scaled by S. The pixels are native."""

    def __init__(self, size, flags=0, *args, native=False):
        if not native:
            size = (max(1, sc(size[0])), max(1, sc(size[1])))
        super().__init__(size, flags, *args)

    def get_width(self):
        return super().get_width() / S

    def get_height(self):
        return super().get_height() / S

    def get_size(self):
        return (self.get_width(), self.get_height())

    def blit(self, source, dest, area=None, special_flags=0):
        if isinstance(source, Text):
            source = source.img
        if isinstance(dest, pygame.Rect) or (hasattr(dest, "__len__") and len(dest) == 4):
            dest = pygame.Rect(dest).topleft
        return super().blit(source, _pt(dest), area, special_flags)

    def fill(self, color, rect=None, special_flags=0):
        return super().fill(color, None if rect is None else _rect(rect), special_flags)


class Text:
    """Rendered text: native pixels, logical size."""

    def __init__(self, img):
        self.img = img

    def get_width(self):
        return self.img.get_width() / S

    def get_height(self):
        return self.img.get_height() / S

    def get_size(self):
        return (self.get_width(), self.get_height())


class _Font(pygame.font.Font):
    def __init__(self, path, size=12):
        super().__init__(path, max(1, int(round(size * S))))

    def render(self, text, antialias, color, background=None):
        return Text(super().render(text, antialias, color, background))

    def size(self, text):
        w, h = super().size(text)
        return (w / S, h / S)

    def get_height(self):
        return super().get_height() / S

    def get_linesize(self):
        return super().get_linesize() / S


def _install_scaling():
    """Wrap pygame.draw / pygame.font so logical coordinates work on any LCD."""
    d = pygame.draw
    orig = {n: getattr(d, n) for n in ("rect", "line", "circle", "polygon", "ellipse", "lines")}

    def rect(surf, color, r, width=0, border_radius=0, *a, **kw):
        if not isinstance(surf, Surface):
            return orig["rect"](surf, color, r, width, border_radius, *a, **kw)
        nr = _rect(r) if isinstance(r, pygame.Rect) else _frect(*r)
        return orig["rect"](surf, color, nr, _width(width), sc(border_radius) if border_radius else 0)

    def line(surf, color, a, b, width=1):
        if not isinstance(surf, Surface):
            return orig["line"](surf, color, a, b, width)
        return orig["line"](surf, color, _pt(a), _pt(b), _width(width))

    def lines(surf, color, closed, points, width=1):
        if not isinstance(surf, Surface):
            return orig["lines"](surf, color, closed, points, width)
        return orig["lines"](surf, color, closed, [_pt(p) for p in points], _width(width))

    def circle(surf, color, center, radius, width=0, *a, **kw):
        if not isinstance(surf, Surface):
            return orig["circle"](surf, color, center, radius, width, *a, **kw)
        return orig["circle"](surf, color, _pt(center), max(1, sc(radius)), _width(width))

    def polygon(surf, color, points, width=0):
        if not isinstance(surf, Surface):
            return orig["polygon"](surf, color, points, width)
        return orig["polygon"](surf, color, [_pt(p) for p in points], _width(width))

    def ellipse(surf, color, r, width=0):
        if not isinstance(surf, Surface):
            return orig["ellipse"](surf, color, r, width)
        return orig["ellipse"](surf, color, _frect(*r), _width(width))

    d.rect, d.line, d.lines, d.circle, d.polygon, d.ellipse = rect, line, lines, circle, polygon, ellipse
    pygame.font.Font = _Font


# ---------------------------------------------------------------- sound

RATE = 44100   # the PWM card's native rate: no resampling
BUFFER = 2048  # samples (~46 ms): smaller ones underrun while Python draws


def _tone(freq, ms, wave="square", vol=1.0, slide=0.0):
    rate = RATE
    n = max(1, int(rate * ms / 1000))
    t = np.arange(n) / rate
    f = freq + slide * t / max(t[-1], 1e-6)
    phase = 2 * np.pi * np.cumsum(f) / rate
    if wave == "square":
        y = np.sign(np.sin(phase))
    elif wave == "noise":
        y = np.random.uniform(-1, 1, n)
    else:
        y = np.sin(phase)
    env = np.linspace(1, 0.2, n) ** 1.5
    fade = min(n, 60)
    env[-fade:] *= np.linspace(1, 0, fade)
    return y * env * vol


SOUNDS = {  # name -> list of (freq Hz, ms, wave, volume, slide Hz)
    "click": [(1200, 18, "square", 0.25, 0)],
    "move": [(660, 25, "square", 0.25, 0)],
    "select": [(880, 40, "square", 0.3, 0), (1320, 50, "square", 0.3, 0)],
    "hit": [(520, 35, "square", 0.45, 0)],
    "wall": [(300, 25, "square", 0.35, 0)],
    "score": [(880, 70, "square", 0.4, 0), (660, 70, "square", 0.4, 0), (440, 120, "square", 0.4, 0)],
    "point": [(440, 60, "square", 0.4, 0), (880, 110, "square", 0.4, 0)],
    "drop": [(180, 50, "square", 0.45, -80)],
    "line": [(523, 60, "square", 0.4, 0), (659, 60, "square", 0.4, 0), (784, 60, "square", 0.4, 0),
             (1046, 120, "square", 0.4, 0)],
    "card": [(0, 35, "noise", 0.35, 0)],
    "chip": [(2200, 25, "sine", 0.45, 0), (1800, 40, "sine", 0.35, 0)],
    "win": [(523, 110, "square", 0.4, 0), (659, 110, "square", 0.4, 0), (784, 110, "square", 0.4, 0),
            (1046, 260, "square", 0.4, 0)],
    "lose": [(392, 160, "square", 0.4, 0), (330, 160, "square", 0.4, 0), (262, 320, "square", 0.4, -60)],
    "error": [(150, 120, "square", 0.4, 0)],
    "check": [(988, 60, "square", 0.35, 0), (988, 60, "square", 0.0, 0), (988, 90, "square", 0.35, 0)],
}


def _init_sound():
    global _sound_ok
    if not SOUND or os.path.exists(SOUND_FLAG):
        return
    try:
        got = pygame.mixer.get_init()
        if got and got != (RATE, -16, 1):              # open already, not as we want it: again, in mono
            pygame.mixer.quit()
        pygame.mixer.init(RATE, -16, 1, BUFFER)
        _sound_ok = pygame.mixer.get_init() == (RATE, -16, 1)
    except pygame.error:
        _sound_ok = False


def sound_available():
    return SOUND


def sound_enabled():
    return _sound_ok


def set_sound(on):
    """Turn effects on/off for all apps (remembered in ~/.config/lcdtoy/sound-off)."""
    global _sound_ok
    if on:
        try:
            os.remove(SOUND_FLAG)
        except OSError:
            pass
        if not _sound_ok:
            _init_sound()
    else:
        os.makedirs(os.path.dirname(SOUND_FLAG), exist_ok=True)
        open(SOUND_FLAG, "w").close()
        _sound_ok = False


def release_audio():
    """Free the sound card for a child program (the PWM card is single-user)."""
    global _sound_ok
    if _sound_ok:
        _sounds.clear()
        pygame.mixer.quit()
        _sound_ok = False


def resume_audio():
    """Take the sound card back after a child program exits."""
    if not _sound_ok:
        _init_sound()


def play(name):
    """Play a short sound effect by name (see SOUNDS); silent if there is no speaker."""
    if not _sound_ok:
        return
    snd = _sounds.get(name)
    if snd is None:
        parts = [_tone(f, ms, w, v, sl) for f, ms, w, v, sl in SOUNDS[name]]
        y = np.concatenate(parts) * VOLUME
        snd = pygame.mixer.Sound(buffer=(np.clip(y, -1, 1) * 32000).astype(np.int16).tobytes())
        _sounds[name] = snd
    snd.set_volume(GAIN)
    snd.play()


# ---------------------------------------------------------------- input

def _is_keyboard(path):
    """True if the evdev device has letter keys and Enter (i.e. a real keyboard)."""
    try:
        with open(path + "/device/capabilities/key") as f:
            words = f.read().split()
    except OSError:
        return False
    bits = 0
    for w in words:  # most significant word first, one C long each
        bits = (bits << (struct.calcsize("l") * 8)) | int(w, 16)
    return all(bits >> code & 1 for code in (28, 30, 44))  # ENTER, A, Z


# ---------------------------------------------------------------- gamepads (DualSense, DualShock, Xbox-style)

BTN_GAMEPAD = 0x130
ABS_RX, ABS_RY, ABS_Z, ABS_RZ, ABS_HAT0X, ABS_HAT0Y = 3, 4, 2, 5, 16, 17
# a pad button -> (its name for the apps that know pads, the key every app understands)
PAD_KEYS = {0x130: ("cross", pygame.K_RETURN), 0x131: ("circle", pygame.K_ESCAPE), 0x133: ("triangle", pygame.K_TAB),
            0x134: ("square", pygame.K_SPACE), 0x136: ("l1", pygame.K_PAGEUP), 0x137: ("r1", pygame.K_PAGEDOWN),
            0x138: ("l2", None), 0x139: ("r2", None), 0x13a: ("select", None), 0x13b: ("start", pygame.K_ESCAPE),
            0x13c: ("mode", None), 0x13d: ("thumbl", None), 0x13e: ("thumbr", None)}
# the sticks and triggers, -1..1 (triggers 0..1), for the apps that want them analogue (a flight game)
pad = {"lx": 0.0, "ly": 0.0, "rx": 0.0, "ry": 0.0, "l2": 0.0, "r2": 0.0, "connected": False}
# an app where an arrow key moves something real (SERIAL jogs a CNC) turns the pad's keys off
pad_keys = True
ABS_GAS, ABS_BRAKE = 9, 10
# which axis is what: Sony pads put the right stick on RX/RY and the triggers on Z/RZ; Xbox-style
# (DirectInput) ones the right stick on Z/RZ and the triggers on GAS/BRAKE
LAYOUT_SONY = {0: "lx", 1: "ly", ABS_RX: "rx", ABS_RY: "ry", ABS_Z: "l2", ABS_RZ: "r2"}
LAYOUT_XBOX = {0: "lx", 1: "ly", ABS_Z: "rx", ABS_RZ: "ry", ABS_BRAKE: "l2", ABS_GAS: "r2"}
_pad_layout = {}
_pad_fds = set()
_pad_range = {}                       # fd -> {axis: (min, max)}
_pad_stick = {}                       # the left stick's emulated arrows: key -> held
DEAD = 0.1


def _capbits(path, kind):
    try:
        with open(path + "/device/capabilities/" + kind) as f:
            words = f.read().split()
    except OSError:
        return 0
    bits = 0
    for w in words:
        bits = (bits << (struct.calcsize("l") * 8)) | int(w, 16)
    return bits


def _is_gamepad(path):
    """A gamepad: the south button and an X axis (a DualSense's touchpad and motion sensors are not)."""
    return bool(_capbits(path, "key") >> BTN_GAMEPAD & 1) and bool(_capbits(path, "abs") & 1)


def _abs_range(fd, axis):
    buf = array.array("i", [0] * 6)
    try:
        fcntl.ioctl(fd, (2 << 30) | (24 << 16) | (ord("E") << 8) | (0x40 + axis), buf)
        return buf[1], buf[2]
    except OSError:
        return 0, 255


def _pad_axis(fd, code, value):
    """An axis moved: the analogue state, the d-pad and the left stick as arrow keys for every app."""
    lo, hi = _pad_range.get(fd, {}).get(code, (0, 255))
    if code in (ABS_HAT0X, ABS_HAT0Y):
        keys = (pygame.K_LEFT, pygame.K_RIGHT) if code == ABS_HAT0X else (pygame.K_UP, pygame.K_DOWN)
        for k, on in ((keys[0], value < 0), (keys[1], value > 0)):
            if _pad_stick.get(("hat", k), False) != on:
                _pad_stick[("hat", k)] = on
                _post_pad(k, on, "dpad")
        return
    name = _pad_layout.get(fd, LAYOUT_SONY).get(code)
    if name is None:
        return
    if name in ("l2", "r2"):
        pad[name] = max(0.0, min(1.0, (value - lo) / float(max(1, hi - lo))))
        return
    v = (value - (lo + hi) / 2.0) / max(1.0, (hi - lo) / 2.0)
    v = 0.0 if abs(v) < DEAD else max(-1.0, min(1.0, (v - DEAD * (1 if v > 0 else -1)) / (1 - DEAD)))
    pad[name] = v
    if name in ("lx", "ly"):                           # pushed well over: an arrow; back near the middle: let go
        keys = (pygame.K_LEFT, pygame.K_RIGHT) if name == "lx" else (pygame.K_UP, pygame.K_DOWN)
        for k, sign in ((keys[0], -1), (keys[1], 1)):
            held = _pad_stick.get(("stick", k), False)
            if not held and v * sign > 0.6:
                _pad_stick[("stick", k)] = True
                _post_pad(k, True, "stick")
            elif held and v * sign < 0.35:
                _pad_stick[("stick", k)] = False
                _post_pad(k, False, "stick")


def _post_pad(key, down, name):
    if not pad_keys:
        return
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN if down else pygame.KEYUP, key=key, mod=0, unicode="",
                                         scancode=0, hat=False, pad=name))


def _scan_inputs():
    """Open HAT buttons, keyboards and gamepads that are not open yet."""
    global _last_scan
    _last_scan = time.monotonic()
    known = set(_input_paths.values())
    for path in glob.glob("/sys/class/input/event*"):
        dev = "/dev/input/" + os.path.basename(path)
        if dev in known:
            continue
        try:
            with open(path + "/device/name") as f:
                name = f.read().strip()
            gamepad = _is_gamepad(path)
            if name.startswith("button@") or _is_keyboard(path) or gamepad:  # HAT buttons, a keyboard, a pad
                fd = os.open(dev, os.O_RDONLY | os.O_NONBLOCK)
                _inputs.append(fd)
                _input_paths[fd] = dev
                if name.startswith("button@"):
                    _hat_fds.add(fd)
                if gamepad:
                    _pad_fds.add(fd)
                    _pad_layout[fd] = LAYOUT_SONY if _capbits(path, "abs") >> ABS_RX & 1 else LAYOUT_XBOX
                    _pad_range[fd] = {a: _abs_range(fd, a) for a in _pad_layout[fd]}
                    pad["connected"] = True
                if _grabbing and (fd in _hat_fds or _grab_keyboards):
                    _grab(fd, True)
        except OSError:
            pass  # device vanished or not accessible (yet)


_touch_fds = []
_touch_scan = 0.0
BTN_TOUCH = 330


def _is_touchscreen(path):
    """A touch screen: BTN_TOUCH among its keys and absolute axes (a gamepad's touchpad is not one)."""
    try:
        with open(path + "/device/name") as f:
            if "touchpad" in f.read().lower():
                return False
    except OSError:
        return False
    try:
        with open(path + "/device/capabilities/key") as f:
            words = f.read().split()
        with open(path + "/device/capabilities/abs") as f:
            absw = f.read().split()
    except OSError:
        return False
    bits = 0
    for w in words:
        bits = (bits << (struct.calcsize("l") * 8)) | int(w, 16)
    return bool(bits >> BTN_TOUCH & 1) and any(int(w, 16) for w in absw)


ABS_X, ABS_Y, ABS_MT_POSITION_X, ABS_MT_POSITION_Y = 0, 1, 53, 54
_touch_state = {}
_touch_range = {}


def _touch_pos(fd, x, y):
    """A touch screen's raw position -> the display's pixels (the panel covers the whole monitor)."""
    if fd not in _touch_range:
        rng = []
        for ax in (ABS_X, ABS_Y):
            buf = bytearray(24)                          # struct input_absinfo: value, min, max, fuzz, flat, res
            try:
                fcntl.ioctl(fd, 0x80184540 + ax, buf)
                _, lo, hi = struct.unpack_from("iii", buf)
            except OSError:
                lo, hi = 0, 0
            rng.append((lo, hi))
        _touch_range[fd] = rng
    dw, dh = _display.get_size() if _display is not None else (NATIVE_W, NATIVE_H)
    out = []
    for v, (lo, hi), size in ((x, _touch_range[fd][0], dw), (y, _touch_range[fd][1], dh)):
        out.append(size // 2 if v is None or hi <= lo else int((v - lo) / (hi - lo) * (size - 1)))
    return tuple(out)


def logical_pos(pos):
    """A click's position on the display -> the app's logical coordinates (x may exceed 128 on a monitor)."""
    return ((pos[0] - _offset) / S, pos[1] / S)


def _pump_touch():
    """On a real display: touches straight from the touch screen (SDL's kmsdrm input misses some panels),
    posted as left mouse clicks."""
    global _touch_scan
    if time.monotonic() - _touch_scan > RESCAN_SECONDS:
        _touch_scan = time.monotonic()
        known = {os.readlink("/proc/self/fd/%d" % fd) for fd in _touch_fds if os.path.exists("/proc/self/fd/%d" % fd)}
        for path in glob.glob("/sys/class/input/event*"):
            dev = "/dev/input/" + os.path.basename(path)
            if dev not in known and _is_touchscreen(path):
                try:
                    _touch_fds.append(os.open(dev, os.O_RDONLY | os.O_NONBLOCK))
                except OSError:
                    pass
    if not _touch_fds:
        return
    ready, _, _ = select.select(_touch_fds, [], [], 0)
    for fd in ready:
        try:
            data = os.read(fd, _EVENT.size * 64)
        except BlockingIOError:
            continue
        except OSError:
            _touch_fds.remove(fd)
            _touch_state.pop(fd, None)
            _touch_range.pop(fd, None)
            os.close(fd)
            continue
        for i in range(0, len(data) - _EVENT.size + 1, _EVENT.size):
            _, _, etype, code, value = _EVENT.unpack_from(data, i)
            st = _touch_state.setdefault(fd, {"down": False, "x": None, "y": None})
            if etype == 3 and code in (ABS_X, ABS_MT_POSITION_X):
                st["x"] = value
            elif etype == 3 and code in (ABS_Y, ABS_MT_POSITION_Y):
                st["y"] = value
            elif etype == 1 and code == BTN_TOUCH:
                st["down"] = value == 1
            elif etype == 0 and st["down"] and st["down"] != "sent":     # the frame with the touch is complete
                st["down"] = "sent"
                pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, touch=True,
                                                     pos=_touch_pos(fd, st["x"], st["y"])))


def _pump_buttons():
    global _caps
    if DISPLAY_MODE:                      # on a real display SDL reads the keyboard itself; touches - _pump_touch
        _pump_touch()
        return
    if time.monotonic() - _last_scan > RESCAN_SECONDS:
        _scan_inputs()
    if not _inputs:
        return
    ready, _, _ = select.select(_inputs, [], [], 0)
    for fd in ready:
        try:
            data = os.read(fd, _EVENT.size * 32)
        except BlockingIOError:
            continue
        except OSError:  # device went away
            _drop_input(fd)
            continue
        for i in range(0, len(data) - _EVENT.size + 1, _EVENT.size):
            _, _, etype, code, value = _EVENT.unpack_from(data, i)
            if fd in _pad_fds:                         # a gamepad: its buttons as keys, its axes as above
                if etype == 1 and code in PAD_KEYS and value in (0, 1):
                    name, key = PAD_KEYS[code]
                    _post_pad(key if key is not None else pygame.K_UNKNOWN, bool(value), name)
                elif etype == 3:
                    _pad_axis(fd, code, value)
                continue
            if etype == 2 and fd not in _hat_fds:
                # EV_REL from a keyboard: the PicoCalc's right Shift switched its driver
                # to mouse mode, arrows now move a pointer and their key-up never
                # comes - release the held ones so nothing stays pressed
                for key in list(_held_arrows):
                    pygame.event.post(pygame.event.Event(pygame.KEYUP, key=key, mod=0, unicode="",
                                                         scancode=0, hat=False))
                _held_arrows.clear()
            if KEYLOG and etype == 1:
                try:
                    with open("/tmp/lcd-keys.log", "a") as f:
                        f.write("%s code=%d value=%d %s\n" % (time.strftime("%H:%M:%S"), code, value,
                                                              "known" if code in KEYMAP else "UNKNOWN"))
                except OSError:
                    pass
            if etype == 1 and code in SHIFT_CODES:
                (_shift.add if value else _shift.discard)(code)
            elif etype == 1 and code in CTRL_CODES:
                (_ctrl.add if value else _ctrl.discard)(code)
            elif etype == 1 and code == CAPSLOCK and value == 1:
                _caps = not _caps
            elif etype == 1 and code in KEYMAP and value in (0, 1):  # EV_KEY, no autorepeat
                key = KEYMAP[code]
                kind = pygame.KEYDOWN if value else pygame.KEYUP
                hat = fd in _hat_fds
                if not hat and key in (pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT):
                    (_held_arrows.add if value else _held_arrows.discard)(key)
                char = ""
                if not hat and code in CHARS:
                    normal, shifted = CHARS[code]
                    char = shifted if _shift else normal
                    if _caps and normal.isalpha():
                        char = char.swapcase()
                    if _ctrl and normal.isalpha():          # Ctrl+letter: the control character (^X = 0x18)
                        char = chr(ord(normal) & 0x1F)
                mod = (pygame.KMOD_SHIFT if _shift and not hat else 0) | (pygame.KMOD_CTRL if _ctrl and not hat else 0)
                pygame.event.post(pygame.event.Event(kind, key=key, mod=mod, unicode=char,
                                                     scancode=code, hat=hat))


# ---------------------------------------------------------------- display

_display = None


def init():
    global _fb, _screen, _display
    if S != 1:
        _install_scaling()
    if SOUND:
        # pygame.init() opens the mixer itself - in stereo - and a later mixer.init() is then ignored:
        # our mono sounds played twice as fast, an octave up. Ask for mono before it.
        pygame.mixer.pre_init(RATE, -16, 1, BUFFER)
    pygame.init()
    if DISPLAY_MODE:
        _open_display()
        _screen = Surface((SCREEN_W, HEIGHT)) if S != 1 else pygame.Surface((NATIVE_W, NATIVE_H))
        _orig = pygame.event.get

        def get(*a, **kw):
            _pump_buttons()
            return _orig(*a, **kw)
        pygame.event.get = get
        return _screen
    pygame.display.set_mode((1, 1))
    if _FB_SYS is None and "LCD_SIZE" not in os.environ:
        raise RuntimeError("LCD framebuffer not found (is the mipi-dbi-spi overlay loaded?)")
    if _FB_SYS is not None:
        _fb = open("/dev/" + os.path.basename(_FB_SYS), "r+b", buffering=0)
    _scan_inputs()
    _init_sound()
    _screen = Surface((SCREEN_W, HEIGHT)) if S != 1 else pygame.Surface((NATIVE_W, NATIVE_H))
    _orig_get = pygame.event.get

    def get(*a, **kw):
        _pump_buttons()
        return _orig_get(*a, **kw)
    pygame.event.get = get
    return _screen


# on a wide monitor the square picture sits in the middle; an app may draw in the bars at the sides
# (panel_hook(display, left_rect, right_rect), called before each flip)
panel_hook = None
_offset = 0


def _open_display():
    """The display in the screen's own shape, LCD_SIZE high: the square picture centred, bars at the sides."""
    global _display, _offset
    full = DISPLAY_MODE in ("kms", "full")
    flags = pygame.SCALED | (pygame.FULLSCREEN if full else 0)
    try:
        dw, dh = pygame.display.get_desktop_sizes()[0]
    except (pygame.error, IndexError, AttributeError):
        dw, dh = NATIVE_W, NATIVE_H
    w = max(NATIVE_W, int(round(NATIVE_H * dw / dh)) // 2 * 2) if full else NATIVE_W
    _display = pygame.display.set_mode((w, NATIVE_H), flags)
    _offset = (w - NATIVE_W) // 2
    pygame.mouse.set_visible(False)


def reopen_display():
    """After another full-screen view (the aquarium's camera) took the display: set the app's mode again."""
    if DISPLAY_MODE:
        _open_display()


def flip():
    if _display is not None:
        pygame.Surface.blit(_display, _screen, (_offset, 0))
        if panel_hook and _offset:
            panel_hook(_display, pygame.Rect(0, 0, _offset, NATIVE_H),
                       pygame.Rect(_offset + NATIVE_W, 0, _display.get_width() - _offset - NATIVE_W, NATIVE_H))
        pygame.display.flip()
        return
    if _fb is None:
        return
    rgb = pygame.surfarray.pixels3d(_screen).swapaxes(0, 1).astype(np.uint16)
    px = ((rgb[..., 0] >> 3) << 11) | ((rgb[..., 1] >> 2) << 5) | (rgb[..., 2] >> 3)
    _fb.seek(0)
    _fb.write(px.astype("<u2").tobytes())


def quit():
    if _fb:
        _fb.close()
    for fd in _inputs:
        os.close(fd)
    pygame.quit()


def flush_buttons():
    """Drop button events queued while another program was using the keys."""
    for fd in list(_inputs):
        try:
            while os.read(fd, 4096):
                pass
        except BlockingIOError:
            pass
        except OSError:  # device went away
            _drop_input(fd)
    pygame.event.clear((pygame.KEYDOWN, pygame.KEYUP))  # keep QUIT (SIGTERM) pending


def _grab(fd, on):
    try:
        fcntl.ioctl(fd, EVIOCGRAB, 1 if on else 0)
    except OSError:
        pass  # already grabbed by someone else, or the device went away


def release_inputs():
    """Let a child program (a game) grab the buttons and keyboards itself."""
    global _grabbing
    _grabbing = False
    for fd in _inputs:
        _grab(fd, False)


def grab_inputs():
    """Take the buttons and keyboards back (exclusive) after a child exits."""
    global _grabbing, _grab_keyboards
    _grabbing = _grab_keyboards = True
    for fd in _inputs:
        _grab(fd, True)


def release_keyboards():
    """Lend the keyboards to the text console; keep the HAT buttons.

    Events keep coming in (with ev.hat telling HAT buttons apart), but the
    keyboards are no longer exclusive, so typing reaches the HDMI console too.
    """
    global _grab_keyboards
    _grab_keyboards = False
    for fd in _inputs:
        if fd not in _hat_fds:
            _grab(fd, False)


def _drop_input(fd):
    _inputs.remove(fd)
    _input_paths.pop(fd, None)
    _hat_fds.discard(fd)
    if fd in _pad_fds:                                 # the pad went to sleep or out of range: let go of it all
        _pad_fds.discard(fd)
        _pad_range.pop(fd, None)
        _pad_layout.pop(fd, None)
        pad.update(lx=0.0, ly=0.0, rx=0.0, ry=0.0, l2=0.0, r2=0.0, connected=bool(_pad_fds))
        for (kind, k), held in list(_pad_stick.items()):
            if held:
                _post_pad(k, False, kind)
        _pad_stick.clear()
    os.close(fd)
