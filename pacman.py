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

TECLAS = {
    pygame.K_LEFT: "izq", pygame.K_a: "izq",
    pygame.K_RIGHT: "der", pygame.K_d: "der",
    pygame.K_UP: "arr", pygame.K_w: "arr",
    pygame.K_DOWN: "aba", pygame.K_s: "aba",
}

DURACION_SUSTO = 7 * FPS  # frames que duran los fantasmas asustados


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
# Entidad que se mueve de casilla en casilla con animación suave
# ---------------------------------------------------------------------------
class Movil:
    def __init__(self, pos, velocidad):
        self.pos = pos            # casilla actual
        self.destino = pos        # casilla hacia la que va
        self.progreso = 0.0       # 0..1 entre pos y destino
        self.dir = (0, 0)
        self.velocidad = velocidad  # casillas por frame

    def pos_pixel(self):
        x0, y0 = self.pos
        x1, y1 = self.destino
        # Evitar que el dibujo cruce la pantalla al usar el túnel
        if abs(x1 - x0) > 1:
            x1 = x0 + self.dir[0]
        x = x0 + (x1 - x0) * self.progreso
        y = y0 + (y1 - y0) * self.progreso
        return x * TILE + TILE // 2, y * TILE + TILE // 2

    def avanzar(self):
        """Devuelve True cuando llega a una casilla nueva."""
        if self.destino == self.pos:
            return True
        self.progreso += self.velocidad
        if self.progreso >= 1:
            self.pos = self.destino
            self.progreso = 0.0
            return True
        return False


# ---------------------------------------------------------------------------
# Jugador
# ---------------------------------------------------------------------------
class Jugador(Movil):
    def __init__(self, pos):
        super().__init__(pos, 0.12)
        self.siguiente = None
        self.mirando = (1, 0)
        self.boca = 0

    def actualizar(self, lab):
        if self.avanzar():
            x, y = self.pos
            # Intentar girar a la dirección pedida
            if self.siguiente:
                dx, dy = DIRS[self.siguiente]
                if lab.libre(x + dx, y + dy):
                    self.dir = (dx, dy)
            dx, dy = self.dir
            if self.dir != (0, 0) and lab.libre(x + dx, y + dy):
                self.destino = ((x + dx) % COLS, y + dy)
                self.mirando = self.dir
            else:
                self.destino = self.pos
        if self.destino != self.pos:
            self.boca += 1

    def dibujar(self, pantalla):
        cx, cy = self.pos_pixel()
        radio = TILE // 2 - 2
        apertura = abs(math.sin(self.boca * 0.25)) * 40 + 5  # grados
        angulo = math.degrees(math.atan2(-self.mirando[1], self.mirando[0]))
        puntos = [(cx, cy)]
        for a in range(int(angulo + apertura), int(angulo + 360 - apertura) + 1, 10):
            rad = math.radians(a)
            puntos.append((cx + radio * math.cos(rad), cy - radio * math.sin(rad)))
        pygame.draw.polygon(pantalla, AMARILLO, puntos)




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
        self.colocar_personajes()

    def colocar_personajes(self):
        self.jugador = Jugador(self.lab.inicio_jugador)

    # --- lógica -----------------------------------------------------------
    def actualizar(self):
        self.frame += 1
        self.jugador.actualizar(self.lab)
        pos = self.jugador.pos

        if pos in self.lab.puntos:
            self.lab.puntos.remove(pos)
            self.puntos += 10

    # --- dibujo -----------------------------------------------------------

    def dibujar(self):
        self.pantalla.fill(NEGRO)
        self.lab.dibujar(self.pantalla, self.frame)
        self.jugador.dibujar(self.pantalla)

        # marcador
        base = FILAS * TILE + 12
        self.pantalla.blit(self.fuente.render(f"Puntos: {self.puntos}", True, BLANCO), (10, base))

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
                    elif e.key in TECLAS:
                        self.jugador.siguiente = TECLAS[e.key]
            self.actualizar()
            self.dibujar()
            self.reloj.tick(FPS)


if __name__ == "__main__":
    Juego().ejecutar()