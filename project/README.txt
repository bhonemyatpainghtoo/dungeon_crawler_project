===========================================================
PROJECT: The Dungeon Crawler
AUTHOR: Bhone Myat Paing Htoo
DATE: 15th December 2025
===========================================================

GAME CONCEPT
This project is a turn-based dungeon crawler game developed using Python and Pygame.
It is inspired by the previous class assignment but extended with a map system and advanced turn-based combat.

The goal is to navigate the "Fog of War" to find the Golden Treasure without running out of Health.

HOW TO RUN THE GAME
1. Ensure Python 3.x is installed.
2. Install Pygame: pip install pygame
3. Run the game: python main.py

CONTROLS
The controls change depending on the game state (shown on screen):
- WALKING: Arrow Keys to move, P to Heal.
- COMBAT: 'A' to Attack, 'H' to Heal.
- GLOBAL: 'R' to Restart at any time.

--- IMPLEMENTED CLASSES & FEATURES ---

1. Class Player
   - Manages stats (HP, Potions, Score) and grid movement logic.

2. Class Tile
   - Represents the environment. Uses a `type` system to differentiate between Walls, Floors, Enemies, and Items.
   - Generates its own graphics using `make_blocks()` (no external assets needed).

3. Class Game
   - Controls the Main Loop and State Machine (Walking vs Fighting).
   - Handles Procedural Generation (Random Map Creation).
   - Implements the Fog of War rendering logic.

--- EXTRA FEATURES ---
- Fog of War: Tiles are hidden until the player gets close.
- Critical Hits: 20% chance to deal double damage in combat.
- Random Maps: Every game generates a unique layout.