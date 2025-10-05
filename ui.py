import pygame as pg

pg.init()
pg.font.init()

screen: pg.Surface = None
main_cont: "Cont" = None
_src: dict[str, pg.Surface] = {}


def get_font(size: int) -> pg.font.FontType:
    return pg.font.SysFont("Segoe Print", size)


def get_src(src: str) -> pg.Surface:
    if src not in _src:
        _src[src] = pg.image.load(src)
    
    return _src[src]


class Elem:
    childs: list["Elem"]
    attributes: dict[str, object]
    parent: "Elem"

    def __init__(self, *childs: "Elem", **attributes: dict[str, object]):
        self.parent = None
        self.childs = list(childs)
        self.attributes = attributes

        for elem in childs:
            tag = elem.attributes.get("tag")
            elem.parent = self

            if tag:
                tags[tag] = elem

    def update(self, offset: tuple[int, int]) -> tuple[bool, bool]:
        global hovered_jc, hovered_elem, selected_jc, selected_elem

        x, y = self.attributes.get("pos", (0, 0))
        ox, oy = offset
        x, y = pos = x + ox, y + oy

        hovered, selected = False, False
        
        for elem in sorted(self.childs, key=lambda x: x.attributes.get("z_index", 0), reverse=True):
            if elem.attributes.get("hide"):
                continue

            _hovered, _selected = elem.update(pos)
            
            if _hovered:
                hovered = True

            if _selected:
                selected = True

        if not hovered:
            w, h = self.attributes["size"]
            mx, my = pg.mouse.get_pos()

            if x <= mx <= x + w and y <= my <= y + h and not hovered_jc:
                hovered = True
                hovered_jc = True
                hovered_elem = self

        if m0:
            if self.is_selected():
                selected = True
            elif selected_elem is None and self.is_hovered():
                selected = True
                selected_jc = True
                selected_elem = self

        return hovered, selected
    
    def render(self, surface: pg.Surface, offset: tuple[int, int]) -> None:
        ...

    def is_hovered(self) -> bool:
        return self is hovered_elem

    def is_selected(self) -> bool:
        return self is selected_elem

    def is_clicked(self) -> bool:
        return self.is_selected() and selected_jc


class Cont(Elem):
    def render(self, surface: pg.Surface, offset: tuple[int, int]) -> None:
        super().render(surface, offset)
        
        x, y = self.attributes.get("pos", (0, 0))
        ox, oy = offset
        x, y = pos = x + ox, y + oy

        w, h = self.attributes["size"]
        rect = x, y, w, h

        background_color = self.attributes.get("background_color")

        if self.is_hovered():
            background_color = self.attributes.get("hover_background_color", background_color)

        if background_color:
            pg.draw.rect(surface, background_color, rect)

        border_width = self.attributes.get("border_width")
        border_color = self.attributes.get("border_color")

        if self.is_hovered():
            border_color = self.attributes.get("hover_border_color", border_color)

        if border_width and border_color:
            pg.draw.rect(surface, border_color, rect, border_width)

        dbg = self.attributes.get("dbg")

        if dbg:
            pg.draw.rect(surface, (255, 0, 0), rect, 1)
        
        for elem in sorted(self.childs, key=lambda x: x.attributes.get("z_index", 0)):
            if elem.attributes.get("hide"):
                continue
            
            elem.render(surface, pos)

    def update(self, offset: tuple[int, int]) -> None:
        ret = super().update(offset)

        if self.is_clicked():
            handler = self.attributes.get("on_click")

            if handler:
                handler()

        return ret


class Label(Cont):
    def render(self, surface: pg.Surface, offset: tuple[int, int]) -> None:
        super().render(surface, offset)

        x, y = self.attributes.get("pos", (0, 0))
        ox, oy = offset
        x, y = x + ox, y + oy

        w, h = self.attributes["size"]
        text = self.attributes.get("text", "Label0")
        color = self.attributes.get("color", (240, 240, 240))

        if self.is_hovered():
            color = self.attributes.get("hover_color", color)

        fontsize = self.attributes.get("fontsize", 12)
        text_align = self.attributes.get("text_align", "center")

        if text and color and fontsize:
            font = get_font(fontsize)
            rendered = font.render(text, True, color)
            rw, rh = rendered.get_size()

            if text_align == "center":
                surface.blit(rendered, (x + w / 2 - rw / 2, y + h / 2 - rh / 2 - 4))
            elif text_align == "left":
                surface.blit(rendered, (x, y + h / 2 - rh / 2 - 4))


class Scroll(Cont):
    def render(self, surface: pg.Surface, offset: tuple[int, int]) -> None:
        super().render(surface, offset)
        
        x, y = self.attributes.get("pos", (0, 0))
        ox, oy = offset
        x, y = x + ox, y + oy

        w, h = self.attributes["size"]
        value = self.attributes.get("value", 0)
        scroll_color = self.attributes.get("scroll_color", (240, 240, 240))

        if self.is_hovered():
            scroll_color = self.attributes.get("hover_scroll_color", )

        pg.draw.line(surface, (240, 240, 240), (x + 6, y + h / 2), (x + w - 6, y + h / 2), 2)
        pg.draw.circle(surface, (240, 240, 240), (x + 6, y + h / 2), 6)
        pg.draw.circle(surface, (240, 240, 240), (x + w - 6, y + h / 2), 6)
        pg.draw.rect(surface, scroll_color, (x + value * (w - 12), y, 12, h), 2)

    def update(self, offset: tuple[int, int]) -> tuple[bool, bool]:
        ret = super().update(offset)

        if self.is_selected():
            handler = self.attributes.get("on_scroll")

            x = self.attributes.get("pos", (0, 0))[0]
            w = self.attributes["size"][0]
            mx = pg.mouse.get_pos()[0]

            value = max(0, min(1, (mx - x - offset[0]) / w))
            self.attributes["value"] = value

            if handler:
                handler(self, value)

        return ret


class Hr(Cont):
    def render(self, surface: pg.Surface, offset: tuple[int, int]) -> None:        
        x, y = self.attributes.get("pos", (0, 0))
        ox, oy = offset
        x, y = x + ox, y + oy
        w, h = self.attributes["size"]
        height = self.attributes["height"]
        line_color = self.attributes["line_color"]
        
        pg.draw.line(surface, line_color, (x, y + h / 2), (x + w, y + h / 2), height)
        
        super().render(surface, offset)


class Img(Cont):
    def render(self, surface: pg.Surface, offset: tuple[int, int]) -> None:
        x, y = self.attributes.get("pos", (0, 0))
        ox, oy = offset
        x, y = x + ox, y + oy
        w, h = self.attributes["size"]
        src = self.attributes["src"]
        _offset = self.attributes.get("offset", (0, 0))

        _surface = get_src(src)
        self.attributes["img_size"] = _surface.get_size()
        surface.blit(_surface, (x, y, w, h), (*_offset, w, h))

        super().render(surface, offset)


class ProgressBar(Cont):
    def render(self, surface: pg.Surface, offset: tuple[int, int]) -> None:        
        x, y = self.attributes.get("pos", (0, 0))
        ox, oy = offset
        x, y = x + ox, y + oy
        w, h = self.attributes["size"]
        value = self.attributes["value"]
        fg_color = self.attributes["fg_color"]
        bg_color = self.attributes["bg_color"]
        
        pg.draw.rect(surface, fg_color, (x, y, w * value, h))
        pg.draw.rect(surface, bg_color, (x + w * value, y, w * (1 - value), h))

        super().render(surface, offset)


def update_ui() -> None:
    global m0, m1, m2, last_m0, last_m1, last_m2, hovered_jc, selected_jc, hovered_elem, selected_elem

    last_m0, last_m1, last_m2 = m0, m1, m2
    m0, m1, m2 = pg.mouse.get_pressed()

    main_cont.render(screen, (0, 0))
    hovered, selected = main_cont.update((0, 0))
    hovered_jc = False
    selected_jc = False

    if not hovered:
        hovered_elem = None

    if not selected:
        selected_elem = None


m0, m1, m2 = False, False, False
last_m0, last_m1, last_m2 = m0, m1, m2

tags: dict[str, "Elem"] = {}
hovered_jc: bool = False
hovered_elem: "Elem" = None
selected_jc: bool = False
selected_elem: "Elem" = None
