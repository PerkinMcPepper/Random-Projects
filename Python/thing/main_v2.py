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
    def __init__(self, rect, click, draw={"normal": {}}, info = None, hover = None, enabled = True, hidden = False):
        self.rect = rect
        self.click = click
        self.draw = draw
        self.info = info
        self.hover = hover
        self.enabled = enabled
        self.hidden = hidden
    def draw_button(self, surface, pressed):
        if self.hidden:
            return
        if "pressed" in self.draw:
            draw = self.draw[pressed] if pressed else self.draw["normal"]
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
        if "img-rect" in self.draw:
            self.draw["img-rect"] = p.Rect(0, 0, 0, 0).move(self.rect.left - prev_rect.left, self.rect.top - prev_rect.top).inflate(self.rect.width - prev_rect.width, self.rect.height - prev_rect.height)
        return self
        
desktop_shortcuts = [{
    "name": "Inbox",
    "image": "thing/files/inbox_icon.png",
    "rect": p.Rect(30, 30, 75, 75),
    "img-rect": p.Rect(30, 30, 75, 75),
    "func": lambda: exec("windows.append((\"inbox\", p.Rect(290, 110, 700, 500), id + 1, []))\nid += 1", globals()),
    "select-rect": p.Rect(15, 25, 105, 105),
    "text-center": (68, 110),
    "selected": False,
    "timer": -10
    },
    {
    "name": "Calendar",
    "image": "thing/files/calendar_icon.png",
    "rect": p.Rect(30, 130, 75, 75),
    "img-rect": p.Rect(30, 130, 75, 75),
    "func": lambda: exec("windows.append((\"calendar\", p.Rect(290, 110, 700, 500), id + 1, []))\nid += 1", globals()),
    "select-rect": p.Rect(15, 125, 105, 105),
    "text-center": (68, 210),
    "selected": False,
    "timer": -10
    }]
#note to self
#dict structure is name=, image=, rect=, img-rect=, func=, select-rect=, text-center=, selected=, timer=, active=
windows = []
time = ""
date = ""
emails = [{"subject": "Meeting Reminder", "sender": "bob@company.org", "content": "Don't forget about the meeting tomorrow at 10 AM.", "unread": True}]
shutdown_button = Button(
    p.Rect(40, 570, 40, 40),
    lambda: exec("running = False", globals()),
    {"normal": {"image": p.transform.scale(p.image.load("thing/files/shutdown.png").convert_alpha(), (40, 40)),
                "img-rect": p.Rect(40, 570, 40, 40)}},
    info = {"name": "Shutdown"})
random_buttons = [
    Button(p.Rect(20, 670, 125, 40), lambda: exec("start_menu_open = not start_menu_open", globals())),
    shutdown_button]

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

def draw_selections(mouse_before, mouse_after):
    for shortcut in desktop_shortcuts:
        if shortcut["selected"]:
            p.draw.rect(selection_overlay, (0, 128, 255, 128), shortcut["select-rect"])
            p.draw.rect(selection_overlay, (0, 0, 255), shortcut["select-rect"], width=2)
    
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
        if window[0] == "inbox":
            p.draw.rect(screen, (0, 0, 0), window[1].move(10, 10))
            p.draw.rect(screen, (212, 207, 201), window[1].inflate(2, 2))
            p.draw.rect(screen, (212, 207, 201), window[1])
            draw_bevel(window[1], (212, 207, 201), 20, 2)
            title_bar = p.Rect(window[1].left + 2, window[1].top + 2, window[1].width-4, 20)
            screen.blit(make_gradient(title_bar.size, (3, 63, 178), (79, 184, 235)), title_bar.topleft)
            p.draw.rect(screen, (232, 227, 221), (temp := p.Rect(window[1].left + 10, window[1].top + 30, window[1].width//3 - 20, window[1].height - 40))) and draw_bevel(temp, (232, 227, 221), 100, -5)
            p.draw.rect(screen, (232, 227, 221), (temp := p.Rect(window[1].left + window[1].width//3 + 10, window[1].top + 30, (window[1].width*2)//3 - 20, window[1].height - 40))) and draw_bevel(temp, (232, 227, 221), 100, -5)
            text = font.render("Inbox", True, (255, 255, 255))
            text_rect = text.get_rect(center=(window[1].left + text.get_width()//2 + 5, window[1].top + 10))
            screen.blit(text, text_rect)
            img = p.image.load("thing/files/inbox_icon.png").convert_alpha()
            screen.blit(p.transform.scale(img, (20, 20)), (text_rect.right + 5, window[1].top))
            img = p.image.load("thing/files/underline.png").convert_alpha()
            temp_rect = font.render("I", True, (255, 255, 255)).get_rect(topleft=(text_rect.left, text_rect.top - 1))
            temp_surface = p.Surface(temp_rect.size, p.SRCALPHA)
            temp_surface.blit(img, (0, 0))
            screen.blit(temp_surface, (temp_rect.left, temp_rect.top + 7))
            close_button = p.Rect(window[1].right - 3, window[1].top + 2, 16, 16)
            img = p.image.load("thing/files/close.png").convert_alpha()
            screen.blit(p.transform.scale(img, (16, 16)), close_button.topleft)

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

do_startup = False

if do_startup:
    screen.fill((0, 0, 0))
    startup_sound.play()
    while startup_sound.get_num_channels() > 0:
        p.time.delay(1)

p.event.clear()
while running:
    elapsed_time += time_delta
    for event in p.event.get():
        if event.type == p.QUIT:
            running = False
        if event.type == p.MOUSEBUTTONDOWN:
            if event.button == 1 or event.button == 3:
                click_start.play()
            if event.button == 1:
                for shortcut in desktop_shortcuts:
                    if shortcut["rect"].collidepoint(event.pos):
                        pressing.append((shortcut, True))
                for button in random_buttons:
                    if button.rect.collidepoint(event.pos) and button.enabled:
                        pressing.append((button, False))
                if len(pressing) == 0:
                    selection_box = True
                    mouse_before = p.mouse.get_pos()
                    mouse_after = p.mouse.get_pos()
        if event.type == p.MOUSEMOTION:
            if selection_box:
                mouse_after = p.mouse.get_pos()
        if event.type == p.MOUSEBUTTONUP:
            if event.button == 1 or event.button == 3:
                click_end.play()
            if event.button == 1:
                if selection_box:
                    for shortcut in desktop_shortcuts:
                        if p.Rect(min(mouse_before[0], mouse_after[0]), min(mouse_before[1], mouse_after[1]), abs(mouse_after[0] - mouse_before[0]), abs(mouse_after[1] - mouse_before[1])).collidepoint(shortcut["rect"].center):
                            shortcut["selected"] = True
                        else:
                            shortcut["selected"] = False
                selected = ""
                for i, (item, isShortcut) in enumerate(pressing):
                    if isShortcut:
                        if item["rect"].collidepoint(event.pos):
                            if elapsed_time - item["timer"] < 0.5:
                                item["timer"] = -10
                                item["selected"] = False
                                if item["func"]:
                                    item["func"]()
                            else:
                                selected = item["name"]
                                print(f"Selected: {selected}")
                                item["timer"] = elapsed_time
                    else:
                        if item.rect.collidepoint(event.pos):
                            if item.click:
                                item.click()
                if selected != "":
                    for shortcut in desktop_shortcuts[:]:
                        shortcut["selected"] = (shortcut["name"] == selected)
                elif not selection_box:
                    for shortcut in desktop_shortcuts[:]:
                        shortcut["selected"] = False
                pressing.clear()
                selection_box = False
    for (item, isShortcut) in pressing[:]:
        if isShortcut:
            if not item["rect"].collidepoint(p.mouse.get_pos()):
                pressing.remove((item, isShortcut))
        else:
            if not item.rect.collidepoint(p.mouse.get_pos()):
                pressing.remove((item, isShortcut))
    if not selection_box:
        mouse_before = p.mouse.get_pos()
        mouse_after = p.mouse.get_pos()
    draw_background()
    draw_desktop_shortcuts()
    draw_selections(mouse_before, mouse_after)
    draw_taskbar()
    draw_time_date(elapsed_time)
    draw_windows()
    if start_menu_open:
        draw_start_menu()
        shutdown_button.enabled = True
        shutdown_button.draw_button(screen, False)
    else:
        shutdown_button.enabled = False
    p.display.flip()
    time_delta = clock.tick(60)/1000
    selection_overlay.fill((0, 0, 0, 0))

shutdown_sound.play()
screen.fill((0, 0, 0))
p.display.flip()
while shutdown_sound.get_num_channels() > 0:
    p.time.delay(1)