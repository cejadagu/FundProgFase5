# Nombre del estudiante: César Javier Daza Gutiérrez
# Grupo: 213022_864
# Programa: Ingeniería de Sistemas
# Código Fuente: Autoría propia

from datetime import datetime

# =====================================================================
# CONSTANTES DE UMBRAL PARA LA CLASIFICACIÓN DE NIVEL DE COMPROMISO
# Centralizan los límites numéricos para facilitar mantenimiento y ajustes.
# =====================================================================

DURACION_ALTO = 180   # Segundos mínimos para considerar duración alta (junto con CLICKS_ALTO)
DURACION_BAJO = 60    # Umbral inferior de duración (valores menores implican "Bajo")
CLICKS_ALTO = 8       # Clics mínimos para considerar interacción alta (junto con DURACION_ALTO)
CLICKS_BAJO = 3       # Umbral inferior de clics (valores menores implican "Bajo")


def clasificar_compromiso(duracion, clicks):
    """Evalúa duración (s) y clics de una sesión y retorna 'Bajo', 'Medio' o 'Alto'."""
    # Regla prioritaria: si falla el mínimo de tiempo o el mínimo de clics, el compromiso es Bajo
    if duracion < DURACION_BAJO or clicks < CLICKS_BAJO:
        return "Bajo"
    # Regla de compromiso alto: exige superar simultáneamente ambos umbrales superiores
    elif duracion > DURACION_ALTO and clicks > CLICKS_ALTO:
        return "Alto"
    # Cualquier caso intermedio o en frontera que no cumpla las condiciones anteriores
    else:
        return "Medio"


# =====================================================================
# ESTRUCTURAS DE DATOS HISTÓRICAS Y DE SESIÓN ACTIVA
# =====================================================================

# Lote de datos históricos crudos (30 filas: 6 usuarios x 5 sesiones con fechas previas a 2026-11-25).
# Solo almacena 4 campos: [identificacion (str), duracion (int), clicks (int), fechahora (str)].
# El nivel de compromiso se calcula exclusivamente al insertar en matriz_seguimiento.
matriz_anteriores = [
    # Usuario 1015234890 -> Moda: "Alto" (3 Alto, 1 Medio, 1 Bajo)
    ["1015234890", 240, 14, "2026-10-12 08:15:10"],
    ["1015234890", 45, 5, "2026-10-15 09:20:42"],
    ["1015234890", 195, 11, "2026-10-18 14:05:19"],
    ["1015234890", 120, 6, "2026-10-22 16:40:03"],
    ["1015234890", 310, 16, "2026-10-25 11:12:55"],

    # Usuario 1020456781 -> Moda: "Bajo" (3 Bajo, 2 Medio)
    ["1020456781", 30, 2, "2026-10-14 10:02:11"],
    ["1020456781", 150, 7, "2026-10-17 15:33:28"],
    ["1020456781", 50, 4, "2026-10-19 18:10:05"],
    ["1020456781", 95, 5, "2026-10-24 07:50:49"],
    ["1020456781", 40, 2, "2026-10-28 19:25:14"],

    # Usuario 1032789456 -> Moda: "Medio" (3 Medio, 1 Alto, 1 Bajo)
    ["1032789456", 130, 6, "2026-11-01 09:05:31"],
    ["1032789456", 220, 12, "2026-11-03 13:45:17"],
    ["1032789456", 85, 4, "2026-11-05 17:22:08"],
    ["1032789456", 25, 1, "2026-11-07 12:18:44"],
    ["1032789456", 160, 7, "2026-11-09 20:11:52"],

    # Usuario 1048912345 -> Moda: "Alto" (3 Alto, 1 Medio, 1 Bajo)
    ["1048912345", 260, 15, "2026-11-02 08:30:00"],
    ["1048912345", 110, 5, "2026-11-04 10:44:21"],
    ["1048912345", 210, 10, "2026-11-06 16:09:37"],
    ["1048912345", 35, 2, "2026-11-08 11:55:12"],
    ["1048912345", 285, 13, "2026-11-11 19:02:46"],

    # Usuario 1056321987 -> Moda: "Bajo" (4 Bajo, 1 Medio)
    ["1056321987", 20, 1, "2026-11-10 07:40:15"],
    ["1056321987", 45, 2, "2026-11-12 14:28:50"],
    ["1056321987", 140, 6, "2026-11-14 16:15:09"],
    ["1056321987", 55, 3, "2026-11-16 09:48:33"],
    ["1056321987", 15, 2, "2026-11-18 21:04:27"],

    # Usuario 1069874123 -> Moda: "Medio" (3 Medio, 2 Alto)
    ["1069874123", 105, 5, "2026-11-13 08:20:19"],
    ["1069874123", 230, 12, "2026-11-15 11:37:41"],
    ["1069874123", 175, 8, "2026-11-17 15:19:04"],
    ["1069874123", 250, 14, "2026-11-20 13:52:29"],
    ["1069874123", 90, 4, "2026-11-23 17:46:58"],

    # Usuario 1074185296 -> Empate en moda ("Alto": 2, "Medio": 2, "Bajo": 1) -> conserva "Alto" (USO-17)
    ["1074185296", 220, 12, "2026-11-19 08:10:00"],  # Alto (220 > 180, 12 > 8)
    ["1074185296", 120, 6,  "2026-11-19 10:25:15"],  # Medio
    ["1074185296", 240, 11, "2026-11-20 14:40:30"],  # Alto (240 > 180, 11 > 8)
    ["1074185296", 130, 5,  "2026-11-21 16:12:05"],  # Medio
    ["1074185296", 35,  2,  "2026-11-22 18:50:40"],  # Bajo (35 < 60, 2 < 3)

    # Usuario 1085296374 -> Promedios periódicos (duración: 100.33, clics: 1.67) + Moda: "Bajo" (USO-18)
    ["1085296374", 100, 1,  "2026-11-20 09:00:12"],  # Bajo (clics 1 < 3) -> prom tiempo: (100+100+101)/3 = 100.33
    ["1085296374", 100, 2,  "2026-11-21 11:15:24"],  # Bajo (clics 2 < 3) -> prom clics:  (1+2+2)/3 = 1.67
    ["1085296374", 101, 2,  "2026-11-22 15:30:48"],  # Bajo (clics 2 < 3)

    # Usuario 1096385274 -> Doble empate en moda ("Medio": 2, "Bajo": 2) + promedio periódico de clics (USO-17 / USO-18)
    ["1096385274", 110, 4,  "2026-11-21 07:45:10"],  # Medio
    ["1096385274", 40,  1,  "2026-11-22 12:20:35"],  # Bajo (40 < 60, 1 < 3)
    ["1096385274", 140, 6,  "2026-11-23 16:05:50"],  # Medio
    ["1096385274", 50,  2,  "2026-11-24 19:18:22"],  # Bajo (50 < 60, 2 < 3)
]

# Matriz bidimensional principal: consolida las sesiones de la sesión actual y/o cargadas.
# Cada fila almacena 5 campos: [identificación (str), duración (int), clicks (int), compromiso (str), fechahora (str)]
matriz_seguimiento = []


# =====================================================================
# MÓDULOS FUNCIONALES DEL SISTEMA
# =====================================================================

def nuevo_registro(matriz_seguimiento):
    """Captura, valida, clasifica y agrega uno o más registros de sesión a la matriz."""
    # Bucle de lote: permite registrar múltiples sesiones consecutivas hasta digitar 0
    while True:
        print("\n--- Registro seguimiento usuario ---")

        # 1. Validación de identificación: exige cadena no vacía compuesta solo por dígitos
        while True:
            identificacion = input("Número de identificación del usuario: ").strip()
            if identificacion and all(c.isdigit() for c in identificacion):
                break
            print("Ingrese identificación válida (solo números sin espacios).\n")

        # 2. Validación de duración: rechaza separadores decimales y valores <= 0 o no numéricos
        while True:
            duracion_seg = input("Duración de la sesión del usuario en segundos: ").strip()
            if "." in duracion_seg or "," in duracion_seg:
                print("Duración no debe ser un número entero con decimales.\n")
                continue
            try:
                duracion = int(duracion_seg)
                if 1 <= duracion:
                    break
                else:
                    print("Ingrese una duración válida en segundos (Mayor a cero).\n")
            except ValueError:
                print("Entrada no convertible a números enteros. Ingrese dígitos numéricos estándar.\n")

        # 3. Validación de clics: exige número entero positivo sin decimales
        while True:
            clicks_usua = input("Clicks del usuario durante la sesión: ").strip()
            if "." in clicks_usua or "," in clicks_usua:
                print("La cantidad de clicks no debe contener decimales.\n")
                continue
            try:
                clicks = int(clicks_usua)
                if 1 <= clicks:
                    break
                else:
                    print("Ingrese cantidad de clicks válida (Mayor a cero).\n")
            except ValueError:
                print("Entrada no convertible a números enteros. Ingrese dígitos numéricos estándar.\n")

        # 4. Marca temporal del sistema en formato YYYY-MM-DD HH:MM:SS
        fechahora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # 5. Clasificación calculada al momento de ingresar el registro a matriz_seguimiento
        compromiso = clasificar_compromiso(duracion, clicks)

        # 6. Inserción de la fila completa (5 columnas) en la matriz bidimensional
        matriz_seguimiento.append([identificacion, duracion, clicks, compromiso, fechahora])
        print("\n Seguimiento registrado exitosamente.")

        # 7. Control de continuidad dentro de la función nuevo_registro
        while True:
            nuevo_segui = input("¿Desea ingresar un nuevo seguimiento? (1: Sí, 0: Menú) ").strip()
            try:
                n_segui = int(nuevo_segui)
                if n_segui in [0, 1] and nuevo_segui in ["0", "1"]:
                    break
                else:
                    print("Opción no válida. Digite únicamente 1 o 0.")
            except ValueError:
                print("Opción no válida. Digite únicamente 1 o 0.")

        if n_segui == 1:
            continue  # Repite el ciclo de captura para otro registro
        elif n_segui == 0:
            break     # Sale del bucle de captura y retorna al menú principal
        else:
            print("Opción no válida. Digite únicamente 1 o 0.")


def reg_anteriores(matriz_seguimiento):
    """Clasifica e incorpora registros históricos evitando duplicados por (identificación, fechahora)."""
    # Índice de claves ya presentes en matriz_seguimiento: fila[0] es ID y fila[4] es fechahora
    registros_existentes = [(fila[0], fila[4]) for fila in matriz_seguimiento]
    agregados = 0

    for fila in matriz_anteriores:
        identificacion, duracion, clicks, fechahora = fila
        clave = (identificacion, fechahora)

        if clave not in registros_existentes:
            # Calcula el nivel de compromiso al momento de incorporar la fila a matriz_seguimiento
            compromiso = clasificar_compromiso(duracion, clicks)
            matriz_seguimiento.append([identificacion, duracion, clicks, compromiso, fechahora])
            registros_existentes.append(clave)
            agregados += 1

    print(f"\nRegistros cargados exitosamente: {agregados}")


def resumen_segui(matriz_seguimiento):
    """Muestra el contenido actual de matriz_seguimiento en forma de tabla o avisa si está vacía."""
    # Cláusula de guarda: evita imprimir estructuras vacías sin contexto
    if not matriz_seguimiento:
        print("No se han realizado registros en la sesión actual")
    else:
        print("\n++++ Resumen de datos seguimiento usuarios ++++")
        # Encabezados alineados: texto a la izquierda (<) y números a la derecha (>)
        encabezado = f"{'ID Usuario':<15} | {'Duración (s)':>12} | {'Clics':>7} | {'Compromiso':<12} | {'Fecha y hora':<19}"
        separador = "-" * len(encabezado)
        print(separador)
        print(encabezado)
        print(separador)

        # Recorre cada fila de la matriz y formatea sus 5 columnas
        for identificacion, duracion, clicks, compromiso, fechahora in matriz_seguimiento:
            print(
                f"{identificacion:<15} | "
                f"{duracion:>12} | "
                f"{clicks:>7} | "
                f"{compromiso:<12} | "
                f"{fechahora:<19}"
            )
        print(separador)
        print(f"Total de registros: {len(matriz_seguimiento)}")


def informe_seguimiento(matriz_seguimiento):
    """Agrupa las sesiones por usuario y muestra promedios y moda en forma de tabla."""
    if not matriz_seguimiento:
        print("No se han realizado registros en la sesión actual")
    else:
        print("\n++++ Informe seguimiento usuarios ++++")

        # Paso 1: Agrupar duraciones, clics y niveles de compromiso por identificación de usuario.
        # Se ignora fechahora (_) porque el informe resume métricas acumuladas por cliente.
        usua_agrup = {}
        for identificacion, duracion, clicks, compromiso, _ in matriz_seguimiento:
            if identificacion not in usua_agrup:
                usua_agrup[identificacion] = {
                    "Promedio tiempo": [],
                    "Promedio clicks": [],
                    "Compromiso más frecuente": [],
                }
            usua_agrup[identificacion]["Promedio tiempo"].append(duracion)
            usua_agrup[identificacion]["Promedio clicks"].append(clicks)
            usua_agrup[identificacion]["Compromiso más frecuente"].append(compromiso)

        # Encabezado de tabla para el informe consolidado por usuario
        encabezado = f"{'ID Usuario':<15} | {'Prom. Tiempo (s)':>16} | {'Prom. Clics':>11} | {'Moda Compromiso':<15}"
        separador = "-" * len(encabezado)
        print(separador)
        print(encabezado)
        print(separador)

        # Paso 2: Calcular métricas estadísticas por cada usuario agrupado e imprimir su fila
        for identificacion, datos in usua_agrup.items():
            prom_seg = sum(datos["Promedio tiempo"]) / len(datos["Promedio tiempo"])
            prom_click = sum(datos["Promedio clicks"]) / len(datos["Promedio clicks"])

            # Cálculo manual de moda: cuenta frecuencias de cada etiqueta y conserva la mayor
            mejor_compro = datos["Compromiso más frecuente"][0]
            mayor_conteo = 0
            for compar in datos["Compromiso más frecuente"]:
                conteo = 0
                for est in datos["Compromiso más frecuente"]:
                    if compar == est:
                        conteo += 1
                # Se evalúa tras contar todas las ocurrencias de 'compar'
                if conteo > mayor_conteo:
                    mayor_conteo = conteo
                    mejor_compro = compar

            print(
                f"{identificacion:<15} | "
                f"{prom_seg:>16.2f} | "
                f"{prom_click:>11.2f} | "
                f"{mejor_compro:<15}"
            )
        print(separador)


def menu_principal():
    """Orquesta el ciclo principal del menú y despacha cada opción a su función."""
    opcion = 0
    while opcion != 5:
        print("\n============================")
        print("\n  Menú control seguimiento  ")
        print("\n============================")
        print("\n1. Nuevo registro")
        print("\n2. Cargar registros anteriores")
        print("\n3. Mostrar resumen de datos")
        print("\n4. Mostrar informe")
        print("\n5. Salir")
        print("\n")

        # Captura segura de la opción numérica del menú
        try:
            opcion = int(input("¿Cuál es su opción? "))
        except ValueError:
            print("Por favor ingrese un número del 1 al 5.")
            continue

        # Despacho según selección del usuario
        if opcion == 1:
            nuevo_registro(matriz_seguimiento)
        elif opcion == 2:
            reg_anteriores(matriz_seguimiento)
        elif opcion == 3:
            resumen_segui(matriz_seguimiento)
        elif opcion == 4:
            informe_seguimiento(matriz_seguimiento)
        elif opcion == 5:
            print("\nSaliendo del control de seguimiento...")
            break
        else:
            print("Seleccione una opción entre 1 y 5.")


# Punto de entrada de la aplicación
menu_principal()