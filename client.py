from pygame import *
import socket
import json
from threading import Thread

WIDTH, HEIGHT = 800, 600
init()
screen = display.set_mode((WIDTH, HEIGHT))
clock = time.Clock()
display.set_caption("Пінг-Понг")

font_win = font.Font(None, 72)
font_main = font.Font(None, 36)
font_title = font.Font(None, 96)
font_button = font.Font(None, 44)

player_name = "Гравець"


def connect_to_server():
    while True:
        try:
            client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            client.connect(('localhost', 8080))
            buffer = ""
            game_state = {}
            my_id = int(client.recv(24).decode())
            return my_id, game_state, buffer, client
        except:
            pass


def receive():
    global buffer, game_state, game_over
    while not game_over:
        try:
            data = client.recv(1024).decode()
            buffer += data
            while "\n" in buffer:
                packet, buffer = buffer.split("\n", 1)
                if packet.strip():
                    game_state = json.loads(packet)
        except:
            game_state["winner"] = -1
            break


def draw_button(rect_, text, mouse_pos):
    hovered = rect_.collidepoint(mouse_pos)
    color = (90, 90, 200) if hovered else (60, 60, 140)
    draw.rect(screen, color, rect_, border_radius=12)
    draw.rect(screen, (255, 255, 255), rect_, 2, border_radius=12)
    label = font_button.render(text, True, (255, 255, 255))
    screen.blit(label, label.get_rect(center=rect_.center))


def settings_screen():
    global player_name
    name = player_name
    input_rect = Rect(WIDTH // 2 - 200, 250, 400, 55)
    back_rect = Rect(WIDTH // 2 - 120, 400, 240, 60)

    while True:
        mouse_pos = mouse.get_pos()
        for e in event.get():
            if e.type == QUIT:
                quit()
                raise SystemExit
            if e.type == KEYDOWN:
                if e.key == K_RETURN:
                    player_name = name.strip() or "Гравець"
                    return
                if e.key == K_ESCAPE:
                    return
                if e.key == K_BACKSPACE:
                    name = name[:-1]
                elif e.unicode and e.unicode.isprintable() and len(name) < 14:
                    name += e.unicode
            if e.type == MOUSEBUTTONDOWN and e.button == 1:
                if back_rect.collidepoint(e.pos):
                    player_name = name.strip() or "Гравець"
                    return

        screen.fill((30, 30, 45))
        title = font_win.render("Налаштування", True, (255, 255, 255))
        screen.blit(title, title.get_rect(center=(WIDTH // 2, 120)))

        hint = font_main.render("Введіть своє ім'я:", True, (200, 200, 200))
        screen.blit(hint, hint.get_rect(center=(WIDTH // 2, 220)))

        draw.rect(screen, (255, 255, 255), input_rect, border_radius=8)
        draw.rect(screen, (0, 200, 120), input_rect, 3, border_radius=8)
        name_surface = font_button.render(name + "|", True, (20, 20, 20))
        screen.blit(name_surface, (input_rect.x + 15, input_rect.y + 12))

        draw_button(back_rect, "Назад", mouse_pos)

        display.update()
        clock.tick(60)


def main_menu():
    play_rect = Rect(WIDTH // 2 - 150, 230, 300, 65)
    settings_rect = Rect(WIDTH // 2 - 150, 320, 300, 65)
    exit_rect = Rect(WIDTH // 2 - 150, 410, 300, 65)

    while True:
        mouse_pos = mouse.get_pos()
        for e in event.get():
            if e.type == QUIT:
                quit()
                raise SystemExit
            if e.type == MOUSEBUTTONDOWN and e.button == 1:
                if play_rect.collidepoint(e.pos):
                    return
                if settings_rect.collidepoint(e.pos):
                    settings_screen()
                if exit_rect.collidepoint(e.pos):
                    quit()
                    raise SystemExit

        screen.fill((30, 30, 45))
        title = font_title.render("ПІНГ-ПОНГ", True, (255, 215, 0))
        screen.blit(title, title.get_rect(center=(WIDTH // 2, 120)))

        draw_button(play_rect, "Грати", mouse_pos)
        draw_button(settings_rect, "Налаштування", mouse_pos)
        draw_button(exit_rect, "Вихід", mouse_pos)

        name_label = font_main.render(f"Гравець: {player_name}", True, (200, 200, 200))
        screen.blit(name_label, name_label.get_rect(center=(WIDTH // 2, 540)))

        display.update()
        clock.tick(60)


main_menu()

screen.fill((0, 0, 0))
connecting_text = font_main.render("Підключення до сервера...", True, (255, 255, 255))
screen.blit(connecting_text, connecting_text.get_rect(center=(WIDTH // 2, HEIGHT // 2)))
display.update()

game_over = False
winner = None
you_winner = None
my_id, game_state, buffer, client = connect_to_server()
Thread(target=receive, daemon=True).start()

while True:
    for e in event.get():
        if e.type == QUIT:
            exit()

    if "countdown" in game_state and game_state["countdown"] > 0:
        screen.fill((0, 0, 0))
        countdown_text = font.Font(None, 72).render(str(game_state["countdown"]), True, (255, 255, 255))
        screen.blit(countdown_text, (WIDTH // 2 - 20, HEIGHT // 2 - 30))
        display.update()
        continue

    if "winner" in game_state and game_state["winner"] is not None:
        screen.fill((0, 0, 0))

        if you_winner is None:
            if game_state["winner"] == my_id:
                you_winner = True
            else:
                you_winner = False

        if you_winner:
            text = "Ти переміг!"
        else:
            text = "Пощастить наступним разом!"

        win_text = font_win.render(text, True, (255, 215, 0))
        text_rect = win_text.get_rect(center=(WIDTH // 2, HEIGHT // 2))
        screen.blit(win_text, text_rect)

        text = font_win.render('К - рестарт', True, (255, 215, 0))
        text_rect = text.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 120))
        screen.blit(text, text_rect)

        display.update()
        continue

    if game_state:
        screen.fill((30, 30, 30))
        draw.rect(screen, (0, 255, 0), (20, game_state['paddles']['0'], 20, 100))
        draw.rect(screen, (255, 0, 255), (WIDTH - 40, game_state['paddles']['1'], 20, 100))
        draw.circle(screen, (255, 255, 255), (game_state['ball']['x'], game_state['ball']['y']), 10)
        score_text = font_main.render(f"{game_state['scores'][0]} : {game_state['scores'][1]}", True, (255, 255, 255))
        screen.blit(score_text, (WIDTH // 2 - 25, 20))

        name_text = font_main.render(player_name, True, (200, 200, 200))
        screen.blit(name_text, (20, 20))

        if game_state['sound_event']:
            if game_state['sound_event'] == 'wall_hit':
                pass
            if game_state['sound_event'] == 'platform_hit':
                pass

    else:
        screen.fill((0, 0, 0))
        wating_text = font_main.render("Очікування гравців...", True, (255, 255, 255))
        screen.blit(wating_text, (WIDTH // 2 - 25, 20))

    display.update()
    clock.tick(60)

    keys = key.get_pressed()
    if keys[K_w]:
        client.send(b"UP")
    elif keys[K_s]:
        client.send(b"DOWN")