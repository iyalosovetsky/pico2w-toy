*[Українська версія](README.md)*

# pico2w-toy

A pocket game console / AI terminal built from a **Raspberry Pi Zero 2 W**, for two devices:

- **Waveshare 1.44" LCD HAT** - 128×128, joystick + 3 buttons, Raspberry Pi OS Bookworm (main description below);
- **[ClockworkPi PicoCalc](https://www.clockworkpi.com/picocalc)** with a Zero 2 W instead of the Pico (zero mod) -
  320×320, keyboard, PWM sound, Raspberry Pi OS Trixie (section [PicoCalc](#picocalc)).

The app code is shared: `app/lcd.py` detects the display. `install.sh` detects the device or takes
`--device=hat|picocalc`; each device's configuration is in `config/hat/` and `config/picocalc/`.

A launcher menu starts at boot and offers Pong, Tetris, Texas Hold'em poker, chess against Stockfish,
Doom, a chat with a local LLM, a text console and power-off. Everything is controlled with the HAT's
joystick and buttons or with a small USB keyboard. After 3 minutes without a key the menu starts a
screensaver of fractals and animations (the SCREENSAVER item).

![Prototype in the printed case](docs/prototype.jpg)

| Menu | Pong | Tetris | Poker |
|:---:|:---:|:---:|:---:|
| ![menu](docs/gif/menu.gif) | ![pong](docs/gif/pong.gif) | ![tetris](docs/gif/tetris.gif) | ![poker](docs/gif/poker.gif) |
| **Chess** | **Preferans** | **Doom** | **AI chat** |
| ![chess](docs/gif/chess.gif) | ![preferans](docs/gif/preferans.gif) | ![doom](docs/gif/doom.gif) | ![aichat](docs/gif/aichat.gif) |
| **Books** | **PDF** | | |
| ![reader](docs/gif/reader.gif) | ![pdf](docs/gif/pdf.gif) | | |

*(GIFs are recorded straight from the display's framebuffer with `tools/record_gif.py`, 2× scaled.)*

## PicoCalc

<img src="docs/picocalc.jpg" width="360" alt="PicoCalc running the pico2w-toy menu">

| Menu | Pong | Tetris | Poker |
|:---:|:---:|:---:|:---:|
| ![menu](docs/gif-picocalc/menu.gif) | ![pong](docs/gif-picocalc/pong.gif) | ![tetris](docs/gif-picocalc/tetris.gif) | ![poker](docs/gif-picocalc/poker.gif) |
| **Chess** | **Preferans** | **Doom** | **AI chat** |
| ![chess](docs/gif-picocalc/chess.gif) | ![preferans](docs/gif-picocalc/preferans.gif) | ![doom](docs/gif-picocalc/doom.gif) | ![aichat](docs/gif-picocalc/aichat.gif) |
| **Books** | **PDF** | **GENERATOR** | **Voltmeter** |
| ![reader](docs/gif-picocalc/reader.gif) | ![pdf](docs/gif-picocalc/pdf.gif) | ![generator](docs/gif-picocalc/generator.gif) | ![voltmeter](docs/gif-picocalc/voltmeter.gif) |
| **Oscilloscope** | **Logic analyzer** | **Calculator** | **SDR** |
| ![oscilloscope](docs/gif-picocalc/oscilloscope.gif) | ![logic](docs/gif-picocalc/logic.gif) | ![calc](docs/gif-picocalc/calc.gif) | ![sdr](docs/gif-picocalc/sdr.gif) |
| **SERIAL: shape editor** | **SERIAL: toolpath and a run** | **SERIAL: an array of holes** | **Screensaver** |
| ![serial editor](docs/gif-picocalc/serial-editor.gif) | ![serial toolpath](docs/gif-picocalc/serial-toolpath.gif) | ![serial array](docs/gif-picocalc/serial-array.gif) | ![screensaver](docs/gif-picocalc/screensaver.gif) |
| **STAR TRADER** | **STAR TRADER: the demo** | **BLUETOOTH** | **ДІМ** (HOME) | The house plan from above, floor by floor, as in the house's 3D model: the rooms and the furniture from the house3d plan server (cached - it works without the network too), the Home Assistant devices where they are - lights (in their own colour), sockets and relays, curtains, the gate, the roller screen, the projector (its beam on the screen while it is on; its several HA entities act as one), the soundbar, the smart speaker, the TV, climate, temperatures, motion and door sensors, the batteries in the server room (charge, charging / discharging) and the grid's inlet (on / off) - the Deye inverter's sensors found by themselves, as in 3D; an energy card with the charge over 24 hours; a room glows while a light in it is on; each kind of device has its own shape and colour, as in 3D: a track light - a bar, ceiling spots - a row of dots, a chandelier, a ceiling dome, WLED - parallel strips in its colour, the speaker - a «0» on its side, the projector with its lens towards the screen, the screen - a white cylinder, a motion sensor - an eye, a reed switch - two halves, a socket, the coffee machine. A room first: arrows - the room that way, Enter - into it (drawn bigger), Space - all its lights; in the room arrows or Tab - a device, Space - the action (the speaker - as a tap in 3D: pause / again / says the time / the radio), + / - - brightness, volume, position, Esc - out of the room, Enter - the device's card: brightness, colour, source, sound mode, volume, radio stations, «Сказати час» (say the time) and «Сказати…» (a phrase typed on the keyboard, Ukrainian / English, spoken by HA on the speaker), the sensors' last 24 hours, the weather board with the pressure and tomorrow's forecast. Gates, doors and locks only after a «Так / Ні» (yes / no) question. HA directly over its WebSocket API (our own client on the standard library), the address and the token in `~/.config/lcdtoy/house.env` (an example: `config/house.env.example`; the token from a separate HA user without admin rights) |
| ![startrader](docs/gif-picocalc/startrader.gif) | ![startrader demo](docs/gif-picocalc/startrader-demo.gif) | ![bluetooth](docs/gif-picocalc/bluetooth.gif) | ![house](docs/gif-picocalc/house.gif) |

*(GIFs recorded 1:1 from the PicoCalc framebuffer, 320×320, with `tools/record_gif.py`; SERIAL with `tools/serial_gif.py`: the real app on the PicoCalc, scripted keys and a pretend machine, `tools/fake_grbl.py`.)*

The same apps on a PicoCalc with a Zero 2 W running Raspberry Pi OS **Trixie** Lite (32-bit):

- **320×320 display** (ST7365P, the same `panel-mipi-dbi` driver). The games still work in a
  128×128 coordinate space and `app/lcd.py` draws everything at the native resolution: rects,
  lines, circles and fonts are multiplied by `lcd.S` = 2.5, so text and graphics are sharp, not
  upscaled. Nothing changes on the HAT (S = 1).
- **The PicoCalc keyboard** (`picocalc_kbd` driver) works like any keyboard: arrows, Enter, Esc,
  digits. On-screen hints say "Enter / 2 / Esc" instead of "PRESS / KEY2 / KEY3".
  **CapsLock switches the layout US ↔ UA** in the console and the AI chat (Caps LED = UA,
  Shift+CapsLock is the real Caps Lock).
  The driver's mouse mode (Right Shift - the arrows move a pointer and "die" for programs) is turned
  off by `install.sh`: the patch [`picocalc_kbd-nomouse.patch`](config/picocalc/picocalc_kbd-nomouse.patch)
  adds a `mouse` parameter (0 by default; `echo 1 | sudo tee /sys/module/picocalc_kbd/parameters/mouse`
  brings it back), and Right Shift becomes an ordinary Shift.
  Without the patch (the old driver) Right Shift turns the mouse mode on and the arrows stop reaching
  programs - press it again then. Run in Doom with left Shift.
- **Sound** - PWM on GPIO 12/13 (`dtoverlay=audremap,pins_12_13`) to the PicoCalc speakers: effects
  in Pong, Tetris, poker, chess, Preferans and the menu; the **SOUND** menu item turns them on/off,
  volume is `LCD_VOLUME` in `/etc/default/lcd-toy`. Doom is built with sound via SDL2_mixer.
- **Doom** shows its 320×200 frame 1:1 (no downscaling), centred.
- **AI chat** runs on tty7 with the Terminus Bold 8×16 font (40×20 characters) and a brighter console palette.
- **PYTHON / BASIC / EDIT** - console tools on tty7 with the Terminus 12×6 font (53×26 characters),
  back to the menu on exit:
  - **PYTHON** - [bpython](https://bpython-interpreter.org/): a REPL with highlighting, hints and completion,
    working directory `~/code`; exit with Ctrl+D;
  - **BASIC** - [MMBasic for Linux](https://github.com/thwill1000/mmb4l), the BASIC of the PicoCalc's own
    PicoMite firmware, directory `~/basic`; `EDIT` opens nano with MMBasic highlighting; exit with `QUIT`;
  - **EDIT** - the [micro](https://micro-editor.github.io/) editor (Ctrl+S, Ctrl+Q, Ctrl+O to open a file),
    `~/code/scratch.py` by default.
- **Consoles:** the menu runs on tty8 in graphics mode (so the kernel draws nothing over it),
  **CONSOLE** shows the normal auto-login tty1, `lcdmenu` brings the menu back. There is no HDMI
  item - it only appears where an HDMI framebuffer exists.

### Installing on the PicoCalc

1. Raspberry Pi OS Trixie Lite 32-bit, display and keyboard as in Steps 4-5 of
   [picocalc_trixie](https://github.com/ironat/picocalc_trixie) (`picomipi.bin`, `picocalc_kbd`).
2. Then:

```bash
git clone https://github.com/iyalosovetsky/pico2w-toy.git
cd pico2w-toy
./install.sh --device=picocalc   # --no-doom: skip Doom
```

`install.sh` checks the display and keyboard, installs the packages (including SDL2 for Doom
sound), adds audio to `config.txt`, installs `/etc/asound.conf` (PWM output) and
`/etc/default/lcd-toy`, builds Doom and enables the services. What `config.txt` needs is in
[`config/picocalc/boot-config.txt`](config/picocalc/boot-config.txt).

### PicoCalc sound gotchas

- **No `dmix`:** on the bcm2835 card it hangs when the device is closed, so `/etc/asound.conf`
  uses direct access (`plug` → `hw:Headphones`) and the menu releases the sound while a game runs.
- **Don't kill a process with sound open:** if it is killed while the device is open, the
  `bcm2835-audio` driver takes minutes to close it ("failed to close VCHI service connection").
  Every app exits normally on SIGTERM, Doom too (its own handler → `I_Quit()`).
- **A 2048-sample buffer at 44100 Hz:** with smaller buffers Python can't keep up and underruns.

### Back cover for the Zero 2 W

![PicoCalc back cover for the Zero 2 W](docs/picocalc-back.png)

A 172×103×20 mm PicoCalc back cover for the zero mod (a Zero 2 W instead of the Pico):

| File | What it is |
|---|---|
| [`case/myPicoCalcZero2wV2.FCStd`](case/myPicoCalcZero2wV2.FCStd) | FreeCAD model (body `backCase`) |
| [`case/picocalc-zero2w-back.stl`](case/picocalc-zero2w-back.stl) | STL for printing (exported from the model, 0.02 mm deflection) |

## 1. Description

| Menu item | What it is |
|---|---|
| **PONG** | Pong against the computer, 3 difficulty levels, first to 7 |
| **TETRIS** | 10×20 Tetris: ghost piece, wall kicks, 7-bag, levels, saved high score |
| **POKER** | Heads-up Texas Hold'em vs. a Monte-Carlo AI, rising blinds |
| **CHESS** | Chess vs. Stockfish 15 (8 levels), undo, promotion choice, auto-saved game |
| **PREFERANS** | Preferans (Russian whist) against two computer players: Sochi (default) or Leningrad rules, chosen when a new pulka starts, pulka to 20, auto-saved. Engine and AI: [Python Pref](https://python-pref.sourceforge.io/index_ru.html) (the same one that ran on Nokia/Symbian), ported to Python 3 |
| **BOOKS** | EPUB / FB2 / TXT (also zipped) and PDF reader for the `~/books` folder: images, contents, font size, light/dark theme; PDF as zoomed page fragments with smooth scrolling; the position in every book is saved. Network OPDS catalogs (Calibre-Web and the like, `~/.config/lcdtoy/opds.json`): sections, search, a book downloaded into `~/books` (the login is asked for on the device); the place shared with the browser, the phone and Kira (calibre-reader) |
| **DOOM** | Doom (shareware episode 1) via [doomgeneric](https://github.com/ozkl/doomgeneric), downscaled to 128×80 |
| **STAR TRADER** | A space trader in the spirit of the old 8-bit classic, with our own ships and tables: 3D flight (solid models or the classic green wireframe), docking by hand or by the autopilot to a waltz, a market of 16 goods, 8 galaxies of 256 systems, hyperspace and the jump drive, fights with pirates (packs with a leader, bounty hunters, chases, escape capsules), police and customs, equipment, ranks, missions, the target (t: a hologram, the hull, a scan - the pilot, the rank, the status, the bounty; a canister's goods), the commander's status with the rank's insignia and 10 medals, the sounds synthesized in numpy; F1 - help; D on the title - the demo (the game plays itself; also the menu's screensaver). Bluetooth gamepads work (the stick flies, the triggers set the speed) |
| **GENERATOR** | Signal generator on a separate board (PicoCalc, over the UART or USB): shape (square, sine, triangle, saw), frequency, duty cycle, on/off, and a voltmeter and an oscilloscope on the ADC, a logic analyzer, an I2C / SPI / UART decoder and a display tester on J703; the board's LED shows the duty and the frequency - see [generator](#picocalc-components) |
| **CALC** | Calculator on top of [calc](http://www.isthe.com/chongo/tech/comp/calc/) (apcalc): arbitrary precision, matrices, your own functions (`define`), one session for the whole run; plots: `plot sin(x), -5, 5`, `plot V` (a vector), `heat A` (a matrix as a heat map), `plot3d A` and `plot3d sin(x)*cos(y), -3, 3` (a surface rotated with the arrows). F1 - help with examples, Enter puts one in the line; on the HAT without a keyboard: examples on KEY1 / KEY2 |
| **SERIAL** | A pendant and a CAM for grblHAL - **[the guide](docs/SERIAL.en.md)**. A terminal for serial devices, made for grblHAL: ttyACM / ttyUSB / a choice, two panes (commands with 1-2 answer lines, and the full output - hideable), the grbl status line, real-time commands, explained error / alarm codes, G-code from ~/gcode - all at once or step by step, pause / stop; a pendant mode: work and machine coordinates, jogging by step or held, zeroing axes, spindle, a software emergency stop, feed / rapid / spindle overrides, the active inputs (limits, probe, door); profiles "3D scanner" (USB: a pendant for Y + the rotary table M102-M104 + the ST3215 servo M101, a scan wizard that writes G-code) and "CNC" (grblHAL telnet); the toolpath (XY / XZ, the done part green; a cross-hair on the path and a G-code window, Tab between them - a move and its line light up; runs from there - from the start or from any line, with the modes, spindle and position restored, progress shown), the file's bounds and whether they fit the travel, an outline, progress with the time left; the $-settings with the firmware's names and descriptions, save / restore; a keyboard shape editor (circle, ellipse, rectangle sharp or rounded, arc, line; exact numbers, depth in several passes and per figure, tool compensation, pockets, arrays of figures (an array of holes in one key); drawings as SVG, saved by themselves, SVG import from Inkscape - curves become outlines, cut outside / inside / as a pocket; text to engrave in a rectangle at any angle or along an arc / circle, filled, on the line, outside or inside) with G-code next to them, viewed and run at once; Backspace - $X; hands the port to minicom |
| **RADIO** | Internet radio (PicoCalc, speaker): stations from radio-browser.info - favourites, popular Ukrainian ones, genres, search; the song title from the stream (ICY), ffmpeg decodes MP3 / AAC / OGG / HLS, reconnects, volume |
| **SYNTH** | Synthesizer (PicoCalc, speaker): piano, electric piano, organ, violin, strings, trumpet, flute, clarinet, xylophone, marimba, bells, guitar, bass, synth, drums - sounds synthesized with numpy; polyphonic, tracker-style keys (z..m, q..u), a rhythm machine (rock, disco, hip-hop, funk, bossa nova, reggae, waltz, march) |
| **SCREENSAVER** | A screensaver with the animations of our Raspberry Pi Pico W DVI LCD dashboard ([pico-dvi-python](https://github.com/iyalosovetsky/pico-dvi-python)): a Julia set, a plasma, a lava lamp, ripples, a kaleidoscope flower (2.5 minutes each at half the dashboard's pace, the same formulas and palettes, numpy) and a clock with the date at the bottom; starts by itself after 3 minutes without a key in the menu (`~/.config/lcdtoy/screensaver` - seconds, 0 - never), taking 5-minute turns with the STAR TRADER demo, any key - back |
| **SDR** | A receiver on an RTL-SDR stick (RTL2832U on USB, tested with the RTL-SDR Blog V4, 0.5 - 1766 MHz): spectrum and waterfall, WFM / NFM / AM / USB / LSB to the speaker, squelch, station memory, frequency typed in digits, a 2 MHz overview. `rtl_tcp` + numpy DSP. The GIF: USB at 7.499 MHz, the carrier of a 7.5 MHz square from GENERATOR (switched off - gone from the waterfall), then the 2 MHz overview |
| **FLIPPER** | Scanning with a Flipper Zero on USB through its CLI, receive only: Sub-GHz (decoded protocols on a chosen frequency, e.g. "KeeLoq 64bit · AN-Motors · btn 8"), IR remotes, RFID 125 kHz, NFC - a timestamped list |
| **ДІМ** (HOME) | The house plan from above, floor by floor, with the Home Assistant devices on it: the rooms from the house3d plan server (the same plan as the house's 3D model; cached - it works without the network too), the devices where they are (lights, sockets and relays, curtains, the projector screen and the gate, media, climate, temperatures, motion and door sensors), a room glows while a light in it is on. Arrows - a room, Enter - into it (it gets bigger), there arrows / Tab - a device, Space - on / off, open / close, pause, + / - - brightness, volume, position, Enter - details, Esc - back to the rooms; Space on a room - all its lights; Tab / 0-3 - the floor; [ / ] - turn the floor (in a room - the room) by 90°, kept for the next start. Gates, doors and locks only after a «Так / Ні» (yes / no) question. HA directly over its WebSocket API (our own client on the standard library), the address and the token in `~/.config/lcdtoy/house.env` (an example: `config/house.env.example`; the token from a separate HA user without admin rights) |
| **BLUETOOTH** | Gamepads and other Bluetooth devices: search, pairing (trusted and connected), disconnecting, forgetting; each device keeps its own list. Gamepads are named by their USB ids (a DualSense and a DualShock 4 both call themselves "Wireless Controller"). Unblocks Bluetooth if rfkill has it off |
| **AI CHAT** | Chat with an LLM (llama.cpp / any OpenAI-compatible server) on the text console, US/UA keyboard. Servers are in `~/.config/lcdtoy/ai-chat.json` (url, token, model), `/provider NAME` switches; the menu shows the current one |
| **CONSOLE** | Leaves the menu and opens a text console with login on the LCD (tty7); `lcdmenu` brings the menu back |
| **HDMI** | Lends the USB keyboard to the console on the monitor (tty1); the HAT buttons stay with the menu, KEY3 takes the keyboard back |
| **POWER OFF** | Clean shutdown, with confirmation |

How the pieces fit together:

- **Display** - the kernel's [panel-mipi-dbi](https://github.com/notro/panel-mipi-dbi/wiki) DRM driver
  drives the ST7735S over SPI and exposes it as `/dev/fb0` (no `fbcp`, which doesn't work under KMS on
  Bookworm). Its init sequence is `/lib/firmware/waveshare144.bin`, generated by `firmware/mkpanel.py`.
- **Buttons** - the `gpio-key` overlay turns the joystick and KEY1-3 into ordinary keyboard keys
  (arrows, Enter, 1/2/3), so they work everywhere, including the text console.
- **Apps** - pygame draws into an off-screen 128×128 surface, `app/lcd.py` converts it to RGB565 and
  writes it to the framebuffer, and turns HAT buttons and any USB keyboard (hot-plugged too) into
  pygame key events.
- **HDMI** - a normal Linux console (tty1 with login). The LCD has its own console, tty7 (`fbcon=map`),
  so a monitor and the LCD work at the same time. While the menu or a game runs it grabs the buttons and
  keyboards (`EVIOCGRAB`) so key presses don't also land in the HDMI console. To type on the monitor, use the
  **HDMI** menu item.
- **Menu** - `lcd-menu.service` starts at boot; games run as its child processes and return to it.
  The AI chat runs on tty7 (the LCD console) through its own service so it gets a real terminal (line editing, Cyrillic).

### Project files

| File / folder | Purpose |
|---|---|
| `install.sh` | One-shot installer (packages, driver, fonts, services) for the HAT or the PicoCalc |
| `app/lcd.py` | Shared display + input layer for all pygame apps (from a keyboard also characters with Shift / Caps Lock, US) |
| `app/menu.py`, `app/menufolders.py` | Launcher menu: folders as icons on the left (Favourites, Games, Tools, System, Other), the folder's items on the right; the programs run often come into Favourites by themselves (staying in their own folders too); a long OK press - move the item to a folder, create / rename / remove a folder (`~/.config/lcdtoy/menu-folders.json`) |
| `app/pong.py`, `app/tetris.py`, `app/poker.py`, `app/chessgame.py` | The games |
| `app/preferans.py` | 128×128 Preferans front-end for the PyPref engine |
| `app/reader.py`, `app/books.py`, `app/pdfdoc.py` | The reader: UI, EPUB / FB2 / TXT / ZIP parsing (FB2 and TXT in any encoding), PDF pages via `pdftoppm` |
| `app/prefgame/` | [Python Pref](https://sourceforge.net/projects/python-pref/) 2.34 engine and AI, ported to Python 3 (GPL-3.0) |
| `app/siggen.py`, `app/uartproto.py` | GENERATOR: generator, voltmeter, oscilloscope, logic analyzer, decoder, UART tester (protocols and checksums - `uartproto.py`), display tester; the board's firmware - `tools/siggen/` |
| `app/screensaver.py` | SCREENSAVER: the Pico W DVI dashboard's animations (Julia, plasma, lava lamp, ripples, flower) in numpy, a clock with the date |
| `app/serialterm.py` | SERIAL: the serial port (termios) or grblHAL telnet, profiles, answers and status reports, G-code streaming "a line - ok", the CNC and scanner pendants, the $-settings, the scan wizard |
| `app/shapeedit.py` | SERIAL: the shape editor - geometry, tool compensation, G-code in passes, drawings as SVG (plain foreign SVGs read too), autosave |
| `app/svgimport.py` | SERIAL: SVG import for the shape editor - units and viewBox, transforms, paths (M L H V C S Q T A Z) as chords |
| `app/textcut.py` | SERIAL: text in the shape editor - DejaVu glyph outlines (fontTools), fitting into a frame and turning, ring fill and outline offsets (pyclipper) |
| `app/gcodeinfo.py` | SERIAL: G-code analysis - toolpath segments (G2 / G3 arcs as chords), bounds, length, an estimated time, does it fit the travel ($130-$132) |
| `app/radio.py` | RADIO: the radio-browser.info API, reading the stream with ICY metadata, ffmpeg -> ALSA, volume through `amixer` |
| `app/synth.py` | SYNTH: instrument and drum synthesis (additive, FM, Karplus-Strong, noise), pygame mixer, the rhythm machine on its own thread |
| `app/sdr.py` | SDR: `rtl_tcp` in the background, numpy DSP (filters, WFM / NFM / AM / SSB demodulators), spectrum and waterfall, sound through `aplay` |
| `app/startrader.py`, `app/stargfx.py`, `app/stargalaxy.py`, `app/starmusic.py`, `app/starmedals.py` | STAR TRADER: the game and its screens; the 3D renderer (models, planets, station, dashboard); the galaxies and markets; the synthesized sounds and waltz; the rank insignia, medals and pictograms |
| `app/house.py`, `app/hawire.py` | ДІМ: the plan screen, the icons, the details and the confirmation; the plan from the house3d server and its cache, the WebSocket client and the Home Assistant API (states, areas, `subscribe_entities`, `call_service`), the devices placed as in the 3D model (`js/devices.js`) |
| `app/bluetooth.py` | BLUETOOTH: `bluetoothctl` (agent, search, pairing), the device lists, gamepad names from the Modalias |
| `app/flipper.py` | FLIPPER: the Flipper Zero CLI over its USB serial port, the receive commands `subghz rx` / `ir rx` / `rfid read` / `nfc scanner`, grouping and showing the results |
| `app/calcpad.py` | Calculator: a `calc -q -p` session in a pipe, 2D plots / heat map / 3D surface |
| `app/ai_chat.py` | Streaming chat client for a llama.cpp / OpenAI-compatible server |
| `app/demo.py` | Minimal pygame example: draw something, read the buttons |
| `app/term.sh` | Starts the PicoCalc console tools: PYTHON (bpython), BASIC (MMBasic), EDIT (micro) |
| `doom/doomgeneric_lcd.c` | doomgeneric backend: 320×200 → 128×80 box-filtered RGB565, HAT buttons + keyboard |
| `doom/Makefile.lcd`, `doom/build.sh` | Builds `app/doom/doomlcd` from a pinned doomgeneric revision |
| `firmware/mkpanel.py` | Generates the panel init file (`waveshare144.bin`, prebuilt copy included) |
| `fonts/` | Console fonts 5×7 (console, 25×18 chars) and 6×10 (AI chat, 21×12) + `build-fonts.sh` |
| `config/` | Everything that goes into the system: `hat/`, `picocalc/` and shared - see [Configuration](#6-configuration) |
| `tools/` | `vkeys.py` virtual keyboard, `snap.py` screenshot, `record_gif.py` GIF recorder, `serial_gif.py` + `fake_grbl.py` SERIAL's GIFs, `fake_ha.py` a pretend Home Assistant for ДІМ (the entities from the house plan) |
| `case/` | Case: FreeCAD model (`pico-toy.FCStd`) and STL files for printing |
| `docs/` | GIFs, photos, wiring diagram, case preview |

## 2. Controls

| Action | HAT | USB keyboard |
|---|---|---|
| Move / select | joystick | arrows |
| Confirm / start | joystick press or KEY1 | Enter / Space |
| Secondary action (pause, difficulty, all-in, game menu) | KEY2 | 2 |
| Back to the menu | KEY3 | Esc |
| Help for the selected main-menu item (controls, commands) | KEY1 | F1 |
| Menu folder (previous / next) | joystick ← / → | ← / → or Tab |
| Find an item in every folder | - | type letters it has in that order, not necessarily together (BK - BOOKS); the most run first (Backspace - erase, Esc - leave the search) |
| Folder actions: move the item to a folder, create, rename, remove (its items go to "Other") | hold the joystick press | hold Enter |

Per game:

| App | Controls |
|---|---|
| Pong | up/down - paddle, Enter - start/pause, 2 - difficulty |
| Tetris | ←/→ move, ↓ soft drop, ↑ or Enter rotate, KEY1/Space hard drop, 2 pause |
| Poker | ←/→ choose FOLD / CHECK-CALL / BET-RAISE, ↑/↓ bet size, 2 - all-in amount |
| Chess | joystick moves the cursor, Enter picks up / drops a piece, 2 - menu (undo, new game) |
| Preferans | ←/→ card or bid, ↑/↓ bid one level up / down, Enter confirms; when discarding Enter puts a card aside, ↓ takes it back, Enter again discards; 2 - score sheet |
| Books | ←/→ (↑/↓, PgUp/PgDn, Space) pages, KEY2 / 2 / Tab menu (contents, font, theme), KEY3 / Esc back to the library; keyboard + / - font size, Home / End chapter start / end. PDF: ↑/↓ page, ←/→ fragments, + / - (KEY1 / KEY2) zoom, Enter / press smooth scrolling with the arrows, Esc / KEY3 back to the fragments |
| Doom | HAT: joystick move, press fire (+Enter), KEY1 use (+"y"), KEY2 next weapon, KEY3 menu. Keyboard: arrows, Enter or Ctrl fire (Enter selects in menus), Space use, Alt strafe, left Shift run, 1-7 weapons, Tab map, Esc menu |
| AI chat | type and Enter; `/new`, `/think` (toggle model reasoning), `/quit` or Ctrl+D; Ctrl+C stops an answer; Alt+Shift switches US/UA |

## 3. Component list

| Component | Photo | Description | Docs / shop |
|---|---|---|---|
| **Raspberry Pi Zero 2 W** | <img src="https://arduino.ua/products_pictures/usa146/large_usa146-1.jpg" width="200"> | Quad-core Cortex-A53, 512 MB RAM, Wi-Fi/BT | [arduino.ua](https://arduino.ua/prod6668-raspberry-pi-zero-2-w), [raspberrypi.com](https://www.raspberrypi.com/products/raspberry-pi-zero-2-w/) |
| **Waveshare 1.44" LCD HAT** | <img src="https://www.waveshare.com/media/catalog/product/cache/1/image/800x800/9df78eab33525d08d6e5fb8d27136e95/1/_/1.44inch-lcd-hat-1.jpg" width="200"> | ST7735S 128×128 SPI display, 5-way joystick, 3 buttons | [Waveshare Wiki](https://www.waveshare.com/wiki/1.44inch_LCD_HAT), [shop](https://www.waveshare.com/1.44inch-lcd-hat.htm) |
| **Waveshare USB HUB HAT (B)** | <img src="https://www.waveshare.com/media/catalog/product/cache/1/image/800x800/9df78eab33525d08d6e5fb8d27136e95/u/s/usb-hub-hat-b-1_2.jpg" width="200"> | 4× USB-A hub for the Zero, connects through pogo pins under the board, onboard USB-UART | [Waveshare Wiki](https://www.waveshare.com/wiki/USB_HUB_HAT_(B)), [shop](https://www.waveshare.com/usb-hub-hat-b.htm) |
| **Li-Po 2000 mAh 103450** | <img src="https://arduino.ua/products_pictures/usa231/large_rac139_1.jpg" width="200"> | 1S 3.7 V flat cell, 34×50×10 mm, with protection board | [arduino.ua](https://arduino.ua/prod3075-akkymylyator-li-po-2000mach-3-7v-formata-103450) |
| **Type-C charger + 9 V boost** | <img src="https://content2.rozetka.com.ua/goods/images/big/650937112.jpg" width="200"> | Mini power module (made for multimeters): charges the cell over USB-C, outputs 9 V | [Rozetka](https://rozetka.com.ua/ua/573636100/p573636100/) |
| **CA-1235 step-down** | <img src="https://gadgetpcb.com/wp-content/uploads/ca-1235-dc-dc-step-down-buck-converter.webp" width="200"> | MP1495 buck converter, 5-16 V in, selectable 1.25-5 V out, 3 A - set to 5 V | [example listing](https://www.aliexpress.us/item/3256802445813752.html) |
| **Mini keyboard** | <img src="docs/keyboard.jpg" width="160"> | Wireless mini keyboard with touchpad (Rii i8 type), 2.4 GHz USB dongle in the hub; any USB keyboard works | — |

### PicoCalc components

| Component | Photo | Description | Docs / shop |
|---|---|---|---|
| **ClockworkPi PicoCalc** | <img src="docs/picocalc.jpg" width="200"> | Pocket computer: 320×320 screen, keyboard, speakers, battery bay; the Zero 2 W replaces the Pico (zero mod) | [clockworkpi.com](https://www.clockworkpi.com/picocalc) |
| **Raspberry Pi Zero 2 W** | <img src="https://arduino.ua/products_pictures/usa146/large_usa146-1.jpg" width="200"> | The same Zero 2 W as in the HAT build | [raspberrypi.com](https://www.raspberrypi.com/products/raspberry-pi-zero-2-w/) |
| **Pololu U3V40F5** | <img src="https://arduino.ua/products_pictures/usa138/large_USA138-8.jpg" width="200"> | 5 V step-up DC-DC converter: 1.3-5 V in (starts from 2.7 V), up to 4 A input current, 15×15 mm | [arduino.ua](https://arduino.ua/prod5037-povishaushhii-dc-dc-preobrazovatel-5v-u3v40f5-ot-pololu), [pololu.com](https://www.pololu.com/product/4012) |
| **USB 2.0 Hub module FE1.1S** | <img src="https://images.prom.ua/7505726655_w640_h640_modul-usb-20.jpg" width="200"> | 1→4 port USB hub on the FE1.1S | [ekran.in.ua](https://ekran.in.ua/ua/p3100872448-modul-usb-hub.html) |
| **Pimoroni Tiny 2350** | <img src="https://cdn.shopify.com/s/files/1/0174/1800/files/tiny2350-oak-1.jpg?v=1723049735" width="200"> | RP2350A (2 cores 150 MHz, PIO, DMA), 520 KB SRAM, 4 MB flash, 12 GPIO (4 ADC), RGB LED, USB Type-C - the signal generator, voltmeter and oscilloscope board | [pimoroni.com](https://shop.pimoroni.com/products/tiny-2350) |

**UART to the Tiny 2350.** On the Zero this is the default UART `/dev/serial0` (the mini UART `ttyS0`; Bluetooth keeps the
PL011). `install.sh --device=picocalc` enables it (`enable_uart=1` in `config.txt`) and takes the
`console=serial0,115200` login console out of `cmdline.txt`, so programs can use the port.

**Signal generator** ([`tools/siggen/`](tools/siggen)) - a Pimoroni Tiny 2350 running MicroPython
([`rp2350.py`](tools/siggen/rp2350.py)), connected to the Zero over the UART (`/dev/serial0`) or USB
(`/dev/ttyACM*`; the command and the app find where it answers). Shapes: square with duty, sine,
triangle, saw; output **GP6**. The RP2350 has no DAC, so the analog wave comes after an RC low-pass on
the output.

Square - hardware PWM, 10 Hz - 10 MHz (below that through DMA, from 1 Hz); sine, triangle and saw -
1 Hz - 20 kHz: a 586 kHz 8-bit PWM whose duty a DMA channel takes from the wave table, paced by a
DMA timer (150 MHz·X/Y) - the frequency is exact and the CPU is free. Filter e.g. 1 kOhm + 4.7 nF.
Pins - see the table below. The RGB LED (GP18-20) shows the frequency as colour and the duty as
brightness. On the RP2350A GP16-31 share PWM slices with GP0-15 (the LED is on slices 1 and 2), so
the output is on GP6 (slice 3).

**Tiny 2350 wiring in the PicoCalc.** The UART goes to the Zero, the rest to the PicoCalc's external
header **J703**. The header is on the **left** side of the case (looking at the screen), level with the screen: the
upper of two rows of 8 (the lower one is J702: the mainboard's UART0/UART1/USB); pin 1 (3V3_OUT) is the
top one, pin 8 (GND) the bottom one (from the silkscreen of the mainboard V2.0 Gerbers). Its lines come from the mainboard's Pico socket (RP2040 GPIO and Pico pin numbers
from the [PicoCalc V2.0 schematic](https://github.com/clockworkpi/PicoCalc/blob/master/clockwork_Mainboard_V2.0_Schematic.pdf));
in the zero mod they are not wired to the Zero (check with a meter in your build).

| Tiny 2350 | To | Ribbon wire | RP2040 (Pico) on the PicoCalc schematic | Use |
|---|---|---|---|---|
| GP0 (UART0 TX) | Zero GPIO 15 / RXD, pin 10 | — | — | UART to the Zero (`/dev/serial0`) |
| GP1 (UART0 RX) | Zero GPIO 14 / TXD, pin 8 | — | — | UART to the Zero |
| GND | Zero GND, pin 6 | — | — | common ground |
| 5V (VBUS) | 5 V from the Pololu U3V40F5 | — | — | power |
| USB-C | port 3 of the FE1.1S USB hub | — | — | USB (`/dev/ttyACM0`): program uploads, a spare link |
| — | J703.1 | red | 3V3_OUT - the Pico board's 3.3 V output (pin 36) | 3.3 V - here the Pico socket's pin 36 is wired to the Zero's 3.3 V (see below) |
| **GP6** | J703.2 | orange | **GP2**, pin 4 (J302) · PSRAM SIO0 | generator output |
| GP3 | J703.3 | yellow | **GP3**, pin 5 (J302) · PSRAM SIO1 | SPI0 TX (MOSI) |
| GP4 | J703.4 | green | **GP4**, pin 6 (J302) · PSRAM SIO2 | SPI0 RX (MISO) / I2C0 SDA / UART1 TX |
| GP5 | J703.5 | blue | **GP5**, pin 7 (J302) · PSRAM SIO3 | SPI0 CS / I2C0 SCL / UART1 RX |
| GP2 | J703.6 | violet | **GP21**, pin 27 (J301) · PSRAM SCLK | SPI0 SCK |
| GP26 | J703.7 | grey | **GP28**, pin 34 (J301) | ADC, 0-3.3 V |
| GND | J703.8 | white | GND | ground |

The colours are a standard ribbon cable's: 1 red, 2 orange, 3 yellow, 4 green, 5 blue, 6 violet, 7 grey,
8 white; the pins of the J703 strip at the bottom of the GENERATOR screens are drawn the same way.


The mainboard's PSRAM (U301) sits on GP2-GP5 and GP21; its chip enable is GP20 (pin 26) with a 10 kOhm
pull-up to 3.3 V, so while GP20 is left unconnected the PSRAM is inactive and stays off the lines.
3.3 V logic only; 100-220 Ohm series resistors on the J703 signal lines are a good idea. PIO can
re-assign any of the lines (I2S, UART, 1-Wire…).

**J703.1 - 3.3 V from the Zero.** On the PicoCalc schematic it is the Pico board's 3V3_OUT (socket
pin 36), so in the zero mod it has to be wired to the Zero's 3.3 V (pin 1 or 17) - done in this build,
and J703.1 gives 3.3 V from the Zero (go easy on the load - it is the Zero's own 3.3 V rail). Without
that wire nothing powers the line: only pull-ups hang on it (R303/R304 4.7 kOhm on the keyboard I2C,
R302 10 kOhm on the PSRAM CE), and through the keyboard I2C it is back-fed to ~2.4 V.

Power: the Pico socket's VSYS (pin 39) → Pololu U3V40F5 step-up → 5 V to the Zero (pin 2/4), the
FE1.1S USB hub and the Tiny 2350's 5V pin; the hub is on the Zero's USB, port 1 has the keyboard receiver, port 3 the Tiny 2350.

![Wiring: Zero 2 W, Tiny 2350, Pololu, USB hub and the PicoCalc's J703](docs/wiring-picocalc.svg)

The GENERATOR menu item has more modes (the first row, "Mode"). The voltmeter and the
oscilloscope are on the board's ADC input (J703.7):
- **voltmeter** - the voltage, min / max and a 10 s graph;
- **oscilloscope** (RP2350) - 256 points per sweep, 100 us to 50 ms per division, rising-edge trigger
  through a set level, frequency and peak-to-peak, pause. The ADC runs at ~500 k conversions/s and each
  point is the mean of the conversions in its interval ("high-res"), so the sine / triangle PWM shows as
  the wave even without the RC filter.

and the **logic analyzer** - the six J703 lines (2-7 = GP6 GP3 GP4 GP5 GP2 GP26, J703.2 being the
generator's own output): an RP2350 PIO state machine samples all GPIO every tick and DMA stores them
(up to 26 M samples/s; in the **fast mode** the board runs at 250 / 300 / 200 MHz for the capture - up
to 125 / 150 / 100 M samples/s; above 260 MHz the QSPI flash divider goes to 3, keeping the flash
within ~133 MHz), 512 samples per sweep, 0.5 us to 20 ms per division, rising-edge trigger on a
chosen line, its frequency and duty, pause; and the **I2C / SPI / UART decoder** - the board waits for
the protocol's first edge, captures 32768 samples with the same PIO + DMA and decodes them itself:
UART 8N1 (RX - J703.4), I2C (SDA - J703.4, SCL - J703.5: START, address R/W, bytes, ACK/NACK, STOP),
SPI modes 0-3 (SCK .6, MOSI .3, MISO .4, CS .5). The "test" source makes the board send its own
traffic with its hardware UART / I2C / SPI on the same lines.

**UART tester** - the board sends a frame with its hardware UART1 on J703.4 (TX) and reads the reply
from J703.5 (RX) until the line is quiet for ~4 characters. The frame is typed in hex (`05 00 06`) or
as text in quotes (`"AT\r\n" 0D 0A`); the checksum (and a header with the length) is added by the app
([`app/uartproto.py`](app/uartproto.py)); in the reply it is checked (✓ / ✗) and the fields are decoded:

| Protocol | Typed | Sent | Default |
|---|---|---|---|
| TMC2209 | addr reg [4 bytes - write] | `05 addr reg … CRC8` (0x07, LSB first) | 115200, 1-wire |
| Feetech SCS/STS (ST3215, SC09) | ID instr params | `FF FF ID LEN … ~sum` | 1 Mbaud, 1-wire |
| Modbus RTU (and Huanyang VFDs) | addr function data | `… CRC16` (low byte first) | 9600 8N1 |
| CRSF | type data | `C8 LEN type … CRC8` (0xD5) | 420000 |
| DDSM210 / DDSM115 (Waveshare) | up to 9 bytes | byte 10 - CRC-8/MAXIM | 115200 |
| Dynamixel 2.0 | ID instr params | `FF FF FD 00 ID LEN … CRC16` (0x8005) | 57600, 1-wire |
| NMEA | text | `$text*XX\r\n` | 9600 |
| SUM8, XOR8, CRC-8, CRC-8/MAXIM, CRC-16/MODBUS, CRC-16/XMODEM, none | data | data + sum | 115200 |

"1-wire" is for half-duplex buses (TMC2209 PDN_UART, servos): TX through 1 kOhm to the line, RX straight
on it; the board drops its own echo. Formats 8N1 / 8E1 / 8O1 / 8N2 / 8E2 and inverted levels; RS-485
through a transceiver. From the console: `siggen uart 115200 half 05 00 06 6F` (a ready frame, no sum added).

<img src="docs/picocalc-display-test.jpg" width="360" alt="Display test: a GMT147 (ST7789V3 172x320) on the PicoCalc's J703">

*Display test: a GMT147SPI module (ST7789V3, 172x320) on the J703 ribbon, the "grid" picture.*

**Display tester** - the board sets up a display and draws test pictures: colours, bars, a grid with a
border and coloured corners (shows window offset errors, which differ between ST7789 versions) and text.
SPI: ST7789 240x240, 240x320, 240x280 (V2), 135x240, 170x320 and 172x320 (V3), ILI9341, ILI9488 (RGB666),
Waveshare 7.5" e-Paper V2 (800x480), WeAct 4.2" black / white / red e-Paper (SSD1683, 400x300); I2C: SSD1306 128x64 / 128x32, SH1106. Size, offsets, rotation and
backlight can be changed and saved under a name of your own as a profile (`~/.config/lcdtoy/displays.json`,
in the display list with a ★). Wiring: SCK - J703.6, MOSI - .3,
CS - .5, DC - .4, RST - .7, backlight BL - .2 (PWM, 0-100 %), e-Paper BUSY - .2; I2C SDA - .4, SCL - .5; power - J703.1 (3.3 V from the Zero) and .8.

The generator keeps running, so its output can be fed into the input to see the wave.

From the Zero: the GENERATOR menu item or the `siggen` command (installed by `install.sh`):

```bash
siggen shape sine freq 2.5k  # shape (square sine triangle saw) and frequency (Hz, k, M)
siggen shape square duty 25  # square wave, duty cycle (%)
siggen off                   # stop the output; on - start it
siggen get                   # ok board=rp2350 shape=square freq=2500 duty=25 out=on fmin=1 fmax=10000000
siggen probe                 # the board reads its output back: mean level in ten 0.1 s slices
siggen adc                   # voltages on the ADC inputs (RP2350: GP26 = J703.7, GP27-29)
siggen scope 25.6k 1.6       # one oscilloscope capture: sample rate, trigger level (V)
siggen logic 1M 0            # one logic analyzer capture: sample rate, trigger channel
siggen turbo 300             # the fast mode's clock, 150-300 MHz (200 from the console by default)
siggen logic 150M 0 turbo    # the fast mode: the turbo clock for the capture, up to half of it
siggen decode uart 9600 test # UART / I2C / SPI decoder (test - the board sends its own traffic)
siggen uart 115200 half 05 00 06 6F   # UART tester: a frame on J703.4, the reply from J703.5
siggen lcd st7789-240x240 grid   # display test: model, picture (all colors bars grid text)
siggen power                 # is the board dozing: 48 MHz after 30 s without commands, output off
siggen flash tools/siggen/rp2350.py   # update the board's program over the UART or USB
```

The first time - over USB: on the RP2350 MicroPython first (hold BOOT, plug in - an RP2350 drive shows
up, copy the UF2 from [micropython.org](https://micropython.org/download/RPI_PICO2/) onto it), then
`python3 tools/siggen/mpy_put.py /dev/ttyACM0 tools/siggen/rp2350.py:main.py`.

## 4. Wiring

![Wiring](docs/wiring.svg)

The LCD HAT uses SPI0 (CE0) plus GPIO 25/27/24 for DC/reset/backlight; the joystick and keys are on
GPIO 6, 19, 5, 26, 13, 21, 20, 16 (active-low, internal pull-ups). Nothing else needs to be wired by hand
except the power chain.

### Case

![Case](docs/case.png)

The printable case is in [`case/`](case):

| File | What it is |
|---|---|
| `pico-toy.FCStd` | FreeCAD model (V2, without the scan mesh of the device it was modelled around) |
| `pico-toy-base.stl` | Base: a 37×40×68 mm box that holds the board stack |
| `pico-toy-leftFall.stl` | Side frame, 39×40×14 mm |

The display cover is not designed yet. The STL files are exported from the FreeCAD model (0.02 mm deflection). The first version without a
case: [`docs/prototype-v1.jpg`](docs/prototype-v1.jpg).

## 5. Installation

The HAT is below; for the PicoCalc see [Installing on the PicoCalc](#installing-on-the-picocalc).
Tested on Raspbian 12 (Bookworm) armhf, kernel 6.12, on a Pi Zero 2 W.

```bash
git clone https://github.com/iyalosovetsky/pico2w-toy.git
cd pico2w-toy
./install.sh --device=hat   # without --device the device is detected (or asked)
                            # --no-doom: skip Doom, --keep-desktop: leave the desktop on,
                            # --hdmi-mode=1280x720@60: another HDMI mode
sudo reboot           # first install only: loads the display driver
```

`install.sh` is meant to be run by the normal user (with sudo) the menu should run as. It:

1. installs `python3-pygame python3-numpy python3-pil stockfish doom-wad-shareware git build-essential`;
2. puts [python-chess](https://github.com/niklasf/python-chess) into `app/vendor` (it is not in the Raspbian repo);
3. writes `/lib/firmware/waveshare144.bin` and appends `config/hat/boot-config.txt` to `/boot/firmware/config.txt`;
4. adds `video=HDMI-A-1:1920x1080@60D` to `/boot/firmware/cmdline.txt` (forces HDMI on - the Zero's kernel
   often misses the monitor even though the boot screen shows) and `fbcon=map:0000001` (tty1-6 on HDMI,
   tty7 on the LCD); installs the console fonts, sets the US+UA keyboard layout, creates `/etc/default/lcd-ai-chat`;
5. builds Doom (`doom/build.sh`);
6. installs and enables the systemd services (paths and user are filled in);
7. on a desktop image, switches boot to the console (`multi-user.target`) - the desktop would
   otherwise take over the LCD as a display.

Every system file it changes is backed up once as `<file>.bak-lcd`; it is safe to re-run.
Updating later is `git pull && ./install.sh`.

### uConsole and other desktops

On a ClockworkPi uConsole (CM5, labwc, 1280x720) the menu is an ordinary program started from a shortcut,
full screen: the menu and BOOKS as wide as the screen, the games a 720x720 square in the middle, the aquarium wide too.

```bash
sudo apt-get install -y python3-pygame python3-numpy python3-pil python3-pip stockfish apcalc \
    fonts-dejavu-core poppler-utils python3-fonttools python3-pyclipper
git clone https://github.com/iyalosovetsky/pico2w-toy.git ~/pico2w-toy
python3 -m pip install -q --target ~/pico2w-toy/app/vendor chess
mkdir -p ~/.local/share/applications ~/.config/lcdtoy
sed "s|@REPO@|$HOME/pico2w-toy|g" ~/pico2w-toy/config/uconsole/pico-toy.desktop > ~/.local/share/applications/pico-toy.desktop
cp ~/.local/share/applications/pico-toy.desktop ~/Desktop/
echo 0 > ~/.config/lcdtoy/aquarium-on-boot   # no aquarium on the first start
```

`config/uconsole/pico-toy.sh` runs the menu with `LCD_DISPLAY=full LCD_SIZE=1280x720 LCD_APP_SIZE=720x720` (another
screen - other numbers). DOOM (it draws to the LCD) and AI CHAT (a console service) are hidden there; Esc in the menu or CONSOLE (exit) quits.

## 6. Configuration

All system configuration lives in [`config/`](config): the shared `ai-chat.env` and `lcdmenu`, and the
per-device files in [`config/hat/`](config/hat) (table below) and [`config/picocalc/`](config/picocalc)
(`boot-config.txt` for reference, `keyboard` with CapsLock switching, `asound.conf`, `lcd-toy.env`,
`lcd-vt` and services for tty1/tty7/tty8).

HAT files (`config/hat/`):

| File | Installed as | What it does |
|---|---|---|
| `boot-config.txt` | appended to `/boot/firmware/config.txt` | SPI, `mipi-dbi-spi` display overlay (size, offsets, DC/RST/BL pins), `gpio-key` overlays for the 8 buttons |
| `systemd/lcd-menu.service` | `/etc/systemd/system/` | Menu at boot; closes the LCD console (tty7) and brings HDMI (tty1) to the front |
| `systemd/lcd-console.service` | `/etc/systemd/system/` | Opens the LCD console (tty7, 5×7 font) when the menu exits |
| `systemd/ai-chat.service` | `/etc/systemd/system/` | AI chat on tty7 (LCD) with the 6×10 font, returns to the menu |
| `lcdmenu` | `/usr/local/bin/` | Command to get back to the menu from the LCD console (or over SSH) |
| `keyboard` | `/etc/default/keyboard` | US + Ukrainian layouts, Alt+Shift toggles, Scroll Lock LED = UA |
| `rtl-sdr-blacklist.conf` | `/etc/modprobe.d/` | Keeps the kernel's DVB-T driver off an RTL-SDR stick (otherwise `rtl_tcp` cannot open it) |
| `rtl-sdr.rules` | `/etc/udev/rules.d/61-rtl-sdr.rules` | RTL-SDR access for the menu (a service, not a seated user - the package's `uaccess` rule does not cover it) |
| `ai-chat.env` | `/etc/default/lcd-ai-chat` | `AI_URL` - the first provider of `~/.config/lcdtoy/ai-chat.json` (the list of servers with tokens) |
| `house.env.example` | `~/.config/lcdtoy/house.env` (by hand, mode 600) | ДІМ: `HA_URL` (comma-separated, tried in turn), `HA_TOKEN`, `PLAN_URL`, `CONFIRM` (more entities that ask first). Make the token as a separate HA user without admin rights: Settings - People - add, «Administrator» off; log in as it - Profile - Security - Long-lived access tokens |

The HDMI consoles keep the normal font; the 5×7 font is set only on tty7 (LCD) by `lcd-console.service`.
`/boot/firmware/cmdline.txt` gets `video=HDMI-A-1:<mode>D` and `fbcon=map:0000001`.

**Display rotation.** Orientation comes from MADCTL in `firmware/mkpanel.py` (`0x68` = rotated 90°,
`0x08` = native). Rotating swaps the x/y offsets in `boot-config.txt` (`x-offset=1,y-offset=2` for 0x68,
`2,1` for 0x08).

**AI server.** Any server with an OpenAI-compatible `/v1/chat/completions` endpoint works, e.g.
[llama.cpp](https://github.com/ggml-org/llama.cpp) `llama-server`. Reasoning models are supported:
their thinking is shown as a single "(думаю...)" ("thinking...") line and is off by default (`/think` turns it on).

## 7. Notes and gotchas

- **`fbcp` does not work on Bookworm** (KMS removed dispmanx). The display is a real DRM/fbdev device here,
  so the text console, pygame and Doom all draw to the LCD framebuffer directly. Apps find it by driver
  name (`panel-mipi-dbi`): it is `fb1` with HDMI and `fb0` without.
- **HDMI on the Zero.** The firmware shows the boot screen, but the kernel may miss the monitor (hotplug)
  and create no console for it - then the whole console ends up on the LCD. `video=HDMI-A-1:...D` forces
  HDMI on.
- **`KEY_ENTER` clash in Doom.** `linux/input.h` defines `KEY_ENTER`, `KEY_TAB`, `KEY_F1`... with Linux
  key codes, overriding doomgeneric's `doomkeys.h` values of the same names - Doom then gets 28 instead
  of 13 for Enter and its menus stop working. `doomgeneric_lcd.c` uses explicit Doom codes for those.
- **readline prompt colours** must be wrapped in `\001...\002`, otherwise long input lines don't wrap.
- **SDL and SIGTERM.** SDL turns SIGTERM into a `QUIT` event; every app handles it, so `systemctl stop`
  is instant.
- **Testing without touching the device.** `tools/vkeys.py` creates a virtual keyboard
  (`sudo python3 tools/vkeys.py "down down enter"`), `tools/snap.py` saves a screenshot,
  `tools/record_gif.py` records the GIFs above (a frame is taken when two framebuffer reads match -
  otherwise some frames come out "torn", read in the middle of a screen update).
- **Wi-Fi drops exactly every ~61 s** (`CTRL-EVENT-DISCONNECTED reason=3 locally_generated=1`, each
  followed by `REGDOM-CHANGE`). That was the PicoCalc with `cfg80211.ieee80211_regdom=UA` in
  `cmdline.txt`: UA marks 2.4 GHz NO-OUTDOOR, and 60 s after every regulatory domain change the kernel
  finds the channel not allowed and drops the link itself - in a loop (and with several access points
  it also hops between them). Not the kernel version: 6.12 and 6.18 behave the same. The fix is a
  country without that flag, here `cfg80211.ieee80211_regdom=GB` (the same ETSI limits). See also
  [raspberrypi/firmware#2019](https://github.com/raspberrypi/firmware/issues/2019).

## 8. Software used

| Component | Used for | License |
|---|---|---|
| [pygame](https://www.pygame.org/) | Drawing and input in all apps | LGPL |
| [panel-mipi-dbi](https://github.com/notro/panel-mipi-dbi/wiki) | Kernel display driver + init file format | GPL (kernel) |
| [doomgeneric](https://github.com/ozkl/doomgeneric) | Portable Doom; `doom/doomgeneric_lcd.c` is its backend | GPL-2.0 |
| Doom shareware WAD ([doom-wad-shareware](https://packages.debian.org/bookworm/doom-wad-shareware)) | Episode 1 game data | id Software shareware licence |
| [Stockfish](https://stockfishchess.org/) | Chess engine | GPL-3.0 |
| [python-chess](https://github.com/niklasf/python-chess) | Chess rules, UCI engine control | GPL-3.0 |
| [Python Pref](https://python-pref.sourceforge.io/index_ru.html) 2.34 (amigo, Vadim Zapletin; based on kpref and OpenPref) | Preferans engine and AI in `app/prefgame/` | GPL-3.0 |
| X11 misc-fixed fonts ([xfonts-base](https://packages.debian.org/bookworm/xfonts-base)) | Source of the 5×7 and 6×10 console fonts | Public domain |
| [llama.cpp](https://github.com/ggml-org/llama.cpp) | LLM server for the AI chat (runs on another machine) | MIT |

## 9. License

[GPL-3.0-or-later](LICENSE). The Doom backend is derived from doomgeneric / Chocolate Doom
(GPL-2.0-or-later) the chess app uses python-chess (GPL-3.0) and Preferans uses the Python Pref engine (GPL-3.0), so the
project as a whole is GPL-3.0.
The Doom shareware WAD is not part of this repository; it is installed from the
`doom-wad-shareware` package under id Software's shareware licence.
