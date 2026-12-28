import os
import subprocess
import sys

def build():
    print("Iniciando compilacion de consolidar_growth.exe con PyInstaller...")
    pyinstaller_exe = os.path.join(".venv", "Scripts", "pyinstaller.exe")
    
    cmd = [
        pyinstaller_exe,
        "--onefile",
        "--clean",
        "--name", "consolidar_growth",
        "consolidar_growth.py"
    ]
    
    res = subprocess.run(cmd)
    if res.returncode == 0:
        print("\n" + "="*60)
        print("¡COMPILACION EXITOSA!")
        print("El ejecutable ha sido generado en:")
        print(os.path.abspath(os.path.join("dist", "consolidar_growth.exe")))
        print("="*60)
    else:
        print(f"\n[X] Error durante la compilacion. Codigo de salida: {res.returncode}")

if __name__ == "__main__":
    build()
