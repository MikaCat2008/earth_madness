from math import pi, sin, cos, atan2
from random import randint
import pygame as pg
import ui
from ui import tags, Hr, Img, Cont, Label, Scroll, ProgressBar, update_ui

pg.mixer.init() 

Color = tuple[int, int, int]

WIDTH, HEIGHT = 1304, 778
screen = pg.display.set_mode((WIDTH, HEIGHT))


class wMenu:
    def hook(self) -> None:
        global hooked_elem, pos_on_hook, mpos_on_hook

        hooked_elem = tags["wnd:menu"]
        pos_on_hook = hooked_elem.attributes.get("pos", (0, 0))
        mpos_on_hook = pg.mouse.get_pos()

    def trigger_start(self) -> None:
        ui.main_cont = game_cont

    def trigger_settings(self) -> None:
        print("нет иди нахуй")

    def trigger_exit(self) -> None:
        exit()


class wEarthManager:
    def set_hp(self, value: float) -> None:
        elem = tags["pgb:em_hp"]
        elem.attributes["value"] = value

    def trigger_ability(self) -> None:
        global do_spell

        do_spell = True
        pg.mixer.Channel(1).play(pg.mixer.Sound("assets/earth/nya.mp3"))


class wTimeManager:
    def trigger_speed(self, _: Scroll, value: float) -> None:
        global simulation_speed

        elem = tags["lbl:tm_speed"]
        elem.attributes["text"] = f"Швидкість симуляції: {int(value * 10)}x"

        simulation_speed = int(value * 10)


class wFriendlyMeteorSettings:
    def hook(self) -> None:
        global hooked_elem, pos_on_hook, mpos_on_hook

        hooked_elem = tags["wnd:friendly_meteor_settings"]
        pos_on_hook = hooked_elem.attributes.get("pos", (0, 0))
        mpos_on_hook = pg.mouse.get_pos()

    def set_angle(self, value: int) -> None:
        elem = tags["lbl:fms_angle"]
        elem.attributes["text"] = f"Напрям: {value}°"

    def set_speed(self, value: int) -> None:
        elem = tags["lbl:fms_speed"]
        elem.attributes["text"] = f"Швидкість: {value} м/с"

    def load(self) -> None:
        self.trigger_radius(None, (selected_meteor.radius - 50) / 450)
        self.trigger_polygons(None, (selected_meteor.polygons - 4) / 16)

    def create_meteor(self) -> None:
        global selected_meteor
        
        selected_meteor = create_meteor((1000, 1000), 50, 10, True)
        self.load()
        self.open()

    def open(self) -> None:        
        elem = tags["wnd:friendly_meteor_settings"]
        elem.attributes["hide"] = False

    def close(self) -> None:
        global selected_meteor
        
        elem = tags["wnd:friendly_meteor_settings"]
        elem.attributes["hide"] = True

        selected_meteor = None

    def trigger_radius(self, _: Scroll, value: float) -> None:
        radius = 50 + int(value * 450)

        elem = tags["lbl:fms_radius"]
        elem.attributes["text"] = f"Радіус: {radius}м"

        selected_meteor.radius = radius

        _, mass = render_meteor(int(selected_meteor.texture_name), radius, selected_meteor.polygons)
        selected_meteor.hp = mass
        selected_meteor.mass = mass
        selected_meteor.jc = True

    def trigger_polygons(self, _: Scroll, value: float) -> None:
        polygons = 4 + int(value * 16)

        elem = tags["lbl:fms_polygons"]
        elem.attributes["text"] = f"Полігони: {polygons}"

        _, mass = render_meteor(int(selected_meteor.texture_name), selected_meteor.radius, polygons)
        selected_meteor.hp = mass
        selected_meteor.mass = mass
        selected_meteor.jc = True

    def trigger_direction(self) -> None:
        ...

    def trigger_delete(self) -> None:
        print("удалить нахуй что-то")


menu = wMenu()
earth_manager = wEarthManager()
time_manager = wTimeManager()
friendly_meteor_settings = wFriendlyMeteorSettings()


menu_cont = Cont(
    # бг
    Img(
        # меню
        Cont(
            Hr(
                pos=(10, 5),
                size=(180, 10),
                height=2,
                line_color=(80, 80, 80),

                on_click=menu.hook
            ),
            Hr(
                pos=(10, 15),
                size=(180, 10),
                height=2,
                line_color=(80, 80, 80),

                on_click=menu.hook
            ),
            Label(
                pos=(10, 30),
                size=(180, 35),
                text="Почати",
                color=(240, 240, 240),
                fontsize=20,
                border_width=2,
                border_color=(20, 209, 20),
                hover_border_color=(14, 255, 13),

                on_click=menu.trigger_start
            ),
            Label(
                pos=(10, 70),
                size=(180, 35),
                text="Налаштування",
                color=(240, 240, 240),
                fontsize=20,
                border_width=2,
                border_color=(20, 209, 20),
                hover_border_color=(14, 255, 13),

                on_click=menu.trigger_settings
            ),
            Label(
                pos=(10, 110),
                size=(180, 35),
                text="Вихід",
                color=(240, 240, 240),
                fontsize=20,
                border_width=2,
                border_color=(189, 60, 25),
                hover_border_color=(235, 62, 13),

                on_click=menu.trigger_exit
            ),
            tag="wnd:menu",
            pos=(WIDTH / 2 - 90, HEIGHT / 2 + 100),
            size=(200, 155),
            border_width=2,
            border_color=(240, 240, 240),
            background_color=(30, 30, 30)
        ),
        tag="img:menu_bg",
        src="assets/earth/bg0.jpg",
        size=(WIDTH, HEIGHT),
        offset=(0, 0)
    ),
    Img(
        src="assets/menu/text.png",
        pos=(WIDTH / 2 - 806 / 2, HEIGHT / 2 - 367 / 2 - 170),
        size=(806, 367)
    ),
    size=(WIDTH, HEIGHT),
    background_color=(15, 4, 31)
)
game_cont = Cont(
    # хп планети
    Cont(
        Label(
            pos=(5, 5),
            size=(150, 30),
            text="ХП планети:",
            color=(240, 240, 240),
            fontsize=20,
            text_align="left",

            on_click=lambda: exec("ui.main_cont = menu_cont")
        ),
        ProgressBar(
            tag="pgb:em_hp",
            pos=(155, 5),
            size=(440, 30),
            value=1,
            fg_color=(0, 255, 0),
            bg_color=(255, 0, 0),
            border_width=2,
            border_color=(240, 240, 240)
        ),
        pos=(5, 5),
        size=(600, 40),
        border_width=2,
        border_color=(240, 240, 240),
        background_color=(30, 30, 30)
    ),

    # способность
    Cont(
        Label(
            pos=(5, 8),
            size=(30, 30),
            text="A",
            color=(48, 226, 255),
            fontsize=26,

            on_click=earth_manager.trigger_ability
        ),
        pos=(5, 50),
        size=(40, 40),
        border_width=2,
        border_color=(240, 240, 240),
        background_color=(30, 30, 30)
    ),

    # в меню
    Cont(
        Label(
            pos=(5, 5),
            size=(100, 30),
            text="В меню...",
            color=(240, 240, 240),
            fontsize=20,

            on_click=lambda: exec("ui.main_cont = menu_cont")
        ),
        pos=(WIDTH - 115, HEIGHT - 45),
        size=(110, 40),
        border_width=2,
        border_color=(240, 240, 240),
        background_color=(30, 30, 30)
    ),

    # к земле
    Cont(
        Label(
            pos=(5, 5),
            size=(100, 30),
            text="До Землі",
            color=(240, 240, 240),
            fontsize=20,

            on_click=lambda: exec("global camera_pos\ncamera_pos = (0, 0)")
        ),
        pos=(WIDTH - 115, HEIGHT - 90),
        size=(110, 40),
        border_width=2,
        border_color=(240, 240, 240),
        background_color=(30, 30, 30)
    ),

    # нижнее меню
    Cont(
        Label(
            pos=(5, 5),
            text="+", 
            size=(40, 40),
            color=(20, 209, 20),
            hover_color=(14, 255, 13),
            fontsize=40, 
            border_width=2,
            border_color=(240, 240, 240),

            on_click=friendly_meteor_settings.create_meteor
        ), 
        Label(
            pos=(50, 5),
            text="+", 
            size=(40, 40),
            color=(189, 60, 25),
            hover_color=(235, 62, 13),
            fontsize=40, 
            border_width=2,
            border_color=(240, 240, 240),
            
            on_click=lambda x: ...
        ), 
        pos=(WIDTH / 2 - 250, HEIGHT - 55),
        size=(500, 50),
        border_width=2,
        border_color=(240, 240, 240),
        background_color=(30, 30, 30)
    ),

    # ускорение времени
    Cont(
        Label(
            tag="lbl:tm_speed",
            pos=(5, 0),
            size=(270, 30),
            text="Швидкість симуляції: 1х",
            color=(240, 240, 240),
            fontsize=20
        ),
        Cont(
            Scroll( 
                pos=(10, 0),
                size=(240, 30),
                value=0.1,
                scroll_color=(20, 209, 20),
                hover_scroll_color=(14, 255, 13),

                on_scroll=time_manager.trigger_speed
            ),
            Label(
                pos=(0, 30),
                text="0x",
                size=(30, 20),
                color=(240, 240, 240),
                fontsize=20
            ),
            Label(
                pos=(220, 30),
                text="10x",
                size=(50, 20),
                color=(240, 240, 240),
                fontsize=20
            ),
            pos=(5, 30),
            size=(270, 50),
        ),
        pos=(WIDTH - 285, 5),
        size=(280, 80),
        border_width=2,
        border_color=(240, 240, 240),
        background_color=(30, 30, 30)
    ),

    # окно создания
    Cont(
        Cont(
            Label(
                pos=(254, 410),
                text="x",
                size=(40, 40),
                color=(0, 0, 0),
                z_index=1,
                fontsize=34,
                border_width=2,
                border_color=(168, 33, 23),
                background_color=(194, 35, 24),
                hover_border_color=(212, 32, 18),
                hover_background_color=(240, 32, 16),

                on_click=friendly_meteor_settings.close
            ),
            Cont(
                Hr(
                    pos=(10, 5),
                    size=(254, 10),
                    height=2,
                    line_color=(80, 80, 80),

                    on_click=friendly_meteor_settings.hook
                ),
                Hr(
                    pos=(10, 15),
                    size=(254, 10),
                    height=2,
                    line_color=(80, 80, 80),

                    on_click=friendly_meteor_settings.hook
                ),
                Cont(
                    Label(
                        tag="lbl:fms_radius",
                        pos=(10, 10),
                        size=(254, 35),
                        text="Радіус: 50м",
                        color=(240, 240, 240),
                        fontsize=20,
                        text_align="left"
                    ),
                    Cont(
                        Scroll( 
                            pos=(10, 0),
                            size=(240, 30),
                            value=0,
                            scroll_color=(20, 209, 20),
                            hover_scroll_color=(14, 255, 13),

                            on_scroll=friendly_meteor_settings.trigger_radius
                        ),
                        Label(
                            pos=(0, 30),
                            text="50",
                            size=(30, 20),
                            color=(240, 240, 240),
                            fontsize=20
                        ),
                        Label(
                            pos=(220, 30),
                            text="500",
                            size=(50, 20),
                            color=(240, 240, 240),
                            fontsize=20
                        ),
                        pos=(0, 45),
                        size=(270, 50),
                    ),
                    Hr(
                        pos=(10, 95),
                        size=(254, 10),
                        height=2,
                        line_color=(20, 209, 20)
                    ),
                    pos=(0, 30),
                    size=(274, 105)
                ),
                Cont(
                    Label(
                        tag="lbl:fms_polygons",
                        pos=(10, 10),
                        size=(254, 35),
                        text="Полігони: 10",
                        color=(240, 240, 240),
                        fontsize=20,
                        text_align="left"
                    ),
                    Cont(
                        Scroll( 
                            pos=(10, 0),
                            size=(240, 30),
                            value=0.375,
                            scroll_color=(20, 209, 20),
                            hover_scroll_color=(14, 255, 13),

                            on_scroll=friendly_meteor_settings.trigger_polygons
                        ),
                        Label(
                            pos=(0, 30),
                            text="4",
                            size=(30, 20),
                            color=(240, 240, 240),
                            fontsize=20
                        ),
                        Label(
                            pos=(220, 30),
                            text="20",
                            size=(50, 20),
                            color=(240, 240, 240),
                            fontsize=20
                        ),
                        pos=(0, 45),
                        size=(270, 50),
                    ),
                    Hr(
                        pos=(10, 95),
                        size=(254, 10),
                        height=2,
                        line_color=(20, 209, 20)
                    ),
                    pos=(0, 135),
                    size=(274, 105)
                ),
                Cont(
                    Label(
                        pos=(10, 10),
                        size=(254, 35),
                        text="Задати напрям",
                        color=(240, 240, 240),
                        fontsize=20,
                        border_width=2,
                        border_color=(20, 209, 20),
                        hover_border_color=(14, 255, 13),

                        on_click=friendly_meteor_settings.trigger_direction
                    ),
                    Label(
                        tag="lbl:fms_angle",
                        pos=(10, 50),
                        size=(254, 35),
                        text="Напрям: 0°",
                        color=(240, 240, 240),
                        fontsize=20,
                        text_align="left"
                    ),
                    Label(
                        tag="lbl:fms_speed",
                        pos=(10, 85),
                        size=(254, 35),
                        text="Швидкість: 0 м/с",
                        color=(240, 240, 240),
                        fontsize=20,
                        text_align="left"
                    ),
                    Hr(
                        pos=(10, 120),
                        size=(254, 10),
                        height=2,
                        line_color=(20, 209, 20)
                    ),
                    pos=(0, 240),
                    size=(274, 130)
                ),
                Cont(
                    Label(
                        pos=(10, 10),
                        size=(254, 35),
                        text="Видалити",
                        color=(240, 240, 240),
                        fontsize=20,
                        border_width=2,
                        border_color=(189, 60, 25),
                        hover_border_color=(235, 62, 13),

                        on_click=friendly_meteor_settings.trigger_delete
                    ),
                    pos=(0, 370),
                    size=(274, 35)
                ),
                pos=(0, 0),
                size=(274, 425),
                border_width=2,
                border_color=(14, 255, 13),
                background_color=(30, 30, 30)
            ),
            pos=(100, 100),
            size=(274, 435)
        ),
        tag="wnd:friendly_meteor_settings",
        hide=True,
        size=(294, 450)
    ),
    size=(WIDTH, HEIGHT)
)

i = 0
clock = pg.time.Clock()
hooked_elem = None
pos_on_hook = None
mpos_on_hook = None
_sprites = {}
camera_pos = 1000, 0
earth_coords = 0, 0
cached_path = {}
cached_scale = {}
cached_rotate = {}
cached_border = {}
links_cached_path = set()
links_cached_scale = set()
links_cached_rotate = set()
links_cached_border = set()
meteors = []
meteor_textures = {}
next_meteor_id = 0


def load_sprite(path: str) -> pg.Surface:
    if path not in _sprites:
        _sprites[path] = pg.image.load(path).convert_alpha()
    
    return _sprites[path]


def get_texture(path: str, scale: float = 1, rotate: int = 0, meteor: bool = False, border: tuple[int, int, int] = None, new=False) -> pg.Surface:
    scale = round(scale, 3)
    rotate = int(rotate)

    if (path, scale, rotate, border) not in cached_border or new:
        if (path, scale, rotate) not in cached_rotate or new:
            if (path, scale) not in cached_scale or new:
                if path not in cached_path or new:
                    if meteor:
                        surface = meteor_textures[path]
                    else:
                        surface = load_sprite(path)

                    cached_path[path] = surface

                surface = cached_path[path]

                if scale != 1:
                    surface = pg.transform.smoothscale_by(surface, scale)

                cached_scale[path, scale] = surface

            surface = cached_scale[path, scale]

            if rotate:
                surface = pg.transform.rotate(surface, rotate)

            cached_rotate[path, scale, rotate] = surface

        surface = cached_rotate[path, scale, rotate]

        if border:
            mask = pg.mask.from_surface(surface)
            surface = surface.copy()

            for pos in mask.outline(1):
                surface.set_at(pos, border)

        cached_rotate[path, scale, rotate, border] = surface

    links_cached_border.add((path, scale, rotate, border))
    links_cached_rotate.add((path, scale, rotate))
    links_cached_scale.add((path, scale))
    links_cached_path.add(path)

    return cached_rotate[path, scale, rotate, border]


def update_earth() -> None:
    x, y = earth_coords
    cx, cy = camera_pos

    texture = get_texture("assets/earth/glow.png", (sin(i * 4 / 180 * pi) / 16 + 1) / (2 ** (zoom - 1)))
    tw, th = texture.get_size()

    screen.blit(texture, (
        WIDTH / 2 - tw / 2 + (x - cx) / (2 ** (zoom - 1)), 
        HEIGHT / 2 - th / 2 + (y - cy) / (2 ** (zoom - 1))
    ))

    texture = get_texture("assets/earth/left_ear.png", 1 / (2 ** (zoom - 1)), -10 * cos(i / 180 * pi))
    tw, th = texture.get_size()

    angle = (220 + 10 * cos(i / 180 * pi)) / 180 * pi

    screen.blit(texture, (
        WIDTH / 2 - tw / 2 + (x - cx + 550 * cos(angle)) / (2 ** (zoom - 1)), 
        HEIGHT / 2 - th / 2 + (y - cy + 550 * sin(angle)) / (2 ** (zoom - 1))
    ))

    texture = get_texture("assets/earth/right_ear.png", 1 / (2 ** (zoom - 1)), 10 - 10 * cos(i / 180 * pi))
    tw, th = texture.get_size()

    angle = (-60 + 10 * cos(i / 180 * pi)) / 180 * pi

    screen.blit(texture, (
        WIDTH / 2 - tw / 2 + (x - cx + 520 * cos(angle)) / (2 ** (zoom - 1)), 
        HEIGHT / 2 - th / 2 + (y - cy + 520 * sin(angle)) / (2 ** (zoom - 1))
    ))

    texture = get_texture("assets/earth/base.png", 1 / (2 ** (zoom - 1)), i / 5)
    tw, th = texture.get_size()

    screen.blit(texture, (
        WIDTH / 2 - tw / 2 + (x - cx) / (2 ** (zoom - 1)), 
        HEIGHT / 2 - th / 2 + (y - cy) / (2 ** (zoom - 1))
    ))

    texture = get_texture("assets/earth/face.png", 1 / (2 ** (zoom - 1)))
    tw, th = texture.get_size()

    screen.blit(texture, (
        WIDTH / 2 - tw / 2 + (x - cx) / (2 ** (zoom - 1)), 
        HEIGHT / 2 - th / 2 + (y - cy + 10 * sin(i / 180 * pi)) / (2 ** (zoom - 1))
    ))

    texture = get_texture("assets/earth/brows.png", 1 / (2 ** (zoom - 1)))
    tw, th = texture.get_size()

    screen.blit(texture, (
        WIDTH / 2 - tw / 2 + (x - cx) / (2 ** (zoom - 1)), 
        HEIGHT / 2 - th / 2 + (y - cy - 240 + 10 * sin(2 * (i + 20) / 180 * pi)) / (2 ** (zoom - 1))
    ))


selected_meteor = None
selected_meteor_hovered = False
selected_meteor_end_pos = 0, 0
selected_meteor_end_pos_selected = False


class Meteor:
    pos: tuple[float, float]
    mass: float
    force: tuple[float, float]
    radius: float
    texture_name: str
    friendly: bool
    polygons: int
    jc: bool

    def __init__(self, pos: tuple[float, float], mass: float, radius: float, texture_name: str, friendly: bool, polygons: int) -> None:
        self.hp = mass
        self.pos = pos
        self.mass = mass
        self.force = 0, 0
        self.radius = radius
        self.texture_name = texture_name
        self.friendly = friendly
        self.polygons = polygons
        self.jc = False

    def draw(self) -> None:
        if self.texture_name is None:
            return
        
        if self.friendly:
            border = 0, 255, 0
        else:
            border = 255, 0, 0

        new = self.jc
        self.jc = False

        x, y = self.pos
        cx, cy = camera_pos
        texture = get_texture(self.texture_name, 1 / (2 ** (zoom - 1)), meteor=True, border=border, new=new)
        tw, th = texture.get_size()

        screen.blit(texture, (
            WIDTH / 2 - tw / 2 + (x - cx) / (2 ** (zoom - 1)),
            HEIGHT / 2 - th / 2 + (y - cy) / (2 ** (zoom - 1))
        ))
        pg.draw.rect(screen, (0, 255, 0), (
            WIDTH / 2 - tw / 2 + (x - cx) / (2 ** (zoom - 1)),
            HEIGHT / 2 - th / 2 + (y - cy - 50) / (2 ** (zoom - 1)),
            tw * (self.hp / self.mass), 30 / (2 ** (zoom - 1))
        ))
        pg.draw.rect(screen, (255, 0, 0), (
            WIDTH / 2 - tw / 2 + tw * (self.hp / self.mass) + (x - cx) / (2 ** (zoom - 1)),
            HEIGHT / 2 - th / 2 + (y - cy - 50) / (2 ** (zoom - 1)),
            tw * (1 - self.hp / self.mass), 30 / (2 ** (zoom - 1))
        ))

        if self.friendly and self is selected_meteor:
            if selected_meteor_hovered:
                color = 14, 255, 13
            else:
                color = 20, 209, 20

            x0, y0 = self.pos
            x1, y1 = selected_meteor_end_pos

            pg.draw.line(screen, color, (
                WIDTH / 2 + (x0 - cx) / (2 ** (zoom - 1)),
                HEIGHT / 2 + (y0 - cy) / (2 ** (zoom - 1))
            ), (
                WIDTH / 2 + (x1 - cx) / (2 ** (zoom - 1)),
                HEIGHT / 2 + (y1 - cy) / (2 ** (zoom - 1))
            ), 2)
            pg.draw.circle(screen, color, (
                WIDTH / 2 + (x0 - cx) / (2 ** (zoom - 1)),
                HEIGHT / 2 + (y0 - cy) / (2 ** (zoom - 1))
            ), 5, 2)
            pg.draw.circle(screen, color, (
                WIDTH / 2 + (x1 - cx) / (2 ** (zoom - 1)),
                HEIGHT / 2 + (y1 - cy) / (2 ** (zoom - 1))
            ), 5, 2)


class EarthMeteor(Meteor):
    def __init__(self) -> None:
        super().__init__((0, 0), 785000000, 500, None, False, 0)

        self._hp = 785000
        self.hp = self._hp

    @property
    def hp(self) -> float:
        return self._hp
    
    @hp.setter
    def hp(self, value: float) -> None:
        if value <= 0:
            exit()
        
        earth_manager.set_hp(value / 785000)

        self._hp = value

    @property
    def pos(self) -> tuple[float, float]:
        return earth_coords
    
    @pos.setter
    def pos(self, pos: tuple[float, float]) -> None:
        global earth_coords 
        
        earth_coords = pos


def render_meteor(meteor_id: int, radius: int, polygons: int) -> tuple[str, float]:
    size = radius * 2
    surface = pg.Surface((size, size), pg.SRCALPHA)

    px, py = radius, 0
    mass = 0

    for i in range(1, polygons + 2):
        i /= polygons
        r = radius * (randint(7, 11) / 10)
        x, y = radius + r * cos(i * 2 * pi), radius + r * sin(i * 2 * pi)

        pg.draw.polygon(
            surface, 
            (100 + randint(-5, 5), 100 + randint(-5, 5), 100 + randint(-5, 5)),
            ((radius, radius), (px, py), (x, y))
        )

        a = ((radius - px) ** 2 + (radius - py) ** 2) ** 0.5
        b = ((px - x) ** 2 + (py - y) ** 2) ** 0.5
        c = ((x - radius) ** 2 + (y - radius) ** 2) ** 0.5
        p = (a + b + c) / 2
        mass += (p * (p - a) * (p - b) * (p - c)) ** 0.5

        px, py = x, y

    texture_name = f"{meteor_id}"
    meteor_textures[texture_name] = surface

    return texture_name, mass


def create_meteor(pos: tuple[float, float], radius: int, polygons: int, friendly: bool) -> Meteor:
    global next_meteor_id
    
    meteor_id = next_meteor_id
    next_meteor_id += 1

    texture_name, mass = render_meteor(meteor_id, radius, polygons)

    meteor = Meteor(
        pos, mass, radius, texture_name, friendly, polygons
    )
    meteors.append(meteor)

    return meteor


def update_meteors() -> None:
    global meteors

    if simulation_speed > 0:
        meteors_to_destroy = set()

        for meteor in meteors:
            if id(meteor) in meteors_to_destroy:
                continue
            
            x, y = meteor.pos
            fx, fy = meteor.force

            for _meteor in meteors:
                if id(_meteor) in meteors_to_destroy:
                    continue

                if _meteor is meteor:
                    continue

                x0, y0 = _meteor.pos
                
                r = ((x - x0) ** 2 + (y - y0) ** 2) ** 0.5

                if r <= meteor.radius + _meteor.radius:
                    meteor.hp -= _meteor.mass
                    _meteor.hp -= meteor.mass

                if meteor.hp <= 0:
                    meteors_to_destroy.add(id(meteor))
                    pg.mixer.Channel(1).play(pg.mixer.Sound("assets/space/explosion.mp3"))

                    if meteor is earth_meteor:
                        pg.mixer.Channel(1).play(pg.mixer.Sound("assets/earth/grr.mp3"))
                if _meteor.hp <= 0:
                    meteors_to_destroy.add(id(_meteor))
                    pg.mixer.Channel(1).play(pg.mixer.Sound("assets/space/explosion.mp3"))

                    if meteor is earth_meteor:
                        pg.mixer.Channel(1).play(pg.mixer.Sound("assets/earth/grr.mp3"))

                f = 0.0001 * meteor.mass * _meteor.mass / r ** 2
                fx += f / meteor.mass * cos(atan2(y0 - y, x0 - x))
                fy += f / meteor.mass * sin(atan2(y0 - y, x0 - x))

            meteor.pos = x + fx * simulation_speed, y + fy * simulation_speed
            meteor.force = fx, fy

        meteors = [meteor for meteor in meteors if id(meteor) not in meteors_to_destroy]

    for meteor in meteors:
        meteor.draw()


move_meteor = None


def update_selected_meteor() -> None:
    global selected_meteor, move_meteor, selected_meteor_end_pos, selected_meteor_hovered, selected_meteor_end_pos_selected

    cx, cy = camera_pos
    mx, my = pg.mouse.get_pos()

    if selected_meteor:
        x, y = selected_meteor.pos
        fx, fy = selected_meteor.force

        selected_meteor_end_pos = x + fx * 1000, y + fy * 1000
        
        angle = int((atan2(fy, fx) * 180 / pi - 90) % 360)
        speed = int((fx ** 2 + fy ** 2) ** 0.5 * 10000)
        
        friendly_meteor_settings.set_angle(angle)
        friendly_meteor_settings.set_speed(speed)

        x0, y0 = selected_meteor_end_pos

        x1 = WIDTH / 2 + (x0 - cx) / (2 ** (zoom - 1))
        y1 = HEIGHT / 2 + (y0 - cy) / (2 ** (zoom - 1))

        if ((mx - x1) ** 2 + (my - y1) ** 2) ** 0.5 < 8:
            selected_meteor_hovered = True
        else:
            selected_meteor_hovered = False

        if ui.m0 and not ui.last_m0 and selected_meteor_hovered:
            selected_meteor_end_pos_selected = True
        if not ui.m0:
            selected_meteor_end_pos_selected = False

        if selected_meteor_end_pos_selected:
            x2 = WIDTH / 2 + (x - cx) / (2 ** (zoom - 1))
            y2 = HEIGHT / 2 + (y - cy) / (2 ** (zoom - 1))

            selected_meteor.force = (mx - x2) / 500 * (2 ** (zoom - 2)), (my - y2) / 500 * 2 ** (zoom - 2)

    imx, imy = (mx - WIDTH / 2) * (2 ** (zoom - 1)) + cx, (my - HEIGHT / 2) * (2 ** (zoom - 1)) + cy

    if ui.m0 and not ui.last_m0:
        for meteor in meteors:
            if meteor is earth_meteor:
                continue

            x, y = meteor.pos
            
            if ((x - imx) ** 2 + (y - imy) ** 2) ** 0.5 < meteor.radius:
                selected_meteor = meteor

                friendly_meteor_settings.open()
                friendly_meteor_settings.load()
                
                break

    if ui.m2 and not ui.last_m2:
        for meteor in meteors:
            x, y = meteor.pos
            
            if ((x - imx) ** 2 + (y - imy) ** 2) ** 0.5 < meteor.radius:
                move_meteor = meteor
                
                break
    elif not ui.m2:
        move_meteor = None

    if move_meteor:
        move_meteor.pos = imx, imy


spell_i = 15
do_spell = False


def update_spell() -> None:
    global meteors, spell_i, do_spell

    if do_spell and i % 1 == 0:
        spell_i += 1

        if spell_i == 70:
            do_spell = False
            spell_i = 15

    if do_spell:
        texture = get_texture("assets/space/spell.png", (spell_i + 1) / 10 / (2 ** (zoom - 1)))
        
        x, y = earth_coords
        cx, cy = camera_pos
        tw, th = texture.get_size()

        screen.blit(texture, (
            WIDTH / 2 - tw / 2 + (x - cx) / (2 ** (zoom - 1)),
            HEIGHT / 2 - th / 2 + (y - cy) / (2 ** (zoom - 1))
        ))

        meteors_to_destroy = set()

        for meteor in meteors:
            x, y = meteor.pos
            x0, y0 = earth_coords

            if ((x - x0) ** 2 + (y - y0) ** 2) ** 0.5 < 40 * spell_i:
                meteors_to_destroy.add(id(meteor))
                pg.mixer.Channel(1).play(pg.mixer.Sound("assets/space/explosion.mp3"))

        meteors = [meteor for meteor in meteors if id(meteor) not in meteors_to_destroy]


def update_space() -> None:
    global camera_pos, camera_move_start_pos, camera_move_start_mpos

    screen.blit(space_background, (0, 0))

    update_earth()
    update_meteors()
    update_selected_meteor()
    update_spell()
    
    if i % (60 * 210) == 0:
        pg.mixer.music.load("assets/space/background.mp3")
        pg.mixer.music.play()

    if ui.m1:
        mx, my = mpos = pg.mouse.get_pos()

        if not ui.last_m1:
            camera_move_start_pos = camera_pos
            camera_move_start_mpos = mpos
        
        csx, csy = camera_move_start_pos
        msx, msy = camera_move_start_mpos

        camera_pos = csx + msx * 2 ** (zoom - 1) - mx * 2 ** (zoom - 1), csy + msy * 2 ** (zoom - 1) - my * 2 ** (zoom - 1)

    for cdata in list(cached_border.keys()):
        if cdata not in links_cached_border:
            del cached_border[cdata]

    for cdata in list(cached_rotate.keys()):
        if cdata not in links_cached_rotate:
            del cached_rotate[cdata]

    for cdata in list(cached_scale.keys()):
        if cdata not in links_cached_scale:
            del cached_scale[cdata]

    for cdata in list(cached_path.keys()):
        if cdata not in links_cached_path:
            del cached_path[cdata]

    links_cached_path.clear()
    links_cached_scale.clear()
    links_cached_rotate.clear()
    links_cached_border.clear()


def _update_ui() -> None:
    global i, hooked_elem

    elem = tags["img:menu_bg"]
    w, h = elem.attributes.get("img_size", (0, 0))
    mx, my = pg.mouse.get_pos()

    elem.attributes["offset"] = w / 2 - WIDTH / 2 - (WIDTH / 2 - mx) / 8, h / 2 - HEIGHT / 2 - (HEIGHT / 2 - my) / 8
    
    if i % 360 == 0:
        elem.attributes["src"] = f"assets/menu/bg{i // 360 % 8}.jpg"

    if not pg.mouse.get_pressed()[0]:
        hooked_elem = None

    if hooked_elem:
        x0, y0 = pos_on_hook
        x1, y1 = mpos_on_hook

        hooked_elem.attributes["pos"] = x0 + mx - x1, y0 + my - y1

    update_ui()

    i += 1


ui.screen = screen
ui.main_cont = menu_cont

zoom = 2
simulation_speed = 1
space_background = load_sprite("assets/space/background.jpg")

earth_meteor = EarthMeteor()
meteors.append(earth_meteor)
create_meteor((7000, 0), 150, 10, False)
create_meteor((7000, 100), 150, 10, False)
create_meteor((8000, 1000), 300, 10, False)

while 1:
    for event in pg.event.get():
        if event.type == pg.QUIT:
            exit()
        elif event.type == pg.MOUSEWHEEL:
            zoom = max(1, min(5, zoom - event.y))

    screen.fill((15, 4, 31))

    update_space()
    _update_ui()

    if i % 60 == 0:
        pg.display.set_caption(f"FPS: {clock.get_fps():.1f}")

    pg.display.flip()
    clock.tick(60)
