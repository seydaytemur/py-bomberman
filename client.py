import pygame
import socket
import threading
import json
import sys
from settings import *

# Initialize Pygame
pygame.init()
screen = pygame.display.set_mode((MAP_WIDTH * TILE_SIZE, MAP_HEIGHT * TILE_SIZE))
pygame.display.set_caption("Multiplayer Bomberman")
clock = pygame.time.Clock()

# Network setup
client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
try:
    client_socket.connect((HOST, PORT))
except Exception as e:
    print(f"Sunucuya baglanilamadi: {e}")
    sys.exit()

# Shared state
shared_state = {
    "players": {},
    "bombs": [],
    "explosions": []
}
my_id = None
running = True

def receive_data():
    global my_id, running
    while running:
        try:
            data = client_socket.recv(4096).decode()
            if not data:
                print("Sunucu baglantisi koptu.")
                running = False
                break
            
            for line in data.split("\n"):
                if not line.strip():
                    continue
                try:
                    message = json.loads(line)
                    if message["type"] == "init":
                        my_id = message["id"]
                    elif message["type"] == "state":
                        shared_state["players"] = message["players"]
                        shared_state["bombs"] = message["bombs"]
                        shared_state["explosions"] = message["explosions"]
                except json.JSONDecodeError:
                    pass
        except Exception as e:
            if running:
                print(f"Baglanti hatasi: {e}")
            running = False
            break

# Start receiving thread
recv_thread = threading.Thread(target=receive_data, daemon=True)
recv_thread.start()

def send_message(msg):
    try:
        client_socket.send((json.dumps(msg) + "\n").encode())
    except:
        pass

def draw_grid():
    for y in range(MAP_HEIGHT):
        for x in range(MAP_WIDTH):
            rect = pygame.Rect(x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE)
            if MAP[y][x] == 1:
                pygame.draw.rect(screen, GRAY, rect)
                pygame.draw.rect(screen, BLACK, rect, 1) # Border
            else:
                pygame.draw.rect(screen, WHITE, rect)
                pygame.draw.rect(screen, (220, 220, 220), rect, 1) # Faint grid

def draw_players():
    for p_id, p_data in shared_state["players"].items():
        if not p_data["alive"]:
            continue # Don't draw dead players
        x = p_data["x"] * TILE_SIZE
        y = p_data["y"] * TILE_SIZE
        # Ensure color is a tuple
        color = tuple(p_data["color"]) if isinstance(p_data["color"], list) else p_data["color"]
        rect = pygame.Rect(x + 5, y + 5, TILE_SIZE - 10, TILE_SIZE - 10)
        pygame.draw.rect(screen, color, rect)
        if p_id == my_id:
            # Highlight my player
            pygame.draw.rect(screen, BLACK, rect, 2)

def draw_bombs():
    for bomb in shared_state["bombs"]:
        x = bomb["x"] * TILE_SIZE + TILE_SIZE // 2
        y = bomb["y"] * TILE_SIZE + TILE_SIZE // 2
        pygame.draw.circle(screen, BLACK, (x, y), TILE_SIZE // 3)
        pygame.draw.circle(screen, RED, (x, y), TILE_SIZE // 4)

def draw_explosions():
    for exp in shared_state["explosions"]:
        x = exp["x"] * TILE_SIZE
        y = exp["y"] * TILE_SIZE
        rect = pygame.Rect(x, y, TILE_SIZE, TILE_SIZE)
        pygame.draw.rect(screen, (255, 140, 0), rect) # Orange explosion

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                send_message({"type": "move", "dx": 0, "dy": -1})
            elif event.key == pygame.K_DOWN:
                send_message({"type": "move", "dx": 0, "dy": 1})
            elif event.key == pygame.K_LEFT:
                send_message({"type": "move", "dx": -1, "dy": 0})
            elif event.key == pygame.K_RIGHT:
                send_message({"type": "move", "dx": 1, "dy": 0})
            elif event.key == pygame.K_SPACE:
                send_message({"type": "bomb"})

    screen.fill(BLACK)
    
    draw_grid()
    draw_bombs()
    draw_explosions()
    draw_players()
    
    # If dead, draw text
    if my_id and my_id in shared_state["players"] and not shared_state["players"][my_id]["alive"]:
        font = pygame.font.SysFont(None, 48)
        text = font.render("ÖLDÜN!", True, RED)
        text_rect = text.get_rect(center=(MAP_WIDTH*TILE_SIZE/2, MAP_HEIGHT*TILE_SIZE/2))
        screen.blit(text, text_rect)

    pygame.display.flip()
    clock.tick(FPS)

client_socket.close()
pygame.quit()
