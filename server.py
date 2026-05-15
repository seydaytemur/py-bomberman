import socket
import threading
import json
import time
from settings import *

# Server settings
server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.bind((HOST, PORT))
server_socket.listen()
print(f"Sunucu {HOST}:{PORT} adresinde dinliyor...")

clients = []
players = {} # client_address_str : {'x': x, 'y': y, 'color': color, 'alive': True}
bombs = [] # {'x': x, 'y': y, 'time': start_time, 'owner': addr}
explosions = [] # {'x': x, 'y': y, 'time': start_time}

# Give clients different colors
available_colors = [RED, GREEN, BLUE, YELLOW, (255,165,0), (128,0,128)]
color_index = 0

spawn_points = [(1, 1), (13, 13), (1, 13), (13, 1)]

def broadcast(message):
    for client in clients:
        try:
            client.send((json.dumps(message) + "\n").encode())
        except:
            pass

def handle_client(client_socket, address):
    global color_index
    addr_str = f"{address[0]}:{address[1]}"
    
    # Assign color and spawn point
    color = available_colors[color_index % len(available_colors)]
    spawn = spawn_points[color_index % len(spawn_points)]
    color_index += 1
    
    players[addr_str] = {'x': spawn[0], 'y': spawn[1], 'color': color, 'alive': True}
    
    # Send map to client (optional, map is in settings anyway, we will just tell them their ID)
    init_data = {"type": "init", "id": addr_str}
    client_socket.send((json.dumps(init_data) + "\n").encode())
    
    while True:
        try:
            data = client_socket.recv(1024).decode()
            if not data:
                break
            
            # Since multiple JSONs can be sent together separated by newline, split by newline
            for line in data.split("\n"):
                if not line.strip():
                    continue
                message = json.loads(line)
                
                if not players[addr_str]['alive']:
                    continue # Dead players can't do anything
                
                if message['type'] == 'move':
                    new_x = players[addr_str]['x'] + message['dx']
                    new_y = players[addr_str]['y'] + message['dy']
                    
                    # Validate movement
                    if MAP[new_y][new_x] == 0:
                        players[addr_str]['x'] = new_x
                        players[addr_str]['y'] = new_y
                
                elif message['type'] == 'bomb':
                    # Add bomb
                    bomb = {
                        'x': players[addr_str]['x'],
                        'y': players[addr_str]['y'],
                        'time': time.time() + 3, # Explodes in 3 seconds
                        'owner': addr_str
                    }
                    bombs.append(bomb)
        except Exception as e:
            # print(f"Client {addr_str} error: {e}")
            break
            
    # Disconnect
    print(f"Client {addr_str} ayrildi.")
    if client_socket in clients:
        clients.remove(client_socket)
    if addr_str in players:
        del players[addr_str]
    client_socket.close()

def game_loop():
    while True:
        current_time = time.time()
        
        # Check bombs
        new_bombs = []
        for bomb in bombs:
            if current_time >= bomb['time']:
                # Explode!
                exp_x, exp_y = bomb['x'], bomb['y']
                # Determine explosion area (simple: current cell, up, down, left, right)
                explosion_cells = [(exp_x, exp_y)]
                if MAP[exp_y-1][exp_x] == 0: explosion_cells.append((exp_x, exp_y-1))
                if MAP[exp_y+1][exp_x] == 0: explosion_cells.append((exp_x, exp_y+1))
                if MAP[exp_y][exp_x-1] == 0: explosion_cells.append((exp_x-1, exp_y))
                if MAP[exp_y][exp_x+1] == 0: explosion_cells.append((exp_x+1, exp_y))
                
                for cell in explosion_cells:
                    explosions.append({'x': cell[0], 'y': cell[1], 'time': current_time + 0.5})
                    # Check player collision with explosion
                    for p_id, p_data in players.items():
                        if p_data['x'] == cell[0] and p_data['y'] == cell[1]:
                            p_data['alive'] = False
            else:
                new_bombs.append(bomb)
        
        bombs[:] = new_bombs
        
        # Clean up explosions
        explosions[:] = [e for e in explosions if current_time < e['time']]
        
        # Broadcast state
        state = {
            "type": "state",
            "players": players,
            "bombs": [{"x": b["x"], "y": b["y"]} for b in bombs],
            "explosions": [{"x": e["x"], "y": e["y"]} for e in explosions]
        }
        broadcast(state)
        time.sleep(1/FPS)

# Start game loop thread
game_thread = threading.Thread(target=game_loop, daemon=True)
game_thread.start()

while True:
    client_socket, address = server_socket.accept()
    print(f"Yeni baglanti: {address}")
    clients.append(client_socket)
    
    client_thread = threading.Thread(target=handle_client, args=(client_socket, address))
    client_thread.start()
