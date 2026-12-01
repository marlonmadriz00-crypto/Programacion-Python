
import platform
import psutil
import shutil
import os
import subprocess
import socket
import time
from datetime import datetime

CARPETA_REPORTES = "reportes_sistema"


# Obtener informacion del sistema y hardware
def informacion_sistema():
    datos = {
        "Sistema operativo": platform.system(),
        "Version": platform.version(),
        "Arquitectura": platform.architecture()[0],
        "Procesador": platform.processor() or platform.machine(),
        "Nombre del equipo": platform.node(),
        "Nucleos fisicos": psutil.cpu_count(logical=False),
        "Nucleos logicos": psutil.cpu_count()
    }

    return datos


# Consultar el consumo de CPU, RAM y disco
def uso_recursos():
    cpu = psutil.cpu_percent(interval=1)
    memoria = psutil.virtual_memory()
    disco = psutil.disk_usage(os.getcwd())
    almacenamiento = shutil.disk_usage(os.getcwd())

    recursos = {
        "Uso de CPU": f"{cpu}%",
        "Uso de RAM": f"{memoria.percent}%",
        "Uso de disco": f"{disco.percent}%",
        "RAM total": f"{memoria.total / 1024**3:.2f} GB",
        "RAM disponible": f"{memoria.available / 1024**3:.2f} GB",
        "Disco total": f"{almacenamiento.total / 1024**3:.2f} GB",
        "Disco libre": f"{almacenamiento.free / 1024**3:.2f} GB"
    }

    return recursos


# Obtener las conexiones de red y puertos
def conexiones_red():
    conexiones = []

    try:
        for conexion in psutil.net_connections(kind="inet"):
            if conexion.type == socket.SOCK_STREAM:
                protocolo = "TCP"
            else:
                protocolo = "UDP"

            direccion_local = "N/A"
            direccion_remota = "N/A"

            if conexion.laddr:
                direccion_local = (
                    f"{conexion.laddr.ip}:{conexion.laddr.port}"
                )

            if conexion.raddr:
                direccion_remota = (
                    f"{conexion.raddr.ip}:{conexion.raddr.port}"
                )

            datos = {
                "Protocolo": protocolo,
                "Direccion local": direccion_local,
                "Direccion remota": direccion_remota,
                "Estado": conexion.status,
                "PID": conexion.pid
            }

            conexiones.append(datos)

    except (psutil.Error, OSError) as error:
        conexiones.append({"Error": str(error)})

    return conexiones


# Obtener los procesos en ejecucion
def procesos_activos():
    procesos = []
    lista_procesos = []

    for proceso in psutil.process_iter():
        try:
            proceso.cpu_percent(interval=None)
            lista_procesos.append(proceso)

        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    time.sleep(1)

    for proceso in lista_procesos:
        try:
            datos = {
                "Nombre": proceso.name(),
                "PID": proceso.pid,
                "CPU": proceso.cpu_percent(interval=None),
                "RAM": round(proceso.memory_percent(), 2)
            }

            procesos.append(datos)

        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    procesos.sort(key=lambda proceso: proceso["CPU"], reverse=True)

    return procesos


# Obtener el directorio y las variables de entorno
def informacion_adicional():
    datos = {
        "Directorio actual": os.getcwd(),
        "Variables de entorno": dict(os.environ)
    }

    return datos


# Ejecutar comandos del sistema operativo
def ejecutar_comando(comando):
    try:
        resultado = subprocess.run(
            comando,
            capture_output=True,
            text=True,
            errors="replace",
            timeout=30
        )

        if resultado.returncode == 0:
            return resultado.stdout.strip()

        return resultado.stderr.strip() or resultado.stdout.strip()

    except (OSError, subprocess.SubprocessError) as error:
        return f"No se pudo ejecutar el comando: {error}"


# Consultar servicios y configuraciones de seguridad
def seguridad_sistema():
    sistema = platform.system()

    if sistema == "Windows":
        datos = {
            "Servicios activos": ejecutar_comando(
                ["net", "start"]
            ),
            "Estado del firewall": ejecutar_comando(
                ["netsh", "advfirewall", "show", "allprofiles"]
            ),
            "Usuarios conectados": ejecutar_comando(
                ["query", "user"]
            )
        }

    elif sistema == "Linux":
        datos = {
            "Servicios activos": ejecutar_comando(
                ["systemctl", "list-units", "--type=service",
                 "--state=running", "--no-pager"]
            ),
            "Estado del firewall": ejecutar_comando(
                ["ufw", "status"]
            ),
            "Usuarios conectados": ejecutar_comando(["who"])
        }

    else:
        datos = {
            "Aviso": "Sistema operativo no compatible."
        }

    return datos


# Convertir los diccionarios en texto
def formato_datos(datos):
    texto = ""

    for clave, valor in datos.items():
        texto += f"{clave}: {valor}\n"

    return texto


# Mostrar informacion general del equipo
def mostrar_sistema():
    print("\n--- INFORMACION DEL SISTEMA ---")
    print(formato_datos(informacion_sistema()))

    datos = informacion_adicional()

    print("--- DIRECTORIO DE TRABAJO ---")
    print(datos["Directorio actual"])

    print("\n--- VARIABLES DE ENTORNO ---")
    print(formato_datos(datos["Variables de entorno"]))


# Mostrar recursos, conexiones y procesos
def mostrar_recursos():
    print("\n--- CONSUMO DE RECURSOS ---")
    print(formato_datos(uso_recursos()))

    print("--- CONEXIONES DE RED ---")

    for conexion in conexiones_red():
        print(formato_datos(conexion))
        print("-" * 40)

    print("\n--- PROCESOS EN EJECUCION ---")

    print(f"{'PID':<8} {'Proceso':<35} {'CPU %':<10} {'RAM %':<10}")
    print("-" * 65)

    for proceso in procesos_activos():
        print(
            f"{proceso['PID']:<8} "
            f"{proceso['Nombre'][:35]:<35} "
            f"{proceso['CPU']:<10.2f} "
            f"{proceso['RAM']:<10.2f}"
        )


# Generar un reporte con la informacion recopilada
def generar_reporte():
    try:
        os.makedirs(CARPETA_REPORTES, exist_ok=True)

        fecha = datetime.now()
        nombre = fecha.strftime("reporte_%Y_%m_%d_%H_%M_%S.txt")
        ruta = os.path.join(CARPETA_REPORTES, nombre)

        print("\nRecopilando informacion del sistema...")

        sistema = informacion_sistema()
        recursos = uso_recursos()
        conexiones = conexiones_red()
        procesos = procesos_activos()
        adicional = informacion_adicional()
        seguridad = seguridad_sistema()

        with open(ruta, "w", encoding="utf-8") as archivo:
            archivo.write("===== REPORTE DEL SISTEMA =====\n")
            archivo.write(
                f"Fecha: {fecha.strftime('%d/%m/%Y %H:%M:%S')}\n"
            )

            archivo.write("\n--- SISTEMA OPERATIVO Y HARDWARE ---\n")
            archivo.write(formato_datos(sistema))

            archivo.write("\n--- CONSUMO DE RECURSOS ---\n")
            archivo.write(formato_datos(recursos))

            archivo.write("\n--- CONEXIONES DE RED ---\n")

            for conexion in conexiones:
                archivo.write(formato_datos(conexion))
                archivo.write("-" * 40 + "\n")

            archivo.write("\n--- PROCESOS EN EJECUCION ---\n")

            for proceso in procesos:
                archivo.write(formato_datos(proceso))
                archivo.write("-" * 40 + "\n")

            archivo.write("\n--- DIRECTORIO DE TRABAJO ---\n")
            archivo.write(adicional["Directorio actual"] + "\n")

            archivo.write("\n--- VARIABLES DE ENTORNO ---\n")
            archivo.write(
                formato_datos(adicional["Variables de entorno"])
            )

            archivo.write("\n--- SEGURIDAD DEL SISTEMA ---\n")

            for clave, valor in seguridad.items():
                archivo.write(f"\n{clave}:\n{valor}\n")

        print("\nReporte generado correctamente.")
        print(f"Nombre del archivo: {nombre}")
        print(f"Ubicacion: {os.path.abspath(ruta)}")

    except (OSError, psutil.Error) as error:
        print(f"Error al generar el reporte: {error}")


# Monitorear los recursos en tiempo real
def monitoreo_tiempo_real():
    try:
        intervalo = int(input("Intervalo en segundos: "))

        if intervalo <= 0:
            print("El intervalo debe ser mayor que cero.")
            return

        print("\n--- MONITOREO EN TIEMPO REAL ---")
        print("Presione Ctrl+C para regresar al menu.\n")

        psutil.cpu_percent(interval=None)

        while True:
            time.sleep(intervalo)

            cpu = psutil.cpu_percent(interval=None)
            ram = psutil.virtual_memory().percent
            disco = psutil.disk_usage(os.getcwd()).percent
            hora = datetime.now().strftime("%H:%M:%S")

            print(
                f"[{hora}] CPU: {cpu}% | "
                f"RAM: {ram}% | Disco: {disco}%"
            )

    except ValueError:
        print("Debe ingresar un numero entero.")

    except KeyboardInterrupt:
        print("\nMonitoreo finalizado.")

    except (OSError, psutil.Error) as error:
        print(f"Error durante el monitoreo: {error}")


# Menu principal
def menu():
    while True:
        print("\n===== MONITOREO DEL SISTEMA =====")
        print("1. Informacion del sistema y hardware")
        print("2. Uso actual de recursos")
        print("3. Generar reporte completo")
        print("4. Monitoreo en tiempo real")
        print("5. Salir")

        opcion = input("Seleccione una opcion: ").strip()

        try:
            if opcion == "1":
                mostrar_sistema()

            elif opcion == "2":
                mostrar_recursos()

            elif opcion == "3":
                generar_reporte()

            elif opcion == "4":
                monitoreo_tiempo_real()

            elif opcion == "5":
                print("Saliendo del programa...")
                break

            else:
                print("Opcion invalida. Intente nuevamente.")

        except (OSError, psutil.Error) as error:
            print(f"Error al consultar el sistema: {error}")


if __name__ == "__main__":
    try:
        menu()

    except (KeyboardInterrupt, EOFError):
        print("\nPrograma finalizado.")
