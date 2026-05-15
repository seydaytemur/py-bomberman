# Multiplayer Bomberman

A simple multiplayer Bomberman/Maze clone developed using Python, Pygame, and Sockets. It operates on a TCP/IP architecture and is playable over a local area network (LAN).

## Features
- **Client-Server Architecture**: A central server handles the game state and collision logic, while clients are responsible for rendering graphics and sending player inputs.
- **Daemon Threads**: Network communication is handled asynchronously via separate background threads to prevent freezing the Pygame user interface.
- **Real-time Gameplay**: Multiple players can connect and battle each other simultaneously on the same map.
- **Collision Detection**: Players are prevented from walking through solid walls on a matrix-based map composed of 0s (paths) and 1s (walls).

## Installation and Execution

### Requirements
- Python 3.x
- `pygame` library

Run the following command in your terminal to install the required dependencies:
```bash
pip install -r requirements.txt
```

### 1. Starting the Server
To play the game, you must **first** start the server that will manage the game world:
```bash
python server.py
```
*(The server will continue listening in the background until you close it. No window will appear; it only prints logs to the terminal.)*

### 2. Starting the Clients (Players)
Once the server is running successfully, you can join the game as the first player by **opening a new terminal window**:
```bash
python client.py
```

If you want to play with a friend (or just test the multiplayer mechanics yourself), simply open **another completely new terminal window** and run the `python client.py` command again. A second game window will appear, and your new character will spawn in a different color at a different corner.

## How to Play
- **Movement**: Keyboard Arrow Keys `↑ ↓ ← →`
- **Drop Bomb**: `SPACE` Bar

**Game Logic**: 
- Your goal is to corner your opponent and trap them within the blast radius of your bomb (which explodes in a cross shape). 
- When you drop a bomb, it appears in black and red and explodes exactly **3 seconds** later.
- The explosion flames will appear on the screen as an orange cross.
- If the explosion touches your character (even if it's your own bomb), you die and **ÖLDÜN! (YOU DIED!)** will appear on the screen. Don't forget to run away quickly from your own bombs!
