import pgzrun
from pgzero.keyboard import keys

WIDTH = 640
HEIGHT = 520

# --- sound-effect buttons: (key, sound name, label, rect, colour) ---
BUTTONS = [
    (keys.K_1, "coin",    "1  Coin",     Rect(50, 130, 260, 62), (240, 200, 60)),
    (keys.K_2, "jump",    "2  Jump",     Rect(50, 210, 260, 62), (90, 200, 120)),
    (keys.K_3, "hit",     "3  Hit",      Rect(50, 290, 260, 62), (225, 95, 95)),
    (keys.K_4, "laser",   "4  Laser",    Rect(50, 370, 260, 62), (120, 150, 240)),
    (keys.K_5, "powerup", "5  Power-up", Rect(330, 130, 260, 62), (205, 120, 220)),
]
MUSIC_BTN = Rect(330, 290, 260, 62)
VOLDN_BTN = Rect(330, 370, 122, 62)
VOLUP_BTN = Rect(468, 370, 122, 62)

last_sound = "-"
music_playing = False
volume = 0.6


def _start_music():
    global music_playing
    music.set_volume(volume)
    music.play("bgm")           # loops music/bgm.ogg
    music_playing = True


def _toggle_music():
    global music_playing
    if music_playing:
        music.pause()
        music_playing = False
    else:
        music.unpause()
        music_playing = True


def _set_volume(delta):
    global volume
    volume = max(0.0, min(1.0, round(volume + delta, 1)))
    music.set_volume(volume)


def _play(name):
    global last_sound
    getattr(sounds, name).play()
    last_sound = name


def update():
    # start the music on the very first frame (audio is already unlocked by the
    # click-to-start gate that pgzero2web adds for games with a music/ folder)
    global _started
    if not globals().get("_started"):
        globals()["_started"] = True
        _start_music()


def on_mouse_down(pos):
    for _key, name, _label, rect, _col in BUTTONS:
        if rect.collidepoint(pos):
            _play(name)
            return
    if MUSIC_BTN.collidepoint(pos):
        _toggle_music()
    elif VOLDN_BTN.collidepoint(pos):
        _set_volume(-0.1)
    elif VOLUP_BTN.collidepoint(pos):
        _set_volume(+0.1)


def on_key_down(key):
    for k, name, _label, _rect, _col in BUTTONS:
        if key == k:
            _play(name)
            return
    if key == keys.M or key == keys.SPACE:
        _toggle_music()
    elif key == keys.UP:
        _set_volume(+0.1)
    elif key == keys.DOWN:
        _set_volume(-0.1)


def _button(rect, label, colour, active=False):
    screen.draw.filled_rect(rect, colour)
    if active:
        screen.draw.rect(rect, (255, 255, 255))
    screen.draw.text(label, center=rect.center, fontsize=34, color=(20, 20, 20))


def draw():
    screen.fill((24, 24, 40))
    screen.draw.text("SOUND & MUSIC TEST", center=(WIDTH / 2, 40), fontsize=48, color="white")
    screen.draw.text("Click a button (or press its number key) to play a sound effect",
                     center=(WIDTH / 2, 82), fontsize=24, color=(180, 180, 200))

    for _key, _name, label, rect, col in BUTTONS:
        _button(rect, label, col)

    _button(MUSIC_BTN, "Music: ON" if music_playing else "Music: OFF",
            (110, 200, 180) if music_playing else (110, 110, 130))
    _button(VOLDN_BTN, "Vol -", (150, 150, 170))
    _button(VOLUP_BTN, "Vol +", (150, 150, 170))

    screen.draw.text("last sound: %s" % last_sound, (50, 452), fontsize=30, color=(120, 230, 255))
    screen.draw.text("volume: %d%%" % round(volume * 100), (330, 452), fontsize=30, color=(120, 230, 255))
    screen.draw.text("keys:  1-5 sounds   |   M/Space music   |   Up/Down volume",
                     center=(WIDTH / 2, 498), fontsize=22, color=(150, 150, 170))


pgzrun.go()
