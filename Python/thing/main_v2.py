import pygame as p

p.init()
p.mixer.init()
p.font.init()

click_start = p.mixer.Sound("thing/files/click_start.mp3")
click_end = p.mixer.Sound("thing/files/click_end.mp3")
startup_sound = p.mixer.Sound("thing/files/startup.mp3")
shutdown_sound = p.mixer.Sound("thing/files/shutdown.mp3")

screen = p.display.set_mode((1280, 720))
selection_overlay = p.Surface(screen.get_size(), p.SRCALPHA)
p.display.set_caption("[PLACEHOLDER]")

clock = p.time.Clock()

background = p.image.load("thing/files/wallpaper.png").convert()
background = p.transform.scale(background, (1280, 720))

font = p.font.Font("thing/files/Silkscreen.ttf", 18)
time_font = p.font.Font("thing/files/Silkscreen.ttf", 14)

id = -1

class Button:
    def __init__(self, rect, click, draw={"normal": {}}, name = "", info = {}, hover = None, drag = None, enabled = True, hidden = False):
        self.rect = rect
        self.click = click
        self.draw = draw
        self.name = name
        self.info = info
        self.hover = hover
        self.drag = drag
        self.enabled = enabled
        self.hidden = hidden
    def draw_button(self, surface):
        if self.hidden:
            return
        pressed = self in pressing
        hovered = self.rect.collidepoint(p.mouse.get_pos()) and self.enabled
        possible = self.draw.keys()
        if not self.enabled and "disabled" in possible:
            draw = self.draw["disabled"]
        elif pressed and "pressed" in possible:
            draw = self.draw["pressed"]
        elif hovered and "hovered" in possible:
            draw = self.draw["hovered"]
        else:
            draw = self.draw["normal"]
        if "pressed" in self.draw:
            draw = self.draw["pressed"] if pressed else self.draw["normal"]
        else:
            draw = self.draw["normal"]
        p.draw.rect(surface, (212, 207, 201) if not "draw" in draw else draw["colour"], self.rect)
        if "bevels" in draw:
            draw_bevel(self.rect, draw["bevels"]["colour"], draw["bevels"]["variation"], draw["bevels"]["width"])
        if "image" in draw:
            surface.blit(draw["image"], draw["img-rect"])
    def set_rect(self, rect):
        prev_rect = self.rect
        self.rect = rect
        for x in self.draw.values():
            if "img-rect" in x:
                x["img-rect"] = x["img-rect"].move(self.rect.left - prev_rect.left, self.rect.top - prev_rect.top).inflate(self.rect.width - prev_rect.width, self.rect.height - prev_rect.height)
        return self

class Shortcut:
    def __init__(self, name, image, rect, imgrect: p.Rect, func, selectrect, selected = False, timer = -10):
        self.name = name
        self.image = p.transform.scale(image, imgrect.size)
        self.rect = rect
        self.imgrect = imgrect
        self.func = func
        self.selectrect = selectrect
        self.selected = selected
        self.timer = timer

    def draw_shortcut(self, surface: p.Surface, select_surf: p.Surface):
        surface.blit(self.image, self.imgrect.topleft)
        surface.blit((text := font.render(self.name, True, (0, 0, 0))), text.get_rect(midtop = (self.imgrect.centerx+1, self.imgrect.bottom-7)))
        if self.selected:
            p.draw.rect(select_surf, (0, 128, 255, 128), self.selectrect)
            p.draw.rect(select_surf, (0, 0, 255), self.selectrect, width=2)

desktop_shortcuts = [
    Shortcut(
        "Calendar",
        p.image.load("thing/files/calendar_icon.png"),
        p.Rect(30, 130, 75, 75),
        p.Rect(30, 130, 75, 75),
        lambda: exec("windows.append({\"name\": \"calendar\", \"rect\": p.Rect(290, 110, 700, 500), \"id\": id + 1, \"extra\": [], \"titlebar\": None})\nid += 1", globals()),
        p.Rect(15, 125, 105, 105)),
    Shortcut(
        "Inbox",
        p.image.load("thing/files/inbox_icon.png"),
        p.Rect(30, 30, 75, 75),
        p.Rect(30, 30, 75, 75),
        lambda: exec("windows.append({\"name\": \"inbox\", \"rect\": p.Rect(290, 110, 700, 500), \"id\": id + 1, \"extra\": [], \"titlebar\": None})\nid += 1", globals()),
        p.Rect(15, 25, 105, 105))]
#note to self
#dict structure is name=, image=, rect=, img-rect=, func=, select-rect=, text-center=, selected=, timer=, active=
windows = []
time = ""
date = ""
emails = [{"subject": "Meeting Reminder", "sender": "bob@company.org", "content": "Don't forget about the meeting tomorrow at 10 AM.", "unread": True}]

temp_text = font.render("Start", True, (0, 0, 0))
temp_icon = p.transform.scale(p.image.load("thing/files/start_icon.png").convert_alpha(), (temp_text.get_height(), temp_text.get_height()))
combined = p.Surface((temp_text.get_width() + temp_icon.get_height() + 5, temp_text.get_height()), p.SRCALPHA)
combined.blit(temp_text, (0, 0))
combined.blit(temp_icon, (temp_text.get_width() + 5, 0))

random_buttons = [
    Button(
        p.Rect(20, 670, 125, 40),
        lambda: exec("start_menu_open = not start_menu_open", globals()),
        {"normal": {"bevels": {"colour": (212, 207, 201), "variation": 20, "width": 5}, "image": combined, "img-rect": p.Rect(82.5-(combined.get_width()/2), 690-(combined.get_height()/2), 125, 40)},
         "pressed": {"bevels": {"colour": (212, 207, 201), "variation": 20, "width": 2}, "image": combined, "img-rect": p.Rect(82.5-(combined.get_width()/2), 690-(combined.get_height()/2), 125, 40)}},
         "Start Menu Button"),
    Button(
        p.Rect(40, 570, 40, 40),
        lambda: exec("running = False", globals()),
        {"normal": {"image": p.transform.scale(p.image.load("thing/files/shutdown.png").convert_alpha(), (40, 40)),
                    "img-rect": p.Rect(40, 570, 40, 40)}},
        "Shutdown")]

irb = {}

def add_irb(name):
    global irb
    if sum(1 for x in random_buttons if x.name == name) == 1:
        irb[name] = [x for x in random_buttons if x.name == name][0]

def make_gradient(dims, color1, color2, vertical = False):
    g = p.Surface((1, 2)) if vertical else p.Surface((2, 1))
    g.set_at((0, 0), color1)
    g.set_at((0 if vertical else 1, 1 if vertical else 0), color2)
    return p.transform.smoothscale(g, dims)

def draw_bevel(rect, colour, variation, width):
    p.draw.polygon(screen, tuple(max(0, min(255, (c + variation if width > 0 else c - variation))) for c in colour), [rect.topleft, (rect.right-1, rect.top), (rect.right - abs(width) - 1, rect.top + abs(width)), (rect.left + abs(width), rect.top + abs(width))])
    p.draw.polygon(screen, tuple(max(0, min(255,(c + variation if width > 0 else c - variation))) for c in colour), [rect.topleft, (rect.left, rect.bottom-1), (rect.left + abs(width), rect.bottom - abs(width) - 1), (rect.left + abs(width), rect.top + abs(width))])
    p.draw.polygon(screen, tuple(max(0, min(255, (c - variation if width > 0 else c + variation))) for c in colour), [(rect.right-1, rect.top), (rect.right-1, rect.bottom - 1), (rect.right - abs(width) - 1, rect.bottom - abs(width) - 1), (rect.right - abs(width) - 1, rect.top + abs(width))])
    p.draw.polygon(screen, tuple(max(0, min(255, (c - variation if width > 0 else c + variation))) for c in colour), [(rect.left, rect.bottom - 1), (rect.right-1, rect.bottom - 1), (rect.right - abs(width) - 1, rect.bottom - abs(width) - 1), (rect.left + abs(width), rect.bottom - abs(width) - 1)])

def draw_background():
    screen.blit(background, (0, 0))

def draw_desktop_shortcuts():
    for shortcut in desktop_shortcuts:
        icon = p.image.load(shortcut["image"]).convert_alpha()
        icon = p.transform.scale(icon, shortcut["img-rect"].size)
        screen.blit(icon, shortcut["img-rect"].topleft)
        label = font.render(shortcut["name"], True, (0, 0, 0))
        label_rect = label.get_rect(center=(shortcut["text-center"]))
        screen.blit(label, label_rect)

        if shortcut["name"] == "Inbox":
            img = None
            if sum(1 for x in emails if x["unread"]) > 9:
                img = p.image.load("thing/files/notification_9+.png").convert_alpha()
            else:
                img = p.image.load(f"thing/files/notification_{str(sum(1 for x in emails if x['unread']))}.png").convert_alpha()
            img = p.transform.scale(img, (30, 30))
            temp_pos = shortcut["img-rect"].topleft
            screen.blit(img, (temp_pos[0]+55, temp_pos[1]+5))

def draw_select_box(mouse_before, mouse_after):
    if mouse_before != mouse_after:
        selection_rect = p.Rect(min(mouse_before[0], mouse_after[0]), min(mouse_before[1], mouse_after[1]), abs(mouse_after[0] - mouse_before[0]), abs(mouse_after[1] - mouse_before[1]))
        p.draw.rect(selection_overlay, (0, 128, 255, 128), selection_rect)
        p.draw.rect(selection_overlay, (0, 0, 255), selection_rect, width=2)
    screen.blit(selection_overlay, (0, 0))

def draw_taskbar():
    taskbar_rect = p.Rect(0, 660, 1280, 60)
    p.draw.rect(screen, (212, 207, 201), taskbar_rect)
    draw_bevel(taskbar_rect, (212, 207, 201), 20, 5)

    both_rect = p.Rect(1155, 670, 120, 40)
    draw_bevel(both_rect, (212, 207, 201), 20, -5)
    irb["Start Menu Button"].draw_button(screen)

def draw_time_date(elapsed):
    e_m = elapsed * 0.4
    m = int(e_m % 60)
    h = int(e_m // 60) + 9
    time = time_font.render(f"{h}:{str(m) if m >= 10 else f'0{m}'}", True, (0, 0, 0))
    date = time_font.render("01/12/2024", True, (0, 0, 0))
    time_rect = time.get_rect(center=(1215, 680))
    date_rect = date.get_rect(center=(1215, 695))
    screen.blit(time, time_rect)
    screen.blit(date, date_rect)

def draw_start_menu():
    start_menu_rect = p.Rect(20, 340, 300, 300)
    p.draw.rect(screen, (212, 207, 201), start_menu_rect)
    shutdown_text = font.render("Shutdown", True, (0, 0, 0))
    shutdown_text_rect = shutdown_text.get_rect(center=(150, 590))
    screen.blit(shutdown_text, shutdown_text_rect)

def draw_windows():
    global windows
    for window in windows:
        id = window["id"]
        p.draw.rect(screen, (0, 0, 0), window["rect"].move(10, 10))
        p.draw.rect(screen, (212, 207, 201), window["rect"].inflate(2, 2))
        p.draw.rect(screen, (212, 207, 201), window["rect"])
        draw_bevel(window["rect"], (212, 207, 201), 20, 2)
        title_bar = None
        for button in random_buttons:
            if button.name == "window_titlebar":
                if button.info["id"] == id:
                    title_bar = button
                    break
        if title_bar == None:
            title_bar = Button(
                (temp_rect := p.Rect(window["rect"].left + 2, window["rect"].top + 2, window["rect"].width-4, 20)),
                None,
                {"normal": {"image": make_gradient(temp_rect.size, (3, 63, 178), (79, 184, 235)), "img-rect": temp_rect}},
                "window_titlebar",
                {"id": id, "drag_offset": (-2, -2)},
                drag = lambda x, y: move_window(id, (x, y), title_bar))
            
            random_buttons.append(title_bar)
        title_bar.enabled = (window == windows[-1])
        title_bar.draw_button(screen)
        
        if window["name"] == "inbox":
            p.draw.rect(screen, (232, 227, 221), (temp := p.Rect(window["rect"].left + 10, window["rect"].top + 30, window["rect"].width//3 - 20, window["rect"].height - 40))) and draw_bevel(temp, (232, 227, 221), 100, -5)
            p.draw.rect(screen, (232, 227, 221), (temp := p.Rect(window["rect"].left + window["rect"].width//3 + 10, window["rect"].top + 30, (window["rect"].width*2)//3 - 20, window["rect"].height - 40))) and draw_bevel(temp, (232, 227, 221), 100, -5)
            text = font.render("Inbox", True, (255, 255, 255))
            text_rect = text.get_rect(center=(window["rect"].left + text.get_width()//2 + 5, window["rect"].top + 10))
            screen.blit(text, text_rect)
            img = p.image.load("thing/files/inbox_icon.png").convert_alpha()
            screen.blit(p.transform.scale(img, (20, 20)), (text_rect.right + 5, window["rect"].top))
            img = p.image.load("thing/files/underline.png").convert_alpha()
            temp_rect = font.render("I", True, (255, 255, 255)).get_rect(topleft=(text_rect.left, text_rect.top - 1))
            temp_surface = p.Surface(temp_rect.size, p.SRCALPHA)
            temp_surface.blit(img, (0, 0))
            screen.blit(temp_surface, (temp_rect.left, temp_rect.top + 7))
            close_button = p.Rect(window["rect"].right - 19, window["rect"].top + 5, 14, 14)
            close_inst = None
            
            for button in random_buttons[:]:
                if "id" in button.info and button.name == "window_close_button":
                    if button.info["id"] == window["id"]:
                        close_inst = button
                        break
            if close_inst == None:
                close_inst = Button(p.Rect(close_button),
                                    lambda: close_window(id),
                                    {"normal": {"bevels": {"colour": (212, 207, 201), "variation": 20, "width": 1}, "image": p.transform.scale(p.image.load("thing/files/close.png").convert_alpha(), (12, 12)), "img-rect": close_button.move(1, 1)}},
                                    "window_close_button",
                                    {"id": window["id"]})
                random_buttons.append(close_inst)
            close_inst.enabled = (window == windows[-1])
            close_inst.draw_button(screen)

        elif window["name"] == "calendar":
            p.draw.rect(screen, (232, 227, 221), (temp := p.Rect(window["rect"].left + 10, window["rect"].top + 30, window["rect"].width//3 - 20, window["rect"].height - 40))) and draw_bevel(temp, (232, 227, 221), 100, -5)
            p.draw.rect(screen, (232, 227, 221), (temp := p.Rect(window["rect"].left + window["rect"].width//3 + 10, window["rect"].top + 30, (window["rect"].width*2)//3 - 20, window["rect"].height - 40))) and draw_bevel(temp, (232, 227, 221), 100, -5)
            text = font.render("Calendar", True, (255, 255, 255))
            text_rect = text.get_rect(center=(window["rect"].left + text.get_width()//2 + 5, window["rect"].top + 10))
            screen.blit(text, text_rect)
            img = p.image.load("thing/files/inbox_icon.png").convert_alpha()
            screen.blit(p.transform.scale(img, (20, 20)), (text_rect.right + 5, window["rect"].top))
            img = p.image.load("thing/files/underline.png").convert_alpha()
            temp_rect = font.render("C", True, (255, 255, 255)).get_rect(topleft=(text_rect.left, text_rect.top - 1))
            temp_surface = p.Surface(temp_rect.size, p.SRCALPHA)
            temp_surface.blit(img, (0, 0))
            screen.blit(temp_surface, (temp_rect.left, temp_rect.top + 7))
            close_button = p.Rect(window["rect"].right - 19, window["rect"].top + 5, 14, 14)
            close_inst = None
            
            for button in random_buttons[:]:
                if "id" in button.info and button.name == "window_close_button":
                    if button.info["id"] == window["id"]:
                        close_inst = button
                        break
            if close_inst == None:
                close_inst = Button(p.Rect(close_button),
                                    lambda: close_window(id),
                                    {"normal": {"bevels": {"colour": (212, 207, 201), "variation": 20, "width": 1}, "image": p.transform.scale(p.image.load("thing/files/close.png").convert_alpha(), (12, 12)), "img-rect": close_button.move(1, 1)}},
                                    "window_close_button",
                                    {"id": window["id"]})
                random_buttons.append(close_inst)
            close_inst.enabled = (window == windows[-1])
            close_inst.draw_button(screen)

def close_window(id):
    for x in windows:
        if x["id"] == id:
            windows.remove(x)
    for button in random_buttons[:]:
        if "id" in button.info:
            if button.info["id"] == id:
                random_buttons.remove(button)

def move_window(id, pos, args):
    global dragging_item, dragging_grip
    movement = (0, 0)
    for x in windows:
        if x["id"] == id:
            temp = x["rect"]
            x["rect"] = p.Rect((pos[0]+dragging_grip[0], pos[1]+dragging_grip[1]), temp.size).clamp(screen.get_rect())
            movement = (x["rect"].left - temp.left, x["rect"].top - temp.top)
    for button in random_buttons[:]:
        if "id" in button.info:
            if button.info["id"] == id:
                button.set_rect(button.rect.move(movement))
    dragging_item = args

def move_shortcut(shortcut: Shortcut, pos):
    global dragging_item, dragging_grip
    temp = shortcut.selectrect
    shortcut.selectrect = p.Rect(pos[0] + dragging_grip[0], pos[1] + dragging_grip[1], *shortcut.selectrect.size).clamp(screen.get_rect())
    movement = (shortcut.selectrect.left - temp.left, shortcut.selectrect.top - temp.top)
    shortcut.imgrect.move_ip(movement)
    shortcut.rect.move_ip(movement)

running = True
time_delta = 0
elapsed_time = 0
pressing = []
start_menu_open = False
selection_box = False
mouse_before = (0, 0)
mouse_after = (0, 0)
email_window_pos = (640, 360)
calendar_window_pos = (640, 360)
dragging_item = None
dragging_grip = (0, 0)
do_startup = False

add_irb("Start Menu Button")
add_irb("Shutdown")

if do_startup:
    screen.fill((0, 0, 0))
    startup_sound.play()
    while startup_sound.get_num_channels() > 0:
        p.time.delay(1)
        p.event.clear()

p.event.clear()
while running:
    elapsed_time += time_delta
    for event in p.event.get():
        if event.type == p.QUIT:
            running = False
        if event.type == p.MOUSEMOTION:
            mouse_after = p.mouse.get_pos()
            for item in pressing:
                if type(item) == Button:
                    if item.drag:
                        item.drag(*event.pos)
                else:
                    dragging_item = item
                    move_shortcut(item, event.pos)
            if selection_box:
                mouse_after = p.mouse.get_pos()
        if event.type == p.MOUSEBUTTONDOWN:
            if event.button == 1 or event.button == 3:
                click_start.play()
            if event.button == 1:
                mouse_before = p.mouse.get_pos()
                for button in random_buttons:
                    if button.rect.collidepoint(event.pos) and button.enabled:
                        pressing.append(button)
                        if button.drag != None:
                            dragging_grip = (button.rect.left - event.pos[0], button.rect.top - event.pos[1])
                            if "drag_offset" in button.info:
                                dragging_grip = (dragging_grip[0] + (offset := button.info["drag_offset"])[0], dragging_grip[1] + offset[1])
                to_topL = [x for x in windows if x["rect"].collidepoint(event.pos)]
                if len(pressing) == 0 and len(to_topL) == 0:
                    for shortcut in desktop_shortcuts:
                        if shortcut.rect.collidepoint(event.pos):
                            pressing.append(shortcut)
                            dragging_grip = (shortcut.selectrect.left - event.pos[0], shortcut.selectrect.top - event.pos[1])
                            break
                if len(to_topL) > 0:
                    to_top = to_topL[-1]
                    windows.remove(to_top)
                    windows.append(to_top)
                if len(pressing) == 0 and len(to_topL) == 0:
                    selection_box = True
        if event.type == p.MOUSEBUTTONUP:
            if event.button == 1 or event.button == 3:
                click_end.play()
            if event.button == 1:
                dragging_item = None
                if selection_box:
                    for shortcut in desktop_shortcuts:
                        if p.Rect(min(mouse_before[0], mouse_after[0]), min(mouse_before[1], mouse_after[1]), abs(mouse_after[0] - mouse_before[0]), abs(mouse_after[1] - mouse_before[1])).collidepoint(shortcut.rect.center):
                            shortcut.selected = True
                        else:
                            shortcut.selected = False
                for item in pressing:
                    if type(item) == Shortcut:
                        if elapsed_time - item.timer < 0.5:
                            item.timer = -10
                            shortcut.selected = False
                            if item.func:
                                item.func()
                        else:
                            item.timer = elapsed_time
                            item.selected = (not item.selected if sum(1 for x in desktop_shortcuts if x.selected) < 2 else True)
                            for shortcut in desktop_shortcuts:
                                if shortcut != item:
                                    shortcut.selected = False
                    else:
                        if item.click:
                            item.click()
                pressing.clear()
                selection_box = False
        if event.type == p.KEYDOWN:
            if event.key == p.K_DELETE:
                [desktop_shortcuts.remove(x) for x in desktop_shortcuts[:] if x.selected]
    ids = []
    for item in pressing[:]:
        if (not item.rect.collidepoint(p.mouse.get_pos())) and item != dragging_item:
            pressing.remove(item)
        try:
            id = item.info["id"]
            if not id in ids and item.drag == None:
                ids.append(id)
        except:
            pass
    for item in pressing[:]:
        try:
            if item.drag != None:
                if item.info["id"] in ids:
                    pressing.remove(item)
        except AttributeError:
            pass
    if not selection_box:
        mouse_before = p.mouse.get_pos()
        mouse_after = p.mouse.get_pos()
    draw_background()
    [x.draw_shortcut(screen, selection_overlay) for x in desktop_shortcuts]
    draw_select_box(mouse_before, mouse_after)
    draw_taskbar()
    draw_time_date(elapsed_time)
    draw_windows()
    if start_menu_open:
        draw_start_menu()
        irb["Shutdown"].enabled = True
        irb["Shutdown"].draw_button(screen)
    else:
        irb["Shutdown"].enabled = False
    p.display.flip()
    time_delta = clock.tick(60)/1000
    selection_overlay.fill((0, 0, 0, 0))

shutdown_sound.play()
screen.fill((0, 0, 0))
p.display.flip()
while shutdown_sound.get_num_channels() > 0:
    p.event.clear()
    p.time.delay(1)