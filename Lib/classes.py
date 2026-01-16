import pygame, json
from Lib.constants import *
from Lib.network import Network
from pytmx.util_pygame import load_pygame
from random import choice, gauss
from math import ceil, hypot
from typing import Literal


def draw_text(screen: pygame.Surface, msg: str, tam: int, pos: tuple[int, int],  color: str, shadow: None | tuple[int, int, str] = None):
    font = pygame.font.SysFont('04b19', tam)
    if shadow:
        msg_formatada = font.render(msg, True, shadow[2])
        screen.blit(msg_formatada, msg_formatada.get_rect(topleft=(pos[0] + shadow[0], pos[1] + shadow[1])))
    msg_formatada = font.render(msg, True, color)
    screen.blit(msg_formatada, msg_formatada.get_rect(topleft=pos))


def wavefront_map(matrix: list[list[int]], start: tuple) -> list[list[int]]:
    matrix = [row[:] for row in matrix]
    positions = [start]
    distance = 0

    while positions:
        for position in positions:
            matrix[position[0]][position[1]] = distance
        
        new_positions = []
        for position in positions:
            if position[0] - 1 in range(len(matrix)) and matrix[position[0] - 1][position[1]] is None and (position[0] - 1, position[1]) not in new_positions:
                new_positions.append((position[0] - 1, position[1]))
            if position[0] + 1 in range(len(matrix)) and matrix[position[0] + 1][position[1]] is None and (position[0] + 1, position[1]) not in new_positions:
                new_positions.append((position[0] + 1, position[1]))
            if position[1] - 1 in range(len(matrix[0])) and matrix[position[0]][position[1] - 1] is None and (position[0], position[1] - 1) not in new_positions:
                new_positions.append((position[0], position[1] - 1))
            if position[1] + 1 in range(len(matrix[0])) and matrix[position[0]][position[1] + 1] is None and (position[0], position[1] + 1) not in new_positions:
                new_positions.append((position[0], position[1] + 1))
        positions = new_positions
        distance += 1
    
    return matrix


def scale_map(mapa: list[list[int]], scale: int) -> list[list[int]]:
    new_mapa = []
    for row in range(len(mapa) * scale):
        new_row = []
        for col in range(len(mapa[0]) * scale):
            new_row.append(mapa[row // scale][col // scale])
        new_mapa.append(new_row)
    return new_mapa


def change_weights(weights: list, sigma: float) -> list:
    new_weights = []
    for c in range(len(weights)):
        layer = []
        for n in range(len(weights[c])):
            neuron = []
            for i in range(len(weights[c][n])):
                weight = weights[c][n][i] + gauss(0, sigma)
                weight = max(min(weight, 1), -1)
                neuron.append(weight)
            layer.append(neuron)
        new_weights.append(layer)
    return new_weights


def change_biases(biases: list, sigma: float) -> list:
    new_biases = []
    for l in range(len(biases)):
        bias = []
        for c in range(len(biases[l])):
            bias_value = biases[l][c] + gauss(0, sigma)
            bias_value = max(min(bias_value, 1), -1)
            bias.append(bias_value)
        new_biases.append(bias)
    return new_biases


class Mapa:
    def __init__(self, mapa_idx: int):
        self.carregar_mapa(mapa_idx)

    def carregar_mapa(self, mapa_idx: int) -> None:
        self.mapa = load_pygame(os.path.join(MAPS_PATH, f'Mapa {mapa_idx}/Data/tmx/Mapa.tmx').replace('\\', '/'))
        self.width, self.height = self.mapa.width, self.mapa.height
        self.sprite_group_superficie = pygame.sprite.Group()
        self.criar_tiles()
        self.background_config(mapa_idx)
    
    def criar_tiles(self) -> None:
        layers = self.mapa.get_layer_by_name('Collision Block')
        for x, y, surface in layers.tiles(): # type: ignore
            self.sprite_group_superficie.add(Tile((x * TILE_SIZE, y * TILE_SIZE), surface))
    
    def background_config(self, mapa_idx: int) -> None:
        self.background = pygame.image.load(os.path.join(MAPS_PATH, f'Mapa {mapa_idx}/Assets/Backgrounds/Background.jpg').replace('\\', '/'))
        self.backgrounds = []
        vezes = self.width * TILE_SIZE // self.background.get_width()
        if vezes < 1:
            vezes = 1
        for n in range(vezes):
            self.backgrounds.append(self.background)

    def draw_mapa(self, screen: pygame.Surface, scroll: int) -> None:
        for layer in self.mapa.layers:
            if layer.name != 'Collision Block' and hasattr(layer, 'data'):
                for x, y, surface in layer.tiles():
                    screen.blit(surface, (x * TILE_SIZE + scroll, y * TILE_SIZE))
        for objetos in self.mapa.objects:
            screen.blit(pygame.transform.rotate(objetos.image, -objetos.rotation), (objetos.x + scroll, objetos.y)) # type: ignore
    
    def draw_background(self, screen: pygame.Surface, scroll: int, parallax: bool) -> None:
        for idx, background in enumerate(self.backgrounds):
            screen.blit(background, (idx * background.get_width() + scroll // 4 if parallax else scroll, 0))
    
    def mover_cenario(self, scroll: int) -> None:
        for tile in self.sprite_group_superficie:
            tile.mover(scroll)


class Tile(pygame.sprite.Sprite):
    def __init__(self, pos: tuple, surface: pygame.Surface):
        pygame.sprite.Sprite.__init__(self)
        self.image = surface
        self.rect = self.image.get_rect(topleft = pos)
        self.rect_colision = self.rect
        self.x_origin = pos[0]
    
    def mover(self, scroll: int) -> None:
        self.rect.x = self.x_origin + scroll


class SpriteSheet:
    def __init__(self, sprite_sheet_path: str, size: tuple):
        sprite_sheet = pygame.image.load(sprite_sheet_path).convert_alpha()
        width = sprite_sheet.get_width()
        height = sprite_sheet.get_height()
        self.sprite = []
        self.sprite_flipped = []
        for l in range(0, height, size[1]):
            for c in range(0, width, size[0]):
                sprite = sprite_sheet.subsurface((c, l, size[0], size[1]))
                self.sprite.append(sprite)
                sprite = pygame.transform.flip(sprite, True, False)
                self.sprite_flipped.append(sprite)
    
    def get_sprites(self, flip: bool = False) -> list:
        return self.sprite_flipped if flip else self.sprite
    

class Personagem(pygame.sprite.Sprite):
    def __init__(self, pos: tuple, life: int, face_right: bool):
        pygame.sprite.Sprite.__init__(self)
        self.life = life
        self.life_dano = self.life
        self.life_show = self.life
        self.max_life = self.life
        self.x_pos, self.y_pos = pos
        self.face_right = face_right
    
    def damage(self, dano: int) -> None:
        self.life -= dano
        if self.life < 0:
            self.life = 0
        self.life_show = self.life
    
    def draw_life_bar(self, display_surface: pygame.Surface, width: int) -> None:
        if self.life_dano > self.life:
            self.life_dano -= 2
        if self.life_show < self.life:
            self.life_show += 2
            self.life_dano = self.life_show
        pygame.draw.rect(display_surface, (48, 48, 64), (self.x_pos + 18, self.y_pos - 20, width, 16), border_radius=5) # Gambiarra...
        pygame.draw.rect(display_surface, (255, 0, 0), (self.x_pos + 18, self.y_pos - 20, self.life_dano / self.max_life * width, 16), border_radius=5) # Gambiarra...
        pygame.draw.rect(display_surface, (0, 255, 0), (self.x_pos + 18, self.y_pos - 20, self.life_show / self.max_life * width, 16), border_radius=5) # Gambiarra...
        pygame.draw.rect(display_surface, (48, 48, 64), (self.x_pos + 18, self.y_pos - 20, width, 16), 2, border_radius=5) # Gambiarra...


class Projetil(pygame.sprite.Sprite):
    def __init__(self, dano: int):
        pygame.sprite.Sprite.__init__(self)
        self.dano = dano
    
    def colisao(self, sprite_groups: pygame.sprite.GroupSingle | pygame.sprite.Group) -> bool:
        for sprite_group in sprite_groups:
            for item in pygame.sprite.spritecollide(self, sprite_group, False, pygame.sprite.collide_mask): # type: ignore
                if isinstance(item, Personagem):
                    item.damage(self.dano)
                return True
        return False


class CapivaraIsa(Personagem):
    def __init__(self, pos: tuple, life: int, face_right: bool, screen: pygame.Surface, sprite_group_inimigos: pygame.sprite.Group, sprite_group_projeteis: pygame.sprite.Group, sprite_group_superficie: pygame.sprite.Group):
        Personagem.__init__(self, pos, life, face_right)
        self.set_skin('normal')
        self.screen = screen
        self.sprite_group_inimigos = sprite_group_inimigos
        self.sprite_group_projeteis = sprite_group_projeteis
        self.sprite_group_superficie = sprite_group_superficie
        self.balas_cadencia = 0
        self.image_idx = 0
        self.estado = 'IDLE'
        self.speed_animation = self.sprites_sheets[self.estado][1]
        self.velocidade_y = 0
        self.pulando = False
        self.select_animation()
        self.exibicao_config()
    
    def set_skin(self, skin: str) -> None:
        sprite_sheet_idle = SpriteSheet(os.path.join(SPRITES_PATH, f'Capivara Sprites/capivara_tatica_parada.png').replace('\\', '/'), (96, 96))
        sprite_sheet_run = SpriteSheet(os.path.join(SPRITES_PATH, f'Capivara Sprites/capivara_tatica_andando.png').replace('\\', '/'), (96, 96))
        sprite_sheet_jump = SpriteSheet(os.path.join(SPRITES_PATH, f'Capivara Sprites/capivara_tatica_pulando.png').replace('\\', '/'), (96, 96))
        sprite_sheet_death = SpriteSheet(os.path.join(SPRITES_PATH, f'Capivara Sprites/capivara_tatica_morrendo.png').replace('\\', '/'), (96, 96))
        self.sprites_sheets = {
            'IDLE': (sprite_sheet_idle, 0.15),
            'RUN': (sprite_sheet_run, 0.25),
            'JUMP': (sprite_sheet_jump, 0.25),
            'DEATH': (sprite_sheet_death, 0.25)
        }
    
    def update(self) -> None:
        estado_antes = self.estado
        self.deslocamento_x = self.deslocamento_y = 0
        self.gravidade()
        if self.life_dano > 0: # Talvez usar o `life_show`
            # self.draw_life_bar(self.screen, 72)
            self.trocar_estado()
            self.atirar()
            if estado_antes != self.estado:
                self.image_idx = 0
            self.pular()
            self.select_animation()
            # self.animar()
            self.exibicao_config()
            self.colisao()
            # PARAR A CAPIVARA ==============================================
            if self.rect_colision.left >= 225 and not self.face_right or self.rect_colision.right <= 675 and self.face_right:
                self.mover()
            self.y_pos += self.deslocamento_y
        elif self.image_idx is not None:
            self.estado = 'DEATH'
            if estado_antes != self.estado:
                self.image_idx = 0
            self.select_animation()
            self.image_idx += self.speed_animation
            if self.image_idx >= len(self.sprites_atual):
                self.image_idx = None
            self.exibicao_config()
            self.colisao()
            self.y_pos += self.deslocamento_y
    
    def pular(self) -> None:
        if (self.keys[pygame.K_w] or self.keys[pygame.K_UP] or self.keys[pygame.K_SPACE]) and not self.pulando and self.colisao()[1]:
            self.estado = 'JUMP'
            self.velocidade_y = -15
            self.pulando = True
    
    def exibicao_config(self) -> None:
        if self.image_idx is not None:
            self.image = self.sprites_atual[int(self.image_idx)]
            self.mask = pygame.mask.from_surface(self.image)
            self.rect = self.image.get_rect(topleft = (self.x_pos, self.y_pos))
            self.rect_colision = pygame.Rect(self.x_pos + 10, self.y_pos + 25, 75, 50)
    
    def trocar_estado(self) -> None:
        self.keys = pygame.key.get_pressed()
        if self.keys[pygame.K_a] or self.keys[pygame.K_LEFT]:
            self.face_right = False
            self.estado = 'RUN'
            self.deslocamento_x = -SPEED
        elif self.keys[pygame.K_d] or self.keys[pygame.K_RIGHT]:
            self.face_right = True
            self.estado = 'RUN'
            self.deslocamento_x = SPEED
        else:
            self.estado = 'IDLE'
        if self.pulando:
            self.estado = 'JUMP'

    def select_animation(self) -> None:
        sprite_sheet = self.sprites_sheets[self.estado][0]
        self.speed_animation = self.sprites_sheets[self.estado][1]
        self.sprites_atual = sprite_sheet.get_sprites(not self.face_right)
    
    def atirar(self) -> None:
        if self.keys[pygame.K_f] and self.balas_cadencia == 0:
            self.balas_cadencia = 5
            if self.face_right:
                self.sprite_group_projeteis.add(Bala((self.x_pos + 60, self.y_pos + 63), 28, 0, 10, (12, 6),  [self.sprite_group_inimigos, self.sprite_group_superficie])) # type: ignore
            else:
                self.sprite_group_projeteis.add(Bala((self.x_pos + 40, self.y_pos + 63), -28, 0, 10, (12, 6),  [self.sprite_group_inimigos, self.sprite_group_superficie])) # type: ignore
            self.shooting_music.play() # type: ignore
        if self.balas_cadencia > 0:
            self.balas_cadencia -= 1
    
    def gravidade(self) -> None:
        self.velocidade_y += GRAVITY
        self.deslocamento_y = self.velocidade_y
    
    def mover(self) -> None:
        self.x_pos += self.deslocamento_x
    
    def animar(self) -> None:
        self.image_idx += self.speed_animation # type: ignore
        if self.image_idx >= len(self.sprites_atual) and self.estado != 'JUMP':
            self.image_idx = 0
        elif self.image_idx >= len(self.sprites_atual) and self.estado == 'JUMP':
            self.image_idx = 1
        if self.estado == 'JUMP' and self.velocidade_y > 0 and self.image_idx >= 8:
            self.image_idx = 5
    
    def colisao(self) -> list[bool]:
        colisions = [False, False]
        for group in [self.sprite_group_superficie, self.sprite_group_inimigos]:
            for sprite in group:
                if sprite.rect_colision.colliderect(self.rect_colision.x + self.deslocamento_x, self.rect_colision.y, self.rect_colision.width, self.rect_colision.height):
                    self.deslocamento_x = 0
                    colisions[0] = True
                elif sprite.rect_colision.colliderect(self.rect_colision.x, self.rect_colision.y + ceil(self.velocidade_y), self.rect_colision.width, self.rect_colision.height):
                    if self.velocidade_y > 0:
                        self.deslocamento_y = sprite.rect_colision.top - self.rect_colision.bottom
                        self.pulando = False
                    if self.velocidade_y < 0:
                        self.deslocamento_y = self.rect_colision.top - sprite.rect_colision.bottom
                    self.velocidade_y = 0
                    colisions[1] = True
        return colisions


class Bala(Projetil):
    def __init__(self, pos: tuple, velocidade_x: int, velocidade_y, dano: int, size: tuple, sprite_group_inimigos: pygame.sprite.Group) -> None:
        Projetil.__init__(self, dano)
        self.image = pygame.Surface(size)
        self.image.fill((255, 122, 0))
        self.mask = pygame.mask.from_surface(self.image)
        self.rect = self.image.get_rect(center=pos)
        self.velocidade_x = velocidade_x
        self.velocidade_y = velocidade_y
        self.sprite_group_inimigos = sprite_group_inimigos
    
    def update(self) -> None:
        self.rect.x += self.velocidade_x
        self.rect.y += self.velocidade_y
        if self.rect.right < 0 or self.rect.left > WIDTH or self.rect.bottom < 0 or self.rect.top > HEIGHT or self.colisao(self.sprite_group_inimigos):
            self.kill()


class Aguia(Personagem):
    def __init__(self, pos: tuple, life: int, face_right: bool, screen: pygame.Surface, sprite_group_inimigos: pygame.sprite.Group, sprite_group_projeteis: pygame.sprite.Group, sprite_group_superficie: pygame.sprite.Group, weights: list, biases: list):
        Personagem.__init__(self, pos, life, face_right)
        self.screen = screen
        self.sprite_group_inimigos = sprite_group_inimigos
        self.sprite_group_projeteis = sprite_group_projeteis
        self.sprite_group_superficie = sprite_group_superficie
        self.image_idx = 0
        self.state = 'IDLE'
        self.speed_y = 0
        self.jumped = False
        self.score = []
        self.sprites_config()
        self.select_animation()
        self.display_config()
        self.init_sensors()
        with open(os.path.join(MAIN_PATH, 'data_network.json').replace('\\', '/'), 'r') as f:
            data = json.load(f)
            self.network = Network(data['structure'], weights, data['weights_initialization'], biases)
    
    def sprites_config(self):
        sprite_sheet_idle = SpriteSheet(os.path.join(SPRITES_PATH, f'Aguia Sprites/aguia_parada.png').replace('\\', '/'), (128, 128))
        sprite_sheet_run = SpriteSheet(os.path.join(SPRITES_PATH, f'Aguia Sprites/aguia_andando.png').replace('\\', '/'), (128, 128))
        sprite_sheet_jump = SpriteSheet(os.path.join(SPRITES_PATH, f'Aguia Sprites/aguia_pulando.png').replace('\\', '/'), (128, 128))
        sprite_sheet_death = SpriteSheet(os.path.join(SPRITES_PATH, f'Aguia Sprites/aguia_morrendo.png').replace('\\', '/'), (128, 128))
        self.sprites_sheets = {
            'IDLE': (sprite_sheet_idle, 0.15),
            'RUN': (sprite_sheet_run, 0.2),
            'JUMP': (sprite_sheet_jump, 1),
            'DEATH': (sprite_sheet_death, 0.2)
        }
    
    def select_animation(self):
        sprite_sheet = self.sprites_sheets[self.state][0]
        self.sprites_used = sprite_sheet.get_sprites(not self.face_right)
        self.speed_animation = self.sprites_sheets[self.state][1]
    
    def liven(self):
        self.image_idx += self.speed_animation
        if self.image_idx >= len(self.sprites_used):
            self.image_idx = 0
    
    def display_config(self):
        if self.image_idx is not None:
            self.image = self.sprites_used[int(self.image_idx)]
            self.mask = pygame.mask.from_surface(self.image)
            self.rect = self.image.get_rect(topleft = (self.x_pos, self.y_pos))
            self.rect_colision = pygame.Rect(self.x_pos + 24, self.y_pos + 25, 80, 85)
    
    def draw_life_bar(self): # type: ignore
        if self.life_dano > self.life:
            self.life_dano -= 4
        if self.life_show < self.life:
            self.life_show += 4
            self.life_dano = self.life_show
        pygame.draw.rect(self.screen, (48, 48, 64), (20, 20, WIDTH - 40, 20), border_radius=5)
        pygame.draw.rect(self.screen, (255, 0, 0), (20, 20, self.life_dano / self.max_life * (WIDTH - 40), 20), border_radius=5)
        pygame.draw.rect(self.screen, (0, 255, 0), (20, 20, self.life_show / self.max_life * (WIDTH - 40), 20), border_radius=5)
        pygame.draw.rect(self.screen, (48, 48, 64), (20, 20, WIDTH - 40, 20), 2, border_radius=5)

    def init_sensors(self):
        self.sensor_group = SensorGroup()
        self.sensor_group.add_sensor(Sensor(self.rect_colision.center, 'N'))
        self.sensor_group.add_sensor(Sensor(self.rect_colision.center, 'S'))
        self.sensor_group.add_sensor(Sensor(self.rect_colision.center, 'E'))
        self.sensor_group.add_sensor(Sensor(self.rect_colision.center, 'W'))

    def update(self, limits: tuple, scrolled: int):
        state_before = self.state
        self.speed_y += GRAVITY
        self.dx, self.dy = 0, self.speed_y
        if self.life > 0:
            # self.draw_life_bar()
            self.action(scrolled)
            if state_before != self.state:
                self.image_idx = 0
                self.select_animation()
            # self.liven()
            self.display_config()
        elif self.image_idx is not None:
            self.state = 'DEATH'
            if state_before != self.state:
                self.image_idx = 0
                self.select_animation()
            self.image_idx += self.speed_animation
            if self.image_idx >= len(self.sprites_used):
                self.image_idx = None
            self.display_config()
        # else:
        #     self.kill()
        self.colision(limits)
        self.x_pos += self.dx
        self.y_pos += self.dy

    def action(self, scrolled: int):
        self.sensor_group.update_positions([self.rect_colision.center] * 4)
        capybara = self.sprite_group_inimigos.sprites()[0]
        action = self.network.forward(self.sensor_group.scan(self.sprite_group_superficie, scrolled) + [capybara.rect_colision.centerx - self.rect_colision.centerx, capybara.rect_colision.centery - self.rect_colision.centery] + [capybara.rect_colision.centerx - scrolled, capybara.rect_colision.centery] + [self.rect_colision.centerx - scrolled, self.rect_colision.centery])
        self.state = 'IDLE'
        if not (action[0] and action[1]):
            if action[0]:
                self.face_right = False
                self.state = 'RUN'
                self.dx = -SPEED
            elif action[1]:
                self.face_right = True
                self.state = 'RUN'
                self.dx = SPEED
        if action[2] and not self.jumped and self.speed_y <= GRAVITY:
            self.state = 'JUMP'
            self.speed_y = -15
            self.jumped = True
        if self.jumped:
            self.state = 'JUMP'

    def colision(self, limits: tuple):
        if self.rect_colision.left + self.dx < limits[0]:
            self.dx = limits[0] - self.rect_colision.left
        elif self.rect_colision.right + self.dx > limits[1]:
            self.dx = limits[1] - self.rect_colision.right
        
        for sprite_group in [self.sprite_group_superficie, self.sprite_group_inimigos]:
            for sprite in sprite_group:
                if sprite.rect_colision.colliderect(self.rect_colision.x + self.dx, self.rect_colision.y, self.rect_colision.width, self.rect_colision.height):
                    self.dx = 0
                if sprite.rect_colision.colliderect(self.rect_colision.x, self.rect_colision.y + ceil(self.speed_y), self.rect_colision.width, self.rect_colision.height):
                    if self.speed_y > 0:
                        self.dy = sprite.rect_colision.top - self.rect_colision.bottom
                        self.jumped = False
                    elif self.speed_y < 0:
                        self.dy = self.rect_colision.top - sprite.rect_colision.bottom
                    self.speed_y = 0


class Sensor:
    def __init__(self, position: tuple, direction: Literal['N', 'S', 'E', 'W']):
        self.position = position
        self.direction = direction
    
    def scan(self, tiles: pygame.sprite.Group) -> float | None:
        min_distance = None
        for tile in tiles:
            if self.direction == 'N' and tile.rect_colision.left <= self.position[0] <= tile.rect_colision.right and tile.rect_colision.bottom <= self.position[1]:
                distance = self.position[1] - tile.rect_colision.bottom
                if min_distance is None or distance < min_distance:
                    min_distance = distance
            elif self.direction == 'S' and tile.rect_colision.left <= self.position[0] <= tile.rect_colision.right and tile.rect_colision.top >= self.position[1]:
                distance = tile.rect_colision.top - self.position[1]
                if min_distance is None or distance < min_distance:
                    min_distance = distance
            elif self.direction == 'E' and tile.rect_colision.top <= self.position[1] <= tile.rect_colision.bottom and tile.rect_colision.right <= self.position[0]:
                distance = self.position[0] - tile.rect_colision.right
                if min_distance is None or distance < min_distance:
                    min_distance = distance
            elif self.direction == 'W' and tile.rect_colision.top <= self.position[1] <= tile.rect_colision.bottom and tile.rect_colision.left >= self.position[0]:
                distance = tile.rect_colision.left - self.position[0]
                if min_distance is None or distance < min_distance:
                    min_distance = distance
        return min_distance


class SensorGroup:
    def __init__(self):
        self.sensors = []
    
    def add_sensor(self, sensor: Sensor):
        self.sensors.append(sensor)
    
    def update_positions(self, positions: list[tuple]):
        for idx, sensor in enumerate(self.sensors):
            sensor.position = positions[idx]
    
    def scan(self, tiles: pygame.sprite.Group, scrolled: int) -> list[float]:
        distances = []
        for sensor in self.sensors:
            distance = sensor.scan(tiles)
            if distance is None and sensor.direction == 'N':
                distance = sensor.position[1]
            elif distance is None and sensor.direction == 'S':
                distance = HEIGHT - sensor.position[1]
            elif distance is None and sensor.direction == 'E':
                distance = sensor.position[0] - scrolled
            elif distance is None and sensor.direction == 'W':
                distance = WIDTH - sensor.position[0] - scrolled
            distances.append(distance)
        return distances


class Training:
    def __init__(self, screen: pygame.Surface, cycles: int, amount: int):
        self.screen = screen
        self.cycles_limit = cycles

        self.cycles = 0
        self.generation = 0
        with open(os.path.join(MAIN_PATH, 'generations.json').replace('\\', '/'), 'r') as f:
            data = json.load(f)
            if data:
                self.best_weights = data[-1]['weights']
                self.best_biases = data[-1]['biases']
                self.distance_record = data[-1]['distance_record']
            else:
                self.best_weights = []
                self.best_biases = []
                self.distance_record = None
                
        self.position_point = 0
        self.amount = amount
        self.mapa = Mapa(4)
        self.add_personagens()
        self.new_cycle()
    
    def new_cycle(self):
        self.cycles += 1
        self.laser_radius = 1500
        self.scrolled = 0
        self.position_characters()
    
    def position_characters(self):
        aguia_positions, capivara_positions = self.get_positions()
        self.capybara.x_pos, self.capybara.y_pos = capivara_positions
        for aguia in self.sprite_group_aguia:
            aguia.life = 600
            aguia.x_pos, aguia.y_pos = aguia_positions
    
    def new_generation(self):
        self.generation += 1
        self.cycles = 0
        self.distances = []
        self.better_weights = []
        self.better_biases = []
        self.add_personagens()
    
    def sprites_config(self):
        self.sprite_group_capivara = pygame.sprite.GroupSingle()
        self.sprite_group_aguia = pygame.sprite.Group()
        self.sprite_group_projeteis = pygame.sprite.Group()
    
    def add_personagens(self):
        self.sprites_config()
        positions = self.get_positions()
        self.capybara = CapivaraIsa(positions[1], 200, True, self.screen, self.sprite_group_aguia, self.sprite_group_projeteis, self.mapa.sprite_group_superficie)
        self.sprite_group_capivara.add(self.capybara)
        for n in range(self.amount):
            self.sprite_group_aguia.add(Aguia(positions[0], 600, False, self.screen, self.sprite_group_capivara, self.sprite_group_projeteis, self.mapa.sprite_group_superficie, change_weights(self.best_weights, SIGMA), change_biases(self.best_biases, SIGMA))) # type: ignore
    
    def get_positions(self) -> tuple:
        eagle_positions = POSITIONS_AGUIA[(self.cycles - 1) // 4]
        capivara_positions = POSITIONS_CAPIVARA[self.cycles - 1]
        return eagle_positions, capivara_positions

    def scroll(self):
        self.dx = 0
        pos = pygame.mouse.get_pos()[0]
        if pos != self.position_point:
            dx = pos - self.position_point
            if (
                pygame.mouse.get_pressed()[0] and
                self.scrolled + dx <= 0 and
                self.scrolled + dx > -self.mapa.width * TILE_SIZE + WIDTH
            ):
                self.dx = dx
                self.scrolled += self.dx
            self.position_point = pos
    
    def update(self):
        self.scroll()
        self.mapa.mover_cenario(self.scrolled)

        for aguia in self.sprite_group_aguia:
            aguia.x_pos += self.dx
            aguia.update((0 + self.scrolled, self.mapa.width * TILE_SIZE + self.scrolled), self.scrolled)
            if hypot(aguia.rect_colision.center[0] - self.capybara.rect_colision.center[0], aguia.rect_colision.center[1] - self.capybara.rect_colision.center[1]) >= self.laser_radius:
                aguia.damage(600)
        for capivara in self.sprite_group_capivara:
            capivara.x_pos += self.dx
            capivara.update()
        
        if self.check_end():
            self.new_match_2()
        self.laser_radius -= 1.5
    
    def new_match_2(self):
        matrix = wavefront_map(scale_map(MAPA_MATRIX, TILE_SIZE), (int(self.capybara.rect_colision.centery), int(self.capybara.rect_colision.centerx - self.scrolled)))
        with open('wavefront.txt', 'w') as f:
            for line in matrix:
                for item in line:
                    f.write(f'{item:>4}')
                f.write('\n')
        for aguia in self.sprite_group_aguia:
            aguia.score.append(matrix[int(aguia.rect_colision.centery)][int(aguia.rect_colision.centerx - self.scrolled)])
        if self.cycles == self.cycles_limit:
            eagle = self.get_better_eagle()
            if self.distance_record is None or sum(eagle.score) / len(eagle.score) < self.distance_record:
                self.distance_record = sum(eagle.score) / len(eagle.score)
                self.best_weights = eagle.network.get_weights()
                self.best_biases = eagle.network.get_biases()
                with open(os.path.join(MAIN_PATH, 'generations.json').replace('\\', '/'), 'r') as f:
                    data = json.load(f)
                    data.append({
                        "weights": change_weights(self.best_weights, 0),
                        "biases": change_biases(self.best_biases, 0),
                        "distance_record": self.distance_record
                    })
                with open(os.path.join(MAIN_PATH, 'generations.json').replace('\\', '/'), 'w') as f:
                    json.dump(data, f)
            self.new_generation()
        self.new_cycle()
    
    def get_better_eagle(self) -> Aguia:
        return min(self.sprite_group_aguia, key=lambda player: sum(player.score) / len(player.score))
    
    def new_match(self):
        matrix = wavefront_map(scale_map(MAPA_MATRIX, TILE_SIZE), (int(self.capybara.rect_colision.centery), int(self.capybara.rect_colision.centerx - self.scrolled)))
        better = self.get_better(matrix)
        distance = matrix[int(better.rect_colision.centery)][int(better.rect_colision.centerx - self.scrolled)]
        self.distances.append(distance)
        if self.min_distance is None or distance < self.min_distance:
            self.min_distance = distance
            self.better_weights = better.network.get_weights()
            self.better_biases = better.network.get_biases()
        
        if self.cycles == self.cycles_limit:
            if self.distance_record is None or sum(self.distances) / len(self.distances) < self.distance_record:
                self.distance_record = sum(self.distances) / len(self.distances)
                self.best_weights = self.better_weights
                self.best_biases = self.better_biases
                with open(os.path.join(MAIN_PATH, 'generations.json').replace('\\', '/'), 'r') as f:
                    data = json.load(f)
                    data.append({
                        "weights": change_weights(self.best_weights, 0),
                        "biases": change_biases(self.best_biases, 0),
                        "distance_record": self.distance_record
                    })
                with open(os.path.join(MAIN_PATH, 'generations.json').replace('\\', '/'), 'w') as f:
                    json.dump(data, f)
            self.new_generation()
        self.new_cycle()
    
    def check_end(self) -> bool:
        for aguia in self.sprite_group_aguia:
            if aguia.life > 0:
                return False
        return True
    
    def get_better(self, matrix: list[list[int]]) -> Aguia:
        return min(self.sprite_group_aguia, key=lambda player: matrix[int(player.rect_colision.centery // 4)][int(player.rect_colision.centerx // 4 - self.scrolled // 4)])
    
    def get_amount(self) -> int:
        count = 0
        for aguia in self.sprite_group_aguia:
            if aguia.life > 0:
                count += 1
        return count

    def draw(self):
        self.mapa.sprite_group_superficie.draw(self.screen)
        self.sprite_group_aguia.draw(self.screen)
        pygame.draw.circle(self.screen, 'red', self.capybara.rect_colision.center, self.laser_radius, 2)
        self.sprite_group_capivara.draw(self.screen)
        draw_text(self.screen, f'Generation: {self.generation}', 30, (10, 10), 'white')
        draw_text(self.screen, f'Distance Record: {self.distance_record}', 30, (10, 70), 'white')
        # draw_text(self.screen, f'Distance: {sum(self.distances) / max(1, len(self.distances))}', 30, (10, 130), 'white')
        # draw_text(self.screen, f'Min Distance: {self.min_distance}', 30, (10, 190), 'white')
        draw_text(self.screen, f'Cycles: {self.cycles}/{self.cycles_limit}', 30, (10, 130), 'white')
        draw_text(self.screen, f'Amount: {self.get_amount()}', 30, (10, 190), 'white')
        draw_text(self.screen, f'Sigma: {SIGMA}', 30, (10, 250), 'white')

    def run(self):
        self.draw()
        self.update()
