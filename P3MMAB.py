import tkinter as tk
from tkinter import messagebox
import math

# ==============================
# 🔹 CONSTANTES
# ==============================
HUMANO = "X"
IA = "O"
VACIO = ""
N = 4

# Contadores
nodos_minimax = 0
nodos_alphabeta = 0

PROFUNDIDAD = 3


# ==============================
# 🔹 LÓGICA DEL JUEGO
# ==============================
def crear_tablero():
    return [[VACIO for _ in range(N)] for _ in range(N)]


def ganador(tablero):
    for i in range(N):
        if tablero[i][0] == tablero[i][1] == tablero[i][2] == tablero[i][3] != VACIO:
            return tablero[i][0]
        if tablero[0][i] == tablero[1][i] == tablero[2][i] == tablero[3][i] != VACIO:
            return tablero[0][i]

    if tablero[0][0] == tablero[1][1] == tablero[2][2] == tablero[3][3] != VACIO:
        return tablero[0][0]

    if tablero[0][3] == tablero[1][2] == tablero[2][1] == tablero[3][0] != VACIO:
        return tablero[0][3]

    return None


def lleno(tablero):
    return all(tablero[i][j] != VACIO for i in range(N) for j in range(N))


# ==============================
# 🔹 HEURÍSTICA
# ==============================
def evaluar(tablero):
    score = 0
    lineas = []

    for i in range(N):
        lineas.append(tablero[i])
        lineas.append([tablero[j][i] for j in range(N)])

    lineas.append([tablero[i][i] for i in range(N)])
    lineas.append([tablero[i][N - i - 1] for i in range(N)])

    for linea in lineas:
        score += evaluar_linea(linea)

    centros = [(1,1),(1,2),(2,1),(2,2)]
    for i,j in centros:
        if tablero[i][j] == IA:
            score += 4
        elif tablero[i][j] == HUMANO:
            score -= 4

    return score


def evaluar_linea(linea):
    score = 0
    ia = linea.count(IA)
    hum = linea.count(HUMANO)

    if hum == 0:
        if ia == 4: score += 100
        elif ia == 3: score += 15
        elif ia == 2: score += 5

    if ia == 0:
        if hum == 4: score -= 100
        elif hum == 3: score -= 25
        elif hum == 2: score -= 5

    return score


def movimientos(tablero):
    return [(i, j) for i in range(N) for j in range(N) if tablero[i][j] == VACIO]


# ==============================
# 🔵 MINIMAX
# ==============================
def minimax(tablero, profundidad, maximizando):
    global nodos_minimax
    nodos_minimax += 1

    g = ganador(tablero)
    if g == IA:
        return 100
    elif g == HUMANO:
        return -100
    elif lleno(tablero) or profundidad == 0:
        return evaluar(tablero)

    if maximizando:
        mejor = -math.inf
        for i, j in movimientos(tablero):
            tablero[i][j] = IA
            val = minimax(tablero, profundidad - 1, False)
            tablero[i][j] = VACIO
            mejor = max(mejor, val)
        return mejor
    else:
        mejor = math.inf
        for i, j in movimientos(tablero):
            tablero[i][j] = HUMANO
            val = minimax(tablero, profundidad - 1, True)
            tablero[i][j] = VACIO
            mejor = min(mejor, val)
        return mejor


# ==============================
# 🔴 ALFA-BETA
# ==============================
def alphabeta(tablero, profundidad, alpha, beta, maximizando):
    global nodos_alphabeta
    nodos_alphabeta += 1

    g = ganador(tablero)
    if g == IA:
        return 100
    elif g == HUMANO:
        return -100
    elif lleno(tablero) or profundidad == 0:
        return evaluar(tablero)

    if maximizando:
        valor = -math.inf
        for i, j in movimientos(tablero):
            tablero[i][j] = IA
            valor = max(valor, alphabeta(tablero, profundidad - 1, alpha, beta, False))
            tablero[i][j] = VACIO
            alpha = max(alpha, valor)
            if beta <= alpha:
                break
        return valor
    else:
        valor = math.inf
        for i, j in movimientos(tablero):
            tablero[i][j] = HUMANO
            valor = min(valor, alphabeta(tablero, profundidad - 1, alpha, beta, True))
            tablero[i][j] = VACIO
            beta = min(beta, valor)
            if beta <= alpha:
                break
        return valor


# ==============================
# 🔹 MEJOR MOVIMIENTO (MODIFICADO)
# ==============================
def mejor_movimiento(tablero, usar_alpha_beta):
    global nodos_minimax, nodos_alphabeta

    mejor_valor = -math.inf
    mejor = None

    # Reset contadores en cada turno
    nodos_minimax = 0
    nodos_alphabeta = 0

    for i, j in movimientos(tablero):
        tablero[i][j] = IA

        # Ejecutar ambos algoritmos
        valor_ab = alphabeta(tablero, PROFUNDIDAD, -math.inf, math.inf, False)
        valor_mm = minimax(tablero, PROFUNDIDAD, False)

        tablero[i][j] = VACIO

        valor = valor_ab if usar_alpha_beta else valor_mm

        if valor > mejor_valor:
            mejor_valor = valor
            mejor = (i, j)

    return mejor


# ==============================
# 🖥️ INTERFAZ
# ==============================
class JuegoGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("🔥 Gato 4x4 IA PRO")

        self.tablero = crear_tablero()
        self.botones = []
        self.usar_alpha_beta = True

        self.info = tk.Label(root, text="Turno: Humano", font=("Arial", 14))
        self.info.grid(row=0, column=0, columnspan=4)

        self.nodos_label = tk.Label(root, text="Nodos: 0", font=("Arial", 12))
        self.nodos_label.grid(row=1, column=0, columnspan=4)

        self.btn_algoritmo = tk.Button(root, text="Modo: Alpha-Beta", command=self.cambiar_algoritmo)
        self.btn_algoritmo.grid(row=2, column=0, columnspan=4, sticky="nsew")

        for i in range(N):
            fila = []
            for j in range(N):
                btn = tk.Button(root, text="", width=6, height=3,
                                font=("Arial", 16),
                                command=lambda i=i, j=j: self.jugar(i, j))
                btn.grid(row=i+3, column=j)
                fila.append(btn)
            self.botones.append(fila)

    def cambiar_algoritmo(self):
        self.usar_alpha_beta = not self.usar_alpha_beta
        modo = "Alpha-Beta" if self.usar_alpha_beta else "Minimax"
        self.btn_algoritmo.config(text=f"Modo: {modo}")

    def jugar(self, i, j):
        if self.tablero[i][j] != VACIO:
            return

        self.tablero[i][j] = HUMANO
        self.botones[i][j].config(text=HUMANO, fg="red")

        if self.fin_juego():
            return

        self.info.config(text="Turno: IA")
        self.root.update()

        mov = mejor_movimiento(self.tablero, self.usar_alpha_beta)

        if mov:
            self.tablero[mov[0]][mov[1]] = IA
            self.botones[mov[0]][mov[1]].config(text=IA, fg="blue")

        # Mostrar ambos nodos
        self.nodos_label.config(
            text=f"Minimax: {nodos_minimax} | Alpha-Beta: {nodos_alphabeta}"
        )

        self.info.config(text="Turno: Humano")

        self.fin_juego()

    def fin_juego(self):
        g = ganador(self.tablero)

        if g:
            messagebox.showinfo("Fin", f"Ganador: {g}")
            self.reset()
            return True

        if lleno(self.tablero):
            messagebox.showinfo("Fin", "Empate")
            self.reset()
            return True

        return False

    def reset(self):
        global nodos_minimax, nodos_alphabeta
        nodos_minimax = 0
        nodos_alphabeta = 0

        self.tablero = crear_tablero()
        self.nodos_label.config(text="Nodos: 0")

        for i in range(N):
            for j in range(N):
                self.botones[i][j].config(text="")


# ==============================
# ▶️ EJECUCIÓN
# ==============================
root = tk.Tk()
app = JuegoGUI(root)
root.mainloop()