import pyautogui
import time
import sys
import subprocess
import os
import winreg

# --- CONFIGURACIÓN ---
# El número de teléfono que queremos marcar.
NUMERO_A_MARCAR = "3111234567"

# Nombres de los archivos de imagen que recortaste en el Paso 1.
IMAGEN_CAMPO_NUMERO = 'imagenes/campo_numero.png'
IMAGEN_BOTON_LLAMADA = 'imagenes/boton_llamada.png'

# Nombre de la ventana de la aplicación para poder activarla.
TITULO_VENTANA = "Voipocel - Sip57"


# --- FUNCIONES DE BÚSQUEDA ---

def buscar_por_usuario():
    """PRIORIDAD 1: Busca en la carpeta AppData del usuario actual."""
    print("Paso 1: Buscando por Usuario (en AppData)...")
    try:
        # os.environ['LOCALAPPDATA'] obtiene C:\Users\TuUsuario\AppData\Local
        ruta_appdata = os.path.join(os.environ['LOCALAPPDATA'], 'Voipocel', 'Voipocel.exe')
        if os.path.exists(ruta_appdata):
            print(f"  -> ¡Éxito! Ruta encontrada en: {ruta_appdata}")
            return ruta_appdata
    except Exception:
        pass
    print("  -> No se encontró en AppData.")
    return None

def buscar_por_maquina_registro():
    """PRIORIDAD 2: Busca en el Registro de Windows."""
    print("Paso 2: Buscando por Máquina (en el Registro)...")
    try:
        ruta_registro = r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"
        llave_principal = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, ruta_registro)
        for i in range(winreg.QueryInfoKey(llave_principal)[0]):
            nombre_subclave = winreg.EnumKey(llave_principal, i)
            subclave_completa = winreg.OpenKey(llave_principal, nombre_subclave)
            try:
                nombre_programa = winreg.QueryValueEx(subclave_completa, "DisplayName")[0]
                if "voipocel" in nombre_programa.lower():
                    ruta_instalacion = winreg.QueryValueEx(subclave_completa, "InstallLocation")[0]
                    ruta_exe = os.path.join(ruta_instalacion, "Voipocel.exe")
                    if os.path.exists(ruta_exe):
                        print(f"  -> ¡Éxito! Ruta encontrada en el Registro: {ruta_exe}")
                        return ruta_exe
            except OSError:
                pass
    except Exception:
        pass
    print("  -> No se encontró en el Registro.")
    return None

def buscar_por_maquina_carpetas():
    """PRIORIDAD 3: Busca en las carpetas comunes de instalación."""
    print("Paso 3: Buscando por Máquina (en carpetas comunes)...")
    carpetas_a_buscar = [
        os.environ.get('ProgramFiles', 'C:\\Program Files'),
        os.environ.get('ProgramFiles(x86)', 'C:\\Program Files (x86)')
    ]
    for carpeta_base in carpetas_a_buscar:
        if not os.path.isdir(carpeta_base): continue
        for raiz, directorios, archivos in os.walk(carpeta_base):
            if "Voipocel.exe" in archivos:
                ruta_encontrada = os.path.join(raiz, "Voipocel.exe")
                print(f"  -> ¡Éxito! Ruta encontrada en: {ruta_encontrada}")
                return ruta_encontrada
    print("  -> No se encontró en las carpetas comunes.")
    return None

def encontrar_ruta_voipocel():
    """
    Orquesta la búsqueda de Voipocel.exe en un orden de prioridad lógico.
    """
    # 1. Primero busca por usuario.
    ruta = buscar_por_usuario()
    if ruta: return ruta
    
    # 2. Si falla, busca por máquina en el registro.
    ruta = buscar_por_maquina_registro()
    if ruta: return ruta

    # 3. Como último recurso, busca en las carpetas de Program Files.
    ruta = buscar_por_maquina_carpetas()
    if ruta: return ruta

    # 4. Si nada funciona, devuelve None.
    return None


# --- FUNCIONES DEL BOT ---

def encontrar_y_hacer_clic(imagen_template, descripcion):
    """
    Busca una imagen (template) en la pantalla y hace clic en su centro.
    El parámetro 'confidence' ayuda a que la búsqueda sea más flexible.
    """
    try:
        print(f"Buscando '{descripcion}' en la pantalla...")
        # pyautogui.locateOnScreen busca la imagen y devuelve sus coordenadas y tamaño.
        posicion = pyautogui.locateOnScreen(imagen_template, confidence=0.8)

        if posicion:
            # pyautogui.center calcula el punto medio de la imagen encontrada.
            punto_central = pyautogui.center(posicion)
            print(f"'{descripcion}' encontrada en: {punto_central}")
            pyautogui.click(punto_central)
            # Pequeña pausa para que la interfaz reaccione al clic.
            time.sleep(0.2)
            return True
        else:
            print(f"Error: No se pudo encontrar la imagen de '{descripcion}' en la pantalla.")
            return False
            
    except Exception as e:
        print(f"Ocurrió un error inesperado al buscar '{descripcion}': {e}")
        return False

# --- LÓGICA PRINCIPAL DEL BOT ---

def main():
    """
    Función principal que orquesta todos los pasos del bot.
    """
    print("Iniciando bot para Voipocel...")

    # --- LÓGICA DINÁMICA PARA ENCONTRAR LA RUTA ---
    print("Intentando encontrar la ruta de Voipocel dinámicamente...")
    
    # 1. Intentamos el método más rápido y preciso primero.
    ruta_voipocel = encontrar_ruta_voipocel()
    
    # 2. Si no se encuentra la ruta. detener el script.
    if not ruta_voipocel:
        print("ERROR CRÍTICO: No se pudo encontrar la instalación de Voipocel.exe en este computador.")
        sys.exit() # Detiene el script
   
    # 3. Proceder a abrir y controlar la aplicacion
    try:
        ventanas = pyautogui.getWindowsWithTitle(TITULO_VENTANA)
        if not ventanas:
            print(f"iniciando desde: {ruta_voipocel}")
            # Usamos el método que sabemos que funciona
            subprocess.Popen(ruta_voipocel)
            # Damos tiempo de sobra para que la app cargue
            time.sleep(0.5)
        
        # Volvemos a buscar la ventana después de haberla abierto
        ventanas = pyautogui.getWindowsWithTitle(TITULO_VENTANA)
        if not ventanas:
            print("Error: La aplicación no pudo abrirse o no se encontró después de iniciar.")
            sys.exit()
        
        voipocel_window = ventanas[0]
        if not voipocel_window.isActive:
            voipocel_window.activate()
            time.sleep(1)

    except Exception as e:
        print(f"Error al intentar abrir o activar la aplicación: {e}")
        sys.exit()
    
    if not encontrar_y_hacer_clic(IMAGEN_CAMPO_NUMERO, "Campo para número"):
        sys.exit()

    # 4. Escribir el número de teléfono.
    print(f"Escribiendo el número: {NUMERO_A_MARCAR}")
    pyautogui.write(NUMERO_A_MARCAR, interval=0.02) 
    time.sleep(0.2)

    # 5. Hacer clic en el botón de llamar.
    if not encontrar_y_hacer_clic(IMAGEN_BOTON_LLAMADA, "Botón de Llamada"):
        sys.exit()

    print("¡Llamada realizada con éxito! El bot ha finalizado.")


# --- EJECUCIÓN DEL SCRIPT ---
# Este bloque asegura que la función main() solo se ejecute
# cuando corres el archivo directamente.
if __name__ == "__main__":
    main()