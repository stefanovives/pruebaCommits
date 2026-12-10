"""
Minijuego estilo Pac-Man en Python.

Requisitos:  pip install pygame
Ejecutar:    python pacman.py

Controles:
  Flechas / WASD  -> moverse
  P               -> pausa
  R               -> reiniciar (tras ganar o perder)
  ESC             -> salir
"""
import math
import random
import sys
from collections import deque

import pygame

# ---------------------------------------------------------------------------
# Configuración
# ---------------------------------------------------------------------------
TILE = 28
FPS = 60

# Mapa:  # = muro   . = punto   o = power-up   P = jugador
#        G = fantasma   - = puerta de la casa de fantasmas   ' ' = vacío
MAPA = [
    "###################",
    "#........#........#",
    "#o##.###.#.###.##o#",
    "#.................#",
    "#.##.#.#####.#.##.#",
    "#....#...#...#....#",
    "####.### # ###.####",
    "   #.#   G   #.#   ",
    "####.# ##-## #.####",
    "    .  #GGG#  .    ",
    "####.# ##### #.####",
    "   #.#       #.#   ",
    "####.# ##### #.####",
    "#........#........#",
    "#.##.###.#.###.##.#",
    "#o.#.....P.....#.o#",
    "##.#.#.#####.#.#.##",
    "#....#...#...#....#",
    "#.######.#.######.#",
    "#.................#",
    "###################",
]

FILAS = len(MAPA)
COLS = len(MAPA[0])
ANCHO = COLS * TILE
ALTO = FILAS * TILE + 50  # espacio para el marcador

NEGRO = (0, 0, 0)
AZUL_MURO = (33, 33, 222)
AMARILLO = (255, 220, 0)
BLANCO = (255, 255, 255)
ROSA_PUNTO = (255, 184, 174)
AZUL_ASUSTADO = (40, 40, 255)
COLORES_FANTASMA = [(255, 0, 0), (255, 184, 255), (0, 255, 255), (255, 184, 82)]

DIRS = {
    "izq": (-1, 0),
    "der": (1, 0),
    "arr": (0, -1),
    "aba": (0, 1),
}



# ---------------------------------------------------------------------------
# Laberinto
# ---------------------------------------------------------------------------
class Laberinto:
    def __init__(self):
        self.muros = set()
        self.puerta = set()
        self.puntos = set()
        self.power = set()
        self.inicio_jugador = (1, 1)
        self.inicio_fantasmas = []
        for y, fila in enumerate(MAPA):
            for x, c in enumerate(fila):
                if c == "#":
                    self.muros.add((x, y))
                elif c == "-":
                    self.puerta.add((x, y))
                elif c == ".":
                    self.puntos.add((x, y))
                elif c == "o":
                    self.power.add((x, y))
                elif c == "P":
                    self.inicio_jugador = (x, y)
                elif c == "G":
                    self.inicio_fantasmas.append((x, y))

    def libre(self, x, y, fantasma=False):
        x %= COLS  # túnel lateral
        if not (0 <= y < FILAS):
            return False
        if (x, y) in self.muros:
            return False
        if (x, y) in self.puerta and not fantasma:
            return False
        return True

    def vecinos(self, pos, fantasma=True):
        x, y = pos
        for dx, dy in DIRS.values():
            nx, ny = (x + dx) % COLS, y + dy
            if self.libre(nx, ny, fantasma):
                yield (nx, ny), (dx, dy)

    def dibujar(self, pantalla, frame):
        for (x, y) in self.muros:
            r = pygame.Rect(x * TILE + 2, y * TILE + 2, TILE - 4, TILE - 4)
            pygame.draw.rect(pantalla, AZUL_MURO, r, 2, border_radius=6)
        for (x, y) in self.puerta:
            pygame.draw.line(pantalla, ROSA_PUNTO,
                             (x * TILE, y * TILE + TILE // 2),
                             ((x + 1) * TILE, y * TILE + TILE // 2), 3)
        for (x, y) in self.puntos:
            pygame.draw.circle(pantalla, ROSA_PUNTO,
                               (x * TILE + TILE // 2, y * TILE + TILE // 2), 3)
        if (frame // 15) % 2 == 0:  # parpadeo
            for (x, y) in self.power:
                pygame.draw.circle(pantalla, ROSA_PUNTO,
                                   (x * TILE + TILE // 2, y * TILE + TILE // 2), 8)




# ---------------------------------------------------------------------------
# Juego
# ---------------------------------------------------------------------------
class Juego:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Mini Pac-Man en Python")
        self.pantalla = pygame.display.set_mode((ANCHO, ALTO))
        self.reloj = pygame.time.Clock()
        self.fuente = pygame.font.SysFont("arial", 22, bold=True)
        self.fuente_grande = pygame.font.SysFont("arial", 40, bold=True)
        self.record = 0
        self.reiniciar()

    def reiniciar(self):
        self.lab = Laberinto()
        self.puntos = 0
        self.vidas = 3
        self.estado = "jugando"   # jugando | pausa | ganado | perdido
        self.frame = 0

    # --- dibujo -----------------------------------------------------------

    def dibujar(self):
        self.pantalla.fill(NEGRO)
        self.lab.dibujar(self.pantalla, self.frame)

        pygame.display.flip()

    # --- bucle principal --------------------------------------------------
    def ejecutar(self):
        while True:
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if e.type == pygame.KEYDOWN:
                    if e.key == pygame.K_ESCAPE:
                        pygame.quit()
                        sys.exit()
            self.dibujar()
            self.reloj.tick(FPS)


if __name__ == "__main__":
    Juego().ejecutar()