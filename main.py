import json
import os
import shutil
import subprocess
from pathlib import Path


DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado"]
TOTAL_BLOQUES= 13
MINIMO_ASISTENTES= 2


def pedir_numero(mensaje, minimo, maximo):
    while True:
        try:
            numero = int (input(mensaje))
            if minimo <= numero <= maximo:
                return numero
        except ValueError:
            pass

        print (f"Ingresa un número entero entre {minimo} y {maximo}.")


def texto_del_bloque(bloque):
    inicio = bloque + 7
    fin = inicio + 1
    return f"{inicio:02d}:00 a {fin:02d}:00"

def pedir_bloques():
    while True:
        entrada = input ("Bloque libres: ").strip()
        if entrada == "0":
            return []

        bloques = []
        entrada_valida = True

        for texto in entrada.split(","):
            try:
                bloque = int (texto)
            except ValueError:
                entrada_valida = False
                break

            if bloque < 1 or bloque > TOTAL_BLOQUES:
                entrada_valida = False
                break

            if bloque not in bloques:
                bloques.append (bloque)

        if entrada_valida:
            return bloques

        print("Escribe números del 1 al 13 separados por comas, o solo 0.")


def registrar_grupo():
    cantidad = pedir_numero("¿Cuántos alumnos hay en el grupo? (2 a 5): ", 2, 5)

    print()
    print("------------------------------------------")
    print("¿Para qué día quieren buscar un horario?")
    for posición in range(len(DIAS)):
        print(f"[{posición + 1}] {DIAS[posición]}")

    opcion_dia = pedir_numero("Elige un día: ", 1, len(DIAS))
    día = DIAS[opcion_dia - 1]

    print()
    print("------------------------------------------------")
    print(f"{día.upper()} / BLOQUES DE UNA HORA")
    print("------------------------------------------------")
    for bloque in range (1, TOTAL_BLOQUES + 1):
        print(f"[{bloque:02d}] {texto_del_bloque(bloque)}")

    print("Escribe los bloques separados por comas. Ejemplo: 2, 5, 13.")
    print("Si no tienes horas libres, escribe 0")

    alumnos = {}
    disponibilidades = []

    for identificador in range(1, cantidad + 1):
        print ()
        print("--------------------------------------------")
        while True:
            nombre = input(f"Alumno {identificador} de {cantidad} / Nombre: ").strip()
            nombre_sin_espacios = nombre.replace (" ","")
            if nombre_sin_espacios.isalpha():
                break
            print ("Ingresa un nombre con letras y espacios.")

        alumnos[identificador] = nombre
        bloques_libres = pedir_bloques()
        for bloque in bloques_libres:
            disponibilidades.append([identificador, bloque])

    return día, alumnos, disponibilidades
 

def buscar_prolog():
    ejecutable = shutil.which("swipl")
    if ejecutable:
        return ejecutable

    carpeta_progradmas = os.en.get("ProgramFiles", r"C:\Program Files")
    ruta_instalada = Path(carpeta_progradmas) / "swipl" / "bin" / "swipl.exe"
    if ruta_instalada.is_file():
        return str(ruta_instalada)

    raise FileNotFoundError("Revisa que SWI-Prolog esté instalado y en el PAH.")

def consultar_horarios(ejecutable, disponibilidades, minimo):
                archivo_prolog = Path(__file__).with_name("horarios.pl")
                pares = json.dumps(disponibilidades)
                consulta = f"mostrar_resultados({pares}, {minimo})"

                comando = [ejecutable, "-q", "-s", str(archivo_prolog), "-g", consulta,"-t", "halt"]
                proceso = subprocess.run(comando, capture_output=True, text=True, check=True)
                return json.loads(proceso.stdout)

def mostrar_horarios (dia, alumnos, minimo, resultados):
                print()
                print("******************")
                print(f"Resultados para el {dia.upper()}")
                print("******************")

                if not resultados:
                    print(f"No hay ningun bloque con al menos {minimo} alumnos disponibles.")
                    return

                numero = 1
                total_alumnos = len(alumnos)
                for cantidad in  range(total_alumnos, minimo-1, -1):
                    for resultado in resultados:
                        bloque = resultado[0]
                        asistentes= resultado[1]
                        if len(asistentes) == cantidad:
                            horario = texto_del_bloque(bloque)
                            print(f"{numero:02d}. {horario} | {cantidad} de {total_alumnos} alumnos")
                            print("    Pueden asistir")
                            for identificador in asistentes:
                                print(f"            -{alumnos[identificador]}")
                            print("------------------------------------")
                            numero = numero +1

def main():
    print("************************")
    print(" Buscador de Horarios Grupales")
    print("***********************")

    try:
        ejecutable = buscar_prolog()
        opcion = 2
        while opcion !=0:
            if opcion == 2:
                dia, alumnos, disponibilidades = registrar_grupo()

            cantidad = len(alumnos)
            print()
            print("------------------------------")
            minimo = pedir_numero(
                f"¿Cuántos alumnos deben asistir como mínimo? (2 a {cantidad}): ",
                MINIMO_ASISTENTES,
                cantidad,
            ) 

            resultados = consultar_horarios(ejecutable,disponibilidades,minimo)
            mostrar_horarios(dia, alumnos, minimo, resultados)

            print()
            print("-------------------------------------------------")
            print("[1] Cambiar mínimo de asistentes")
            print("[2] Iniciar otra consulta")
            print ("[0] Salir")
            opcion = pedir_numero("Elige una opción: ", 0, 2)

        print("Consulta Finalizada")
    except subprocess.CalledProcessError as error:
        print("SWI- Prolog no pudo completar la consulta")
        if error.stderr:
            print(error.stderr.strip())
    except json.JSONDecodeError:
        print("No se pudo leer la respuesta de SWI-Prolog.")
    except OSError as error:
        print(f"No se pudo ejecutar SWI-Prolog: {error}")
    except (EOFError, KeyboardInterrupt):
        print()
        print("Consulta finalizada")


if __name__ == "__main__":
    main()

