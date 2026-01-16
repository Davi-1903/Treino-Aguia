import os


WIDTH, HEIGHT = 960, 640
FPS = 0
SPEED = 4
GRAVITY = 0.7
TILE_SIZE = 64

MAIN_PATH = os.path.dirname(__file__)
SPRITES_PATH = os.path.join(MAIN_PATH, 'Sprites')
MAPS_PATH = os.path.join(MAIN_PATH, 'Mapas')

MAPA_MATRIX = [
    [9999, 9999, 9999, 9999, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None],
    [9999, 9999, 9999, 9999, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None],
    [9999, 9999, 9999, 9999, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None],
    [9999, 9999, 9999, 9999, None, None, None, None, 9999, 9999, 9999, 9999, 9999, 9999, 9999, 9999, 9999, 9999, 9999, 9999],
    [9999, 9999, 9999, 9999, 9999, None, None, None, None, None, None, None, None, None, 9999, 9999, 9999, 9999, 9999, 9999],
    [9999, 9999, 9999, 9999, 9999, 9999, None, None, None, None, None, None, None, None, 9999, 9999, 9999, 9999, 9999, 9999],
    [9999, 9999, 9999, 9999, 9999, 9999, 9999, 9999, 9999, 9999, None, None, None, None, 9999, 9999, 9999, 9999, 9999, 9999],
    [None, None, None, None, None, None, None, None, None, None, None, None, None, 9999, 9999, 9999, 9999, 9999, 9999, 9999],
    [None, None, None, None, None, None, None, None, None, None, None, None, 9999, 9999, 9999, 9999, 9999, 9999, 9999, 9999],
    [9999, 9999, 9999, 9999, 9999, 9999, 9999, 9999, 9999, 9999, 9999, 9999, 9999, 9999, 9999, 9999, 9999, 9999, 9999, 9999]
]

POSITIONS_AGUIA = [
    [50, 550],
    [1100, 50]
]
POSITIONS_CAPIVARA = [
    (353, 245), (250, 181), (881, 117), (1173, 117),
    (60, 501), (405, 501), (705, 437), (809, 373)
]
SIGMA = 0.1
