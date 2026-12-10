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

    # --- dibujo -----------------------------------------------------------

    def dibujar(self):
        self.pantalla.fill(NEGRO)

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