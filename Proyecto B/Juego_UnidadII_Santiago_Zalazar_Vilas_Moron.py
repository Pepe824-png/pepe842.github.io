# -*- coding: utf-8 -*-


import math
import random
import sys
import pygame

# ---------------------------- CONFIGURACION ----------------------------
pygame.init()

ANCHO = 960
ALTO = 640
HUD_ALTO = 64
ANCHO_MAPA = ANCHO
ALTO_MAPA = ALTO - HUD_ALTO
TAM_CELDA = 32
COLUMNAS = ANCHO_MAPA // TAM_CELDA       # 30
FILAS = ALTO_MAPA // TAM_CELDA           # 18
FPS = 60
VELOCIDAD = 210                        # pixeles por segundo

PANTALLA = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("Aventura en la Reserva de El Palomar")
RELOJ = pygame.time.Clock()

FUENTE = pygame.font.SysFont("consolas", 18, bold=True)
FUENTE_MEDIANA = pygame.font.SysFont("consolas", 23, bold=True)
FUENTE_GRANDE = pygame.font.SysFont("consolas", 39, bold=True)
FUENTE_CHICA = pygame.font.SysFont("consolas", 14, bold=True)

BLANCO = (245, 245, 230)
NEGRO = (22, 30, 24)
VERDE_OSCURO = (28, 66, 42)
VERDE_HUD = (31, 57, 40)
AMARILLO = (255, 221, 99)


SOLIDOS = {"T", "W", "R", "S"}

# ---------------------------- PERSONAJE PIXELADO ----------------------------

SPRITE_NORMAL = [
    "..HHHH..",
    ".HHHHHH.",
    ".HSSSSH.",
    ".HSSESH.",
    "..SSSS..",
    "...SS...",
    "..BBBB..",
    ".BBBBBB.",
    ".BBYYBB.",
    "..KKKK..",
    "..K..K..",
    ".DD..DD.",
]

SPRITE_SENTADO = [
    "..HHHH..",
    ".HHHHHH.",
    ".HSSSSH.",
    ".HSSESH.",
    "..SSSS..",
    "...SS...",
    "..BBBB..",
    ".BBBBBB.",
    ".BBYYBB.",
    "...KKK..",
    "..KK....",
    ".DD.....",
]

PALETA_SPRITE = {
    "H": (83, 48, 29),       # pelo
    "S": (232, 174, 119),    # piel
    "E": (38, 37, 31),       # ojos
    "B": (48, 103, 194),     # remera
    "Y": (250, 205, 68),     # detalle de la mochila
    "K": (46, 53, 72),       # pantalon
    "D": (64, 41, 31),       # zapatos
}


def dibujar_personaje(superficie, x, y, escala=3, mirando="abajo", sentado=False, paso=0):

    matriz = SPRITE_SENTADO if sentado else list(SPRITE_NORMAL)
    if not sentado and paso % 2 == 1:
        matriz[10] = "...KK..."
        matriz[11] = ".DD..DD."

    sprite = pygame.Surface((8 * escala, 12 * escala), pygame.SRCALPHA)
    for fila, linea in enumerate(matriz):
        for columna, pixel in enumerate(linea):
            if pixel != ".":
                pygame.draw.rect(
                    sprite,
                    PALETA_SPRITE[pixel],
                    (columna * escala, fila * escala, escala, escala),
                )
    if mirando == "izquierda":
        sprite = pygame.transform.flip(sprite, True, False)
    superficie.blit(sprite, (int(x), int(y)))


# ---------------------------- DIBUJO DE OBJETOS ----------------------------
def dibujar_objeto(superficie, tipo, centro_x, centro_y, escala=1):

    ox = int(centro_x - 8 * escala)
    oy = int(centro_y - 8 * escala)

    def bloque(color, x, y, w, h):
        pygame.draw.rect(
            superficie,
            color,
            (ox + int(x * escala), oy + int(y * escala), max(1, int(w * escala)), max(1, int(h * escala))),
        )

    if tipo == "sombrilla":
        bloque((199, 55, 57), 3, 1, 10, 2)
        bloque((232, 78, 70), 1, 3, 14, 3)
        bloque((250, 203, 88), 2, 6, 12, 2)
        bloque((114, 67, 38), 7, 7, 2, 7)
        bloque((114, 67, 38), 7, 13, 4, 2)
    elif tipo == "sanguchito":
        bloque((190, 121, 64), 2, 4, 12, 8)
        bloque((245, 211, 145), 3, 3, 10, 2)
        bloque((89, 157, 65), 3, 6, 10, 2)
        bloque((205, 66, 57), 3, 8, 10, 2)
        bloque((245, 211, 145), 4, 10, 8, 2)
        bloque((255, 230, 169), 5, 4, 6, 1)
    elif tipo == "gaseosa":
        bloque((217, 231, 239), 6, 0, 4, 2)
        bloque((65, 136, 209), 6, 2, 4, 3)
        bloque((53, 111, 190), 4, 5, 8, 9)
        bloque((244, 239, 203), 4, 8, 8, 3)
        bloque((202, 50, 48), 5, 9, 6, 1)
    elif tipo == "asiento":
        bloque((146, 82, 42), 4, 1, 8, 7)
        bloque((187, 116, 59), 3, 8, 10, 2)
        bloque((146, 82, 42), 4, 10, 2, 5)
        bloque((146, 82, 42), 10, 10, 2, 5)
        bloque((211, 147, 79), 5, 2, 6, 1)
    elif tipo == "envoltorio":
        bloque((213, 207, 171), 2, 5, 12, 6)
        bloque((240, 230, 197), 1, 4, 2, 3)
        bloque((240, 230, 197), 13, 5, 2, 3)
        bloque((54, 137, 93), 4, 6, 5, 2)
        bloque((222, 180, 85), 9, 8, 3, 1)
    elif tipo == "botella_residuo":
        bloque((192, 226, 235), 6, 0, 4, 2)
        bloque((97, 157, 180), 6, 2, 4, 3)
        bloque((75, 140, 163), 4, 5, 8, 9)
        bloque((215, 236, 222), 5, 8, 6, 2)
    elif tipo == "lata":
        bloque((192, 197, 202), 4, 2, 8, 12)
        bloque((229, 232, 229), 5, 1, 6, 2)
        bloque((175, 53, 54), 4, 6, 8, 4)
        bloque((241, 199, 105), 6, 7, 4, 2)


def dibujar_cesto(superficie, centro_x, centro_y, escala=1):

    x = int(centro_x - 12 * escala)
    y = int(centro_y - 13 * escala)
    pygame.draw.rect(superficie, (40, 92, 71), (x + 2 * escala, y + 5 * escala, 20 * escala, 20 * escala))
    pygame.draw.rect(superficie, (64, 133, 99), (x, y + 3 * escala, 24 * escala, 4 * escala))
    pygame.draw.rect(superficie, (30, 60, 49), (x + 5 * escala, y + 8 * escala, 2 * escala, 13 * escala))
    pygame.draw.rect(superficie, (30, 60, 49), (x + 11 * escala, y + 8 * escala, 2 * escala, 13 * escala))
    pygame.draw.rect(superficie, (30, 60, 49), (x + 17 * escala, y + 8 * escala, 2 * escala, 13 * escala))
    pygame.draw.rect(superficie, (230, 237, 219), (x + 7 * escala, y + 10 * escala, 10 * escala, 7 * escala))
    pygame.draw.line(superficie, (52, 110, 80), (x + 10 * escala, y + 11 * escala), (x + 10 * escala, y + 16 * escala), max(1, escala))
    pygame.draw.line(superficie, (52, 110, 80), (x + 14 * escala, y + 11 * escala), (x + 14 * escala, y + 16 * escala), max(1, escala))


# ---------------------------- MAPAS CONECTADOS ----------------------------

ARBOLES = {
    (0, 0): [(3, 3), (8, 4), (4, 13), (8, 14), (23, 3), (25, 12)],
    (1, 0): [(4, 3), (8, 4), (21, 3), (26, 4), (4, 14), (25, 13)],
    (2, 0): [(4, 3), (8, 13), (22, 12), (27, 13), (4, 13), (26, 3)],
    (0, 1): [(3, 3), (8, 3), (22, 3), (26, 12), (9, 13), (3, 13)],
    (1, 1): [(3, 3), (8, 13), (22, 3), (26, 4), (4, 13), (27, 13)],
    (2, 1): [(3, 3), (7, 4), (21, 3), (27, 4), (4, 13)],
}

CHARCOS = {
    (1, 0): [(5, 12), (6, 12), (7, 12), (5, 13), (6, 13), (7, 13)],
    (0, 1): [(20, 12), (21, 12), (20, 13), (21, 13)],
    (1, 1): [(21, 5), (22, 5), (21, 6), (22, 6)],
}

ROTULOS = {
    (0, 0): (10, 6, "SENDERO"),
    (1, 0): (10, 6, "ARROYO"),
    (2, 0): (10, 6, "PASTIZAL"),
    (0, 1): (10, 6, "AVES"),
    (1, 1): (10, 6, "NATURALEZA"),
    (2, 1): (10, 6, "DESCANSO"),
}


def construir_mapa(mx, my):
    grilla = [["G" for _ in range(COLUMNAS)] for _ in range(FILAS)]


    for col in range(COLUMNAS):
        grilla[8][col] = "P"
        grilla[9][col] = "P"
    for fila in range(FILAS):
        grilla[fila][14] = "P"
        grilla[fila][15] = "P"

    if (mx, my) in ((0, 0), (2, 1)):
        for col in range(5, 10):
            grilla[6][col] = "P"
        grilla[6][9] = "P"
        grilla[7][9] = "P"
    elif (mx, my) in ((2, 0), (0, 1)):
        for col in range(20, 25):
            grilla[11][col] = "P"
        grilla[10][20] = "P"

    for col, fila in CHARCOS.get((mx, my), []):
        if grilla[fila][col] == "G":
            grilla[fila][col] = "W"


    for col, fila in ARBOLES.get((mx, my), []):
        if grilla[fila][col] == "G":
            grilla[fila][col] = "T"

    rocas = {
        (0, 0): [(20, 4), (22, 5)],
        (1, 0): [(3, 5), (25, 6)],
        (2, 0): [(7, 5), (23, 14)],
        (0, 1): [(18, 4), (24, 5)],
        (1, 1): [(5, 4), (24, 10)],
        (2, 1): [(6, 6), (19, 12)],
    }
    for col, fila in rocas.get((mx, my), []):
        if grilla[fila][col] == "G":
            grilla[fila][col] = "R"


    sx, sy, _ = ROTULOS[(mx, my)]
    if grilla[sy][sx] == "G":
        grilla[sy][sx] = "S"

    fondo = pygame.Surface((ANCHO_MAPA, ALTO_MAPA))
    generador = random.Random(9000 + mx * 271 + my * 719)

    for fila in range(FILAS):
        for col in range(COLUMNAS):
            tipo = grilla[fila][col]
            x = col * TAM_CELDA
            y = fila * TAM_CELDA

            if tipo == "G":
                tono = generador.choice([(91, 151, 71), (96, 158, 75), (88, 146, 68), (101, 161, 78)])
                pygame.draw.rect(fondo, tono, (x, y, TAM_CELDA, TAM_CELDA))

                for _ in range(4):
                    gx = x + generador.randrange(3, TAM_CELDA - 3)
                    gy = y + generador.randrange(3, TAM_CELDA - 3)
                    color_hierba = generador.choice([(70, 126, 57), (127, 174, 78), (179, 183, 91)])
                    pygame.draw.rect(fondo, color_hierba, (gx, gy, 2, 3))
                if generador.random() < 0.09:
                    pygame.draw.rect(fondo, (229, 216, 139), (x + 7, y + 12, 3, 3))
                    pygame.draw.rect(fondo, (237, 230, 176), (x + 6, y + 11, 2, 2))

            elif tipo == "P":
                pygame.draw.rect(fondo, (177, 139, 91), (x, y, TAM_CELDA, TAM_CELDA))
                for _ in range(5):
                    sxp = x + generador.randrange(2, TAM_CELDA - 2)
                    syp = y + generador.randrange(2, TAM_CELDA - 2)
                    pygame.draw.rect(fondo, generador.choice([(154, 113, 70), (199, 163, 113), (187, 150, 99)]), (sxp, syp, 3, 2))
                pygame.draw.line(fondo, (190, 154, 108), (x, y + 1), (x + TAM_CELDA, y + 1), 1)

            elif tipo == "W":
                pygame.draw.rect(fondo, (55, 139, 177), (x, y, TAM_CELDA, TAM_CELDA))
                pygame.draw.rect(fondo, (83, 169, 198), (x + 3, y + 7, 12, 2))
                pygame.draw.rect(fondo, (83, 169, 198), (x + 17, y + 19, 10, 2))
                pygame.draw.rect(fondo, (42, 116, 157), (x + 7, y + 25, 8, 2))

            elif tipo == "T":

                pygame.draw.rect(fondo, (91, 151, 71), (x, y, TAM_CELDA, TAM_CELDA))
                pygame.draw.rect(fondo, (98, 66, 41), (x + 13, y + 15, 7, 16))
                pygame.draw.rect(fondo, (45, 105, 47), (x + 2, y + 6, 28, 18))
                pygame.draw.rect(fondo, (50, 125, 54), (x + 5, y + 2, 22, 17))
                pygame.draw.rect(fondo, (67, 143, 61), (x + 9, y + 4, 14, 11))
                pygame.draw.rect(fondo, (38, 93, 43), (x + 4, y + 15, 8, 6))
                pygame.draw.rect(fondo, (95, 162, 71), (x + 10, y + 5, 4, 4))

            elif tipo == "R":
                pygame.draw.rect(fondo, (91, 151, 71), (x, y, TAM_CELDA, TAM_CELDA))
                pygame.draw.rect(fondo, (115, 119, 106), (x + 5, y + 13, 22, 15))
                pygame.draw.rect(fondo, (151, 155, 139), (x + 8, y + 10, 15, 10))
                pygame.draw.rect(fondo, (181, 180, 157), (x + 10, y + 12, 6, 3))

            elif tipo == "S":
                pygame.draw.rect(fondo, (91, 151, 71), (x, y, TAM_CELDA, TAM_CELDA))
                pygame.draw.rect(fondo, (111, 70, 42), (x + 14, y + 12, 4, 19))
                pygame.draw.rect(fondo, (191, 151, 78), (x + 2, y + 5, 28, 12))
                pygame.draw.rect(fondo, (132, 91, 47), (x + 2, y + 5, 28, 2))
                rotulo = ROTULOS[(mx, my)][2]
                mini = pygame.font.SysFont("consolas", 7, bold=True).render(rotulo, True, (56, 46, 28))
                fondo.blit(mini, (x + 3, y + 8))


    for bx, by in ((4, 1), (24, 2), (19, 6)):
        if grilla[by][bx] == "G":
            xx, yy = bx * TAM_CELDA, by * TAM_CELDA
            pygame.draw.line(fondo, (42, 63, 45), (xx + 9, yy + 13), (xx + 13, yy + 10), 2)
            pygame.draw.line(fondo, (42, 63, 45), (xx + 13, yy + 10), (xx + 17, yy + 13), 2)

    return {"grilla": grilla, "fondo": fondo}


MAPAS = {(mx, my): construir_mapa(mx, my) for my in range(2) for mx in range(3)}


# ---------------------------- NIVELES Y OBJETIVOS ----------------------------
def crear_objetos_nivel(numero):
    if numero == 1:

        return [
            {"id": "sombrilla", "tipo": "sombrilla", "nombre": "Sombrilla", "mapa": (0, 0), "celda": (5, 5), "recogido": False},
            {"id": "sanguchito", "tipo": "sanguchito", "nombre": "Sanguchito", "mapa": (2, 0), "celda": (24, 4), "recogido": False},
            {"id": "gaseosa", "tipo": "gaseosa", "nombre": "Gaseosa", "mapa": (0, 1), "celda": (5, 13), "recogido": False},
            {"id": "asiento", "tipo": "asiento", "nombre": "Asiento", "mapa": (2, 1), "celda": (24, 13), "recogido": False},
        ]
    return [
        {"id": "envoltorio", "tipo": "envoltorio", "nombre": "Envoltorio", "mapa": (0, 0), "celda": (6, 4), "recogido": False},
        {"id": "botella", "tipo": "botella_residuo", "nombre": "Botella", "mapa": (2, 0), "celda": (23, 5), "recogido": False},
        {"id": "lata", "tipo": "lata", "nombre": "Lata", "mapa": (1, 1), "celda": (6, 13), "recogido": False},
    ]


nivel = 1
mapa_x, mapa_y = 0, 0
jugador_x, jugador_y = 14 * TAM_CELDA + 4, 8 * TAM_CELDA + 4
ANCHO_JUGADOR, ALTO_JUGADOR = 24, 30
objetos = []
estado = "intro"  # intro, jugando, picnic_ganado, final
mensaje = ""
tiempo_mensaje = 0.0
mirando = "abajo"
contador_pasos = 0


def mostrar_mensaje(texto, duracion=2.6):
    global mensaje, tiempo_mensaje
    mensaje = texto
    tiempo_mensaje = duracion


def iniciar_nivel(numero):
    global nivel, mapa_x, mapa_y, jugador_x, jugador_y, objetos, estado, mensaje, tiempo_mensaje
    nivel = numero
    mapa_x, mapa_y = 0, 0
    jugador_x = 14 * TAM_CELDA + 4
    jugador_y = 8 * TAM_CELDA + 4
    objetos = crear_objetos_nivel(numero)
    mensaje = ""
    tiempo_mensaje = 0
    estado = "jugando"


def rectangulo_jugador():

    return pygame.Rect(int(jugador_x + 4), int(jugador_y + 7), ANCHO_JUGADOR - 8, ALTO_JUGADOR - 10)


def choca_con_mapa():
    hitbox = rectangulo_jugador()
    grilla = MAPAS[(mapa_x, mapa_y)]["grilla"]
    col_inicio = max(0, hitbox.left // TAM_CELDA)
    col_fin = min(COLUMNAS - 1, hitbox.right // TAM_CELDA)
    fila_inicio = max(0, hitbox.top // TAM_CELDA)
    fila_fin = min(FILAS - 1, hitbox.bottom // TAM_CELDA)
    for fila in range(fila_inicio, fila_fin + 1):
        for col in range(col_inicio, col_fin + 1):
            if grilla[fila][col] in SOLIDOS:
                return True
    return False


def mover_eje(delta, eje):
    global jugador_x, jugador_y, mapa_x, mapa_y
    mapa_anterior = (mapa_x, mapa_y)
    x_anterior, y_anterior = jugador_x, jugador_y

    if eje == "x":
        jugador_x += delta
        if jugador_x < 0:
            if mapa_x > 0:
                mapa_x -= 1
                jugador_x = ANCHO_MAPA - ANCHO_JUGADOR - 1
            else:
                jugador_x = 0
        elif jugador_x + ANCHO_JUGADOR > ANCHO_MAPA:
            if mapa_x < 2:
                mapa_x += 1
                jugador_x = 1
            else:
                jugador_x = ANCHO_MAPA - ANCHO_JUGADOR
    else:
        jugador_y += delta
        if jugador_y < 0:
            if mapa_y > 0:
                mapa_y -= 1
                jugador_y = ALTO_MAPA - ALTO_JUGADOR - 1
            else:
                jugador_y = 0
        elif jugador_y + ALTO_JUGADOR > ALTO_MAPA:
            if mapa_y < 1:
                mapa_y += 1
                jugador_y = 1
            else:
                jugador_y = ALTO_MAPA - ALTO_JUGADOR

    if choca_con_mapa():
        mapa_x, mapa_y = mapa_anterior
        jugador_x, jugador_y = x_anterior, y_anterior


def cantidad_recogida():
    return sum(1 for objeto in objetos if objeto["recogido"])


def recoger_objetos():
    global estado
    jugador = rectangulo_jugador()
    for objeto in objetos:
        if objeto["recogido"] or objeto["mapa"] != (mapa_x, mapa_y):
            continue
        col, fila = objeto["celda"]
        caja = pygame.Rect(col * TAM_CELDA + 4, fila * TAM_CELDA + 4, TAM_CELDA - 8, TAM_CELDA - 8)
        if jugador.colliderect(caja):
            objeto["recogido"] = True
            mostrar_mensaje("¡Encontraste: " + objeto["nombre"] + "!")

    if nivel == 1 and cantidad_recogida() == len(objetos):
        estado = "picnic_ganado"
    elif nivel == 2 and cantidad_recogida() == len(objetos):
        mostrar_mensaje("¡Juntaste todo! Ahora llevá los residuos al cesto y presioná E.", 4.2)


def cerca_del_cesto():
    if (mapa_x, mapa_y) != (2, 1):
        return False
    col, fila = 25, 13
    zona = pygame.Rect(col * TAM_CELDA - 15, fila * TAM_CELDA - 15, TAM_CELDA + 30, TAM_CELDA + 30)
    return rectangulo_jugador().colliderect(zona)


def interactuar():
    global estado
    if nivel != 2 or estado != "jugando":
        return
    if not cerca_del_cesto():
        mostrar_mensaje("Buscá el cesto verde en la zona de descanso.")
        return
    if cantidad_recogida() != len(objetos):
        mostrar_mensaje("Todavía faltan residuos por recoger.")
        return
    estado = "final"


# ---------------------------- VENTANAS ----------------------------
def dibujar_texto_centrado(superficie, texto, fuente, color, y):
    imagen = fuente.render(texto, True, color)
    superficie.blit(imagen, (ANCHO // 2 - imagen.get_width() // 2, y))


def dibujar_panel(superficie, rect, color=(19, 37, 26), borde=(213, 199, 127)):
    pygame.draw.rect(superficie, color, rect, border_radius=10)
    pygame.draw.rect(superficie, borde, rect, 3, border_radius=10)


def dibujar_intro():
    PANTALLA.fill((46, 91, 57))

    for i in range(22):
        x = (i * 47 + 17) % ANCHO
        y = 28 + (i * 29) % 110
        pygame.draw.rect(PANTALLA, (70, 128, 65), (x, y, 24, 24))
        pygame.draw.rect(PANTALLA, (42, 91, 48), (x + 6, y - 7, 12, 18))
        pygame.draw.rect(PANTALLA, (102, 153, 74), (x + 7, y - 2, 5, 5))

    dibujar_panel(PANTALLA, pygame.Rect(85, 90, 790, 455))
    dibujar_texto_centrado(PANTALLA, "AVENTURA EN EL PALOMAR", FUENTE_GRANDE, AMARILLO, 120)
    dibujar_texto_centrado(PANTALLA, "Reserva Natural Urbana de la Defensa", FUENTE_MEDIANA, BLANCO, 174)

    lineas = [
        "Es una tarde ideal para visitar la reserva.",
        "Recorré senderos entre árboles, pastizales y zonas ribereñas.",
        "",
        "NIVEL 1: encontrá la sombrilla, el sanguchito, la gaseosa y el asiento.",
        "Cuando tengas todo, ¡podrás disfrutar de tu picnic!",
        "",
        "NIVEL 2: después del picnic, juntá un envoltorio, una botella y una lata.",
        "Llevá los residuos al cesto para dejar el lugar limpio.",
        "",
        "Mover: flechas o WASD     Usar cesto: E     Salir: ESC",
    ]
    y = 226
    for linea in lineas:
        if linea:
            dibujar_texto_centrado(PANTALLA, linea, FUENTE_CHICA, BLANCO, y)
        y += 27
    dibujar_texto_centrado(PANTALLA, "PRESIONÁ ENTER PARA COMENZAR", FUENTE, AMARILLO, 500)


def dibujar_hud():
    pygame.draw.rect(PANTALLA, VERDE_HUD, (0, 0, ANCHO, HUD_ALTO))
    pygame.draw.line(PANTALLA, (191, 173, 105), (0, HUD_ALTO - 2), (ANCHO, HUD_ALTO - 2), 2)

    if nivel == 1:
        titulo = "NIVEL 1: PREPARAR EL PICNIC"
    else:
        titulo = "NIVEL 2: CUIDAR LA RESERVA"
    texto = f"{titulo}    Objetos: {cantidad_recogida()}/{len(objetos)}    Mapa: {mapa_x + 1},{mapa_y + 1}"
    PANTALLA.blit(FUENTE_CHICA.render(texto, True, AMARILLO), (12, 8))
    if nivel == 1:
        controles = "Mover: flechas/WASD    Explorá los mapas    ESC: salir"
    elif cantidad_recogida() < len(objetos):
        controles = "Mover: flechas/WASD    Recogé los 3 residuos    ESC: salir"
    else:
        controles = "¡Todo recogido! Buscá el cesto verde y presioná E.    ESC: salir"
    PANTALLA.blit(FUENTE_CHICA.render(controles, True, BLANCO), (12, 35))


def dibujar_mundo():
    mapa = MAPAS[(mapa_x, mapa_y)]
    PANTALLA.blit(mapa["fondo"], (0, HUD_ALTO))

    for objeto in objetos:
        if objeto["recogido"] or objeto["mapa"] != (mapa_x, mapa_y):
            continue
        col, fila = objeto["celda"]
        cx = col * TAM_CELDA + TAM_CELDA // 2
        cy = fila * TAM_CELDA + TAM_CELDA // 2
        # Sombra y brillo para que los objetos resalten del pasto.
        pygame.draw.ellipse(PANTALLA, (48, 76, 42), (cx - 12, HUD_ALTO + cy + 8, 24, 7))
        dibujar_objeto(PANTALLA, objeto["tipo"], cx, HUD_ALTO + cy, 1)
        etiqueta = FUENTE_CHICA.render(objeto["nombre"], True, BLANCO)
        PANTALLA.blit(etiqueta, (cx - etiqueta.get_width() // 2 + 1, HUD_ALTO + cy - 25))
        sombra = FUENTE_CHICA.render(objeto["nombre"], True, NEGRO)
        PANTALLA.blit(sombra, (cx - sombra.get_width() // 2, HUD_ALTO + cy - 26))

    if nivel == 2 and (mapa_x, mapa_y) == (2, 1):
        dibujar_cesto(PANTALLA, 25 * TAM_CELDA + 16, HUD_ALTO + 13 * TAM_CELDA + 15, 1)
        etiqueta = FUENTE_CHICA.render("CESTO", True, BLANCO)
        PANTALLA.blit(etiqueta, (25 * TAM_CELDA + 16 - etiqueta.get_width() // 2, HUD_ALTO + 13 * TAM_CELDA - 12))

    pygame.draw.ellipse(PANTALLA, (48, 76, 42), (int(jugador_x + 2), int(HUD_ALTO + jugador_y + 24), 23, 8))
    dibujar_personaje(PANTALLA, jugador_x, HUD_ALTO + jugador_y - 2, escala=3, mirando=mirando, paso=contador_pasos)

    if tiempo_mensaje > 0 and mensaje:
        caja = pygame.Surface((ANCHO - 50, 38), pygame.SRCALPHA)
        caja.fill((15, 30, 21, 220))
        PANTALLA.blit(caja, (25, ALTO - 48))
        render = FUENTE_CHICA.render(mensaje, True, AMARILLO)
        PANTALLA.blit(render, (ANCHO // 2 - render.get_width() // 2, ALTO - 37))


def dibujar_picnic_ganado():
    PANTALLA.fill((93, 151, 75))

    pygame.draw.rect(PANTALLA, (177, 139, 91), (0, 450, ANCHO, 120))
    pygame.draw.rect(PANTALLA, (45, 101, 47), (760, 60, 130, 330))
    pygame.draw.rect(PANTALLA, (54, 124, 55), (700, 70, 230, 170))
    pygame.draw.rect(PANTALLA, (71, 145, 63), (745, 35, 145, 115))
    for i in range(35):
        x = (i * 79) % ANCHO
        y = 370 + (i * 31) % 90
        pygame.draw.rect(PANTALLA, (130, 174, 80), (x, y, 3, 7))

    dibujar_panel(PANTALLA, pygame.Rect(55, 25, 850, 130), color=(28, 62, 39))
    dibujar_texto_centrado(PANTALLA, "¡PICNIC COMPLETO!", FUENTE_GRANDE, AMARILLO, 47)
    dibujar_texto_centrado(PANTALLA, "Encontraste todo lo necesario para descansar en la reserva.", FUENTE_CHICA, BLANCO, 105)


    dibujar_objeto(PANTALLA, "asiento", 500, 365, 5)
    dibujar_personaje(PANTALLA, 450, 300, escala=5, mirando="abajo", sentado=True)
    dibujar_objeto(PANTALLA, "sanguchito", 535, 331, 2)
    dibujar_objeto(PANTALLA, "gaseosa", 570, 408, 2)
    dibujar_objeto(PANTALLA, "sombrilla", 345, 345, 5)

    lineas = [
        "Te sentás a la sombra, comés el sanguchito y tomás la gaseosa.",
        "Disfrutar la naturaleza también significa respetar las plantas y los animales.",
        "",
        "PRESIONÁ ENTER PARA JUGAR EL NIVEL 2",
    ]
    y = 485
    for linea in lineas:
        if linea:
            dibujar_texto_centrado(PANTALLA, linea, FUENTE_CHICA, BLANCO, y)
        y += 29


def dibujar_final():
    PANTALLA.fill((73, 129, 67))

    pygame.draw.rect(PANTALLA, (179, 144, 95), (0, 390, ANCHO, 150))
    for i in range(30):
        x = (i * 43) % ANCHO
        y = 330 + (i * 27) % 170
        pygame.draw.rect(PANTALLA, (111, 163, 75), (x, y, 3, 9))
    dibujar_cesto(PANTALLA, ANCHO // 2, 330, 5)
    dibujar_panel(PANTALLA, pygame.Rect(70, 45, 820, 235), color=(26, 58, 39))
    dibujar_texto_centrado(PANTALLA, "¡RESERVA CUIDADA!", FUENTE_GRANDE, AMARILLO, 75)
    dibujar_texto_centrado(PANTALLA, "Recogiste los residuos y los llevaste al cesto.", FUENTE, BLANCO, 135)
    dibujar_texto_centrado(PANTALLA, "Los senderos, el pastizal, los árboles y el arroyo son parte del ambiente.", FUENTE_CHICA, BLANCO, 180)
    dibujar_texto_centrado(PANTALLA, "¡Misión cumplida! Gracias por cuidar la Reserva de El Palomar.", FUENTE_CHICA, BLANCO, 211)
    dibujar_texto_centrado(PANTALLA, "PRESIONÁ ENTER PARA VOLVER AL INICIO", FUENTE, AMARILLO, 520)


# ---------------------------- BUCLE PRINCIPAL ----------------------------
corriendo = True
while corriendo:
    dt = min(RELOJ.tick(FPS) / 1000.0, 0.035)

    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            corriendo = False
        elif evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_ESCAPE:
                corriendo = False
            elif evento.key == pygame.K_RETURN:
                if estado == "intro":
                    iniciar_nivel(1)
                elif estado == "picnic_ganado":
                    iniciar_nivel(2)
                elif estado == "final":
                    nivel = 1
                    mapa_x, mapa_y = 0, 0
                    estado = "intro"
            elif evento.key == pygame.K_e:
                interactuar()

    if estado == "jugando":
        teclas = pygame.key.get_pressed()
        dx = 0
        dy = 0
        if teclas[pygame.K_LEFT] or teclas[pygame.K_a]:
            dx -= 1
            mirando = "izquierda"
        if teclas[pygame.K_RIGHT] or teclas[pygame.K_d]:
            dx += 1
            mirando = "derecha"
        if teclas[pygame.K_UP] or teclas[pygame.K_w]:
            dy -= 1
            mirando = "arriba"
        if teclas[pygame.K_DOWN] or teclas[pygame.K_s]:
            dy += 1
            mirando = "abajo"

        if dx or dy:
            largo = math.sqrt(dx * dx + dy * dy)
            dx = dx / largo * VELOCIDAD * dt
            dy = dy / largo * VELOCIDAD * dt
            mover_eje(dx, "x")
            mover_eje(dy, "y")
            contador_pasos += 1

        recoger_objetos()
        if tiempo_mensaje > 0:
            tiempo_mensaje -= dt
            if tiempo_mensaje <= 0:
                mensaje = ""

    if estado == "intro":
        dibujar_intro()
    elif estado == "jugando":
        dibujar_hud()
        dibujar_mundo()
    elif estado == "picnic_ganado":
        dibujar_picnic_ganado()
    elif estado == "final":
        dibujar_final()

    pygame.display.flip()

pygame.quit()
sys.exit()
