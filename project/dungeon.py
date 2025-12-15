import pygame
import sys
import random

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600

TILE_SIZE = 48
GRID_WIDTH = 16
GRID_HEIGHT = 11
FPS = 60
MAP_HORIZONTAL = (SCREEN_WIDTH - (GRID_WIDTH * TILE_SIZE)) // 2
MAP_VERTICAL = (SCREEN_HEIGHT - (GRID_HEIGHT * TILE_SIZE) - 100) // 2

BG_COLOR = (0,0,0) 
FLOOR = (150,150,150)
WALL = (50,50,50)
PLAYER = (50,100,255)
ENEMY = (200,50,50)
POTION = (50,200,50)
TREASURE = (255,215,0)
TEXT = (255,255,255)
INSTRUCTION_COLOR = (0, 255, 255)

WALKING = "walking"
FIGHTING = "fighting"
GAME_OVER = 'game_over'
VICTORY = "victory"

def make_blocks(color):
    block = pygame.Surface((TILE_SIZE , TILE_SIZE))
    block.fill(color)
    pygame.draw.rect(block, (0,0,0),block.get_rect(),2)
    return block

class Player(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = make_blocks(PLAYER)
        self.rect = self.image.get_rect()
        self.grid_x = x
        self.grid_y = y
        self.update_pos()

        self.hp = 100
        self.max_hp = 100
        self.dmg = 15
        self.potions = 1
        self.score = 0

    def update_pos(self):
        self.rect.x = MAP_HORIZONTAL + (self.grid_x * TILE_SIZE)
        self.rect.y = MAP_VERTICAL + (self.grid_y * TILE_SIZE)

    def move(self,dx,dy):
        self.grid_x += dx
        self.grid_y += dy
        self.update_pos()

    def heal(self):
        if self.potions > 0 and self.hp < self.max_hp:
            self.hp += 30
            if self.hp > self.max_hp:
                self.hp = self.max_hp
            self.potions -= 1
            return True
        return False
    
class Tile(pygame.sprite.Sprite):
    def __init__(self, x, y, type_name, stats = None):
        super().__init__()
        self.grid_x = x
        self.grid_y = y
        self.type = type_name
        self.stats = stats
        self.set_color()

        self.rect = self.image.get_rect()
        self.rect.x = MAP_HORIZONTAL + (self.grid_x * TILE_SIZE)
        self.rect.y = MAP_VERTICAL + (self.grid_y * TILE_SIZE)

    def set_color(self):
        if self.type == 'wall':
            self.image = make_blocks(WALL)
        elif self.type == 'enemy':
            self.image = make_blocks(ENEMY)
        elif self.type == 'potion':
            self.image = make_blocks(POTION)
        elif self.type == 'treasure':
            self.image = make_blocks(TREASURE)
        else:
            self.image = make_blocks(FLOOR)

    def remove_enemy(self):
        self.type = "floor"
        self.set_color()

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH , SCREEN_HEIGHT))
        pygame.display.set_caption("Dungeon")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("Arial", 25)
        self.state = WALKING
        self.log = "Find the treasure!"
        self.target = None
        self.new_game()

    def new_game(self):
        self.all_sprites = pygame.sprite.Group()
        self.tiles = pygame.sprite.Group()
        self.grid = {}
        
        layout = [[0 for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]

        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                if x == 0 or x == GRID_WIDTH -1 or y == 0 or y == GRID_HEIGHT - 1:
                    layout[y][x] = 1
                elif random.random() < 0.1:
                    layout[y][x] = 1

        def get_empty():
            while True:
                x = random.randint(1, GRID_WIDTH - 2)
                y = random.randint(1, GRID_HEIGHT - 2)
                if layout[y][x] == 0:
                    return x , y
                
        player_x , player_y = get_empty()

        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                tile_type = "floor"
                stats = None

                if layout[y][x] == 1:
                    tile_type = "wall"

                tile = Tile(x,y,tile_type)
                self.tiles.add(tile)
                self.grid[(x,y)] = tile

        for _ in range(5):
            enemy_x , enemy_y = get_empty()
            self.grid[(enemy_x,enemy_y)].type = "enemy"
            self.grid[(enemy_x,enemy_y)].stats = {"hp":40, "dmg": 12}
            self.grid[(enemy_x,enemy_y)].set_color()

        for _ in range(3):
            ix,iy = get_empty()
            self.grid[(ix,iy)].type = 'potion'
            self.grid[(ix,iy)].set_color()

        treasure_x, treasure_y = get_empty()
        self.grid[(treasure_x,treasure_y)].type = 'treasure'
        self.grid[(treasure_x,treasure_y)].set_color()

        self.tiles.update()
        self.player = Player(player_x,player_y)

    def run(self):
        while True:
            self.events()
            self.draw()
            self.clock.tick(FPS)

    def events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                self.state = WALKING
                self.log = "Game Reset!"
                self.new_game()
                return

            if self.state == WALKING:
                if event.type == pygame.KEYDOWN:
                    dx , dy = 0 , 0
                    if event.key == pygame.K_UP: 
                        dy = -1
                    if event.key == pygame.K_DOWN: 
                        dy = 1
                    if event.key == pygame.K_LEFT: 
                        dx = -1
                    if event.key == pygame.K_RIGHT: 
                        dx = 1
                    if event.key == pygame.K_p:
                        if self.player.heal():
                            self.log = "Healed 30 HP"
                        else:
                            self.log = "Cannot heal"

                    if dx != 0 or dy != 0:
                        self.check_move(dx, dy)

            elif self.state == FIGHTING:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_a:
                        self.attack_turn()
                    if event.key == pygame.K_h:
                        if self.player.heal():
                            self.log = "Healed! Enemy turn..."
                            self.enemy_turn()
            
            elif self.state in [GAME_OVER, VICTORY]:
                if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                    self.state = WALKING
                    self.log = "New Game Started"
                    self.new_game()

    def check_move(self, dx, dy):
        next_x = self.player.grid_x + dx
        next_y = self.player.grid_y + dy
    
        tile = self.grid.get((next_x, next_y))

        if tile.type == 'wall':
            self.log = "Blocked path"
        elif tile.type == 'enemy':
            self.state = FIGHTING
            self.target = tile
            self.log = "ENEMY! Press 'A' to attack"
        elif tile.type == 'potion':
            self.player.potions += 1
            tile.remove_enemy()
            self.player.move(dx, dy)
            self.log = "Got Potion"
        elif tile.type == 'treasure':
            self.state = VICTORY
            self.player.score += 100
        else:
            self.player.move(dx, dy)

    def attack_turn(self):
        enemy = self.target.stats
        
        crit = False
        if random.random() < 0.2:
            dmg = self.player.dmg * 2
            crit = True
        else:
            dmg = self.player.dmg + random.randint(0, 2)
            
        enemy['hp'] -= dmg
        
        if crit:
            self.log = f"CRITICAL HIT! {dmg} dmg."
        else:
            self.log = f"Hit enemy for {dmg}."

        if enemy['hp'] <= 0:
            self.player.score += 50
            self.log = "Enemy defeated!"
            self.target.remove_enemy()
            self.state = WALKING
            return

        self.enemy_turn()

    def enemy_turn(self):
        dmg = self.target.stats['dmg']
        self.player.hp -= dmg
        self.log += f" Enemy hit you for {dmg}!"
        
        if self.player.hp <= 0:
            self.state = GAME_OVER

    def draw(self):
        self.screen.fill(BG_COLOR)

        for tile in self.tiles:
            dist_x = abs(self.player.grid_x - tile.grid_x)
            dist_y = abs(self.player.grid_y - tile.grid_y)
            
            if dist_x < 4 and dist_y < 4:
                self.screen.blit(tile.image, tile.rect)

        self.screen.blit(self.player.image, self.player.rect)

        ui_y = SCREEN_HEIGHT - 60
        pygame.draw.rect(self.screen, (0,0,0), (0, ui_y - 20, SCREEN_WIDTH, 80))
        
        stats = f"HP: {self.player.hp} | Potions: {self.player.potions} | Score: {self.player.score}"
        txt = self.font.render(stats, True, TEXT)
        self.screen.blit(txt, (20, ui_y))

        log_txt = self.font.render(self.log, True, (200, 200, 200))
        self.screen.blit(log_txt, (20, ui_y + 25))

        controls = ""
        if self.state == WALKING:
            controls = "Arrows: Move | P: Heal | R: Restart"
        elif self.state == FIGHTING:
            controls = "A: Attack | H: Heal | R: Restart"
        elif self.state in [GAME_OVER, VICTORY]:
            controls = "Space: New Game"
        
        inst_txt = self.font.render(controls, True, INSTRUCTION_COLOR)
        inst_rect = inst_txt.get_rect(bottomright=(SCREEN_WIDTH - 20, SCREEN_HEIGHT - 10))
        self.screen.blit(inst_txt, inst_rect)

        if self.state == GAME_OVER:
            center_txt = self.font.render("GAME OVER - Press Space", True, ENEMY)
            self.screen.blit(center_txt, (SCREEN_WIDTH//2 - 100, SCREEN_HEIGHT//2))
        elif self.state == VICTORY:
            center_txt = self.font.render("VICTORY - Press Space", True, TREASURE)
            self.screen.blit(center_txt, (SCREEN_WIDTH//2 - 100, SCREEN_HEIGHT//2))

        pygame.display.flip()

if __name__ == "__main__":
    game = Game()
    game.run()