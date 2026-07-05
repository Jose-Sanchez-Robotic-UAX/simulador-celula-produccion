"""
Simulador de célula de producción
----------------------------------
Proyecto de práctica para el FP de Automatización y Robótica Industrial.

Simula el comportamiento de una célula de producción durante varios ciclos:
lee (simula) la temperatura del motor en cada ciclo, cuenta las piezas
fabricadas, detecta alarmas por sobretemperatura, guarda un registro (log)
en un archivo de texto, exporta los datos a CSV y genera una gráfica de la
evolución de la temperatura.

Autor: (Jose Manuel Sánchez)
"""

import random
import csv
from datetime import datetime, timedelta

import matplotlib.pyplot as plt

# ----------------------------------------------------------------------
# Configuración de la simulación (fácil de tocar y experimentar)
# ----------------------------------------------------------------------
NUM_CICLOS = 40
TEMP_MIN = 55.0
TEMP_MAX = 95.0
LIMITE_ALARMA = 85.0
ARCHIVO_LOG = "registro_produccion.txt"
ARCHIVO_CSV = "datos_produccion.csv"
ARCHIVO_GRAFICA = "grafica_temperatura.png"


def leer_temperatura_motor():
    """
    Simula la lectura de un sensor de temperatura del motor.
    En un caso real, esta función leería de un sensor físico
    (por ejemplo, vía pyserial, RPi.GPIO o Modbus).
    """
    return round(random.uniform(TEMP_MIN, TEMP_MAX), 1)


def evaluar_estado(temperatura):
    """
    Decide el estado del sistema según la temperatura leída.
    Devuelve una tupla (estado, es_alarma).
    """
    if temperatura > LIMITE_ALARMA:
        return "ALARMA: sobrecalentamiento", True
    elif temperatura > LIMITE_ALARMA - 15:
        return "Aviso: vigilar temperatura", False
    else:
        return "Funcionamiento normal", False


def registrar_evento(archivo, texto):
    """Añade una línea de texto al archivo de registro (log)."""
    with open(archivo, "a", encoding="utf-8") as f:
        f.write(texto + "\n")


def simular_produccion(num_ciclos):
    """
    Ejecuta la simulación completa y devuelve una lista de diccionarios,
    uno por cada ciclo, con toda la información de ese ciclo.
    """
    resultados = []
    piezas_fabricadas = 0
    alarmas_totales = 0
    hora_inicio = datetime.now()

    # Empezamos limpiando el log de ejecuciones anteriores
    with open(ARCHIVO_LOG, "w", encoding="utf-8") as f:
        f.write("=== Registro de producción ===\n")
        f.write(f"Inicio de la simulación: {hora_inicio}\n\n")

    for ciclo in range(1, num_ciclos + 1):
        try:
            temperatura = leer_temperatura_motor()
            estado, es_alarma = evaluar_estado(temperatura)
            piezas_fabricadas += 1

            if es_alarma:
                alarmas_totales += 1

            hora_ciclo = hora_inicio + timedelta(minutes=ciclo * 5)
            linea = (f"Ciclo {ciclo:02d} | {hora_ciclo.strftime('%H:%M')} | "
                     f"Temp: {temperatura:5.1f} ºC | {estado}")
            registrar_evento(ARCHIVO_LOG, linea)

            resultados.append({
                "ciclo": ciclo,
                "hora": hora_ciclo.strftime("%H:%M"),
                "temperatura": temperatura,
                "estado": estado,
                "alarma": es_alarma,
            })

        except Exception as e:
            # Si algo falla en un ciclo (p.ej. sensor "desconectado"),
            # lo registramos pero el proceso no se detiene.
            registrar_evento(ARCHIVO_LOG, f"Ciclo {ciclo:02d} | ERROR: {e}")

    registrar_evento(
        ARCHIVO_LOG,
        f"\nResumen: {piezas_fabricadas} piezas fabricadas, "
        f"{alarmas_totales} alarmas de sobretemperatura."
    )

    return resultados, piezas_fabricadas, alarmas_totales


def exportar_csv(resultados, archivo_csv):
    """Guarda los resultados de la simulación en un archivo CSV."""
    with open(archivo_csv, "w", newline="", encoding="utf-8") as f:
        campos = ["ciclo", "hora", "temperatura", "estado", "alarma"]
        escritor = csv.DictWriter(f, fieldnames=campos)
        escritor.writeheader()
        for fila in resultados:
            escritor.writerow(fila)


def generar_grafica(resultados, archivo_grafica):
    """Genera una gráfica de la temperatura por ciclo, marcando las alarmas."""
    ciclos = [r["ciclo"] for r in resultados]
    temperaturas = [r["temperatura"] for r in resultados]
    ciclos_alarma = [r["ciclo"] for r in resultados if r["alarma"]]
    temps_alarma = [r["temperatura"] for r in resultados if r["alarma"]]

    plt.figure(figsize=(10, 5))
    plt.plot(ciclos, temperaturas, marker="o", linewidth=1.5,
             color="#2E74B5", label="Temperatura del motor")
    plt.axhline(y=LIMITE_ALARMA, color="red", linestyle="--",
                label=f"Límite de alarma ({LIMITE_ALARMA} ºC)")

    if ciclos_alarma:
        plt.scatter(ciclos_alarma, temps_alarma, color="red", zorder=5,
                    s=60, label="Alarma de sobretemperatura")

    plt.title("Temperatura del motor por ciclo de producción")
    plt.xlabel("Ciclo")
    plt.ylabel("Temperatura (ºC)")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(archivo_grafica, dpi=150)
    plt.close()


def main():
    print("Iniciando simulación de la célula de producción...\n")
    resultados, piezas, alarmas = simular_produccion(NUM_CICLOS)

    exportar_csv(resultados, ARCHIVO_CSV)
    generar_grafica(resultados, ARCHIVO_GRAFICA)

    print(f"Simulación completada.")
    print(f"  Piezas fabricadas: {piezas}")
    print(f"  Alarmas de sobretemperatura: {alarmas}")
    print(f"  Log de eventos: {ARCHIVO_LOG}")
    print(f"  Datos exportados: {ARCHIVO_CSV}")
    print(f"  Gráfica generada: {ARCHIVO_GRAFICA}")


if __name__ == "__main__":
    main()