import os
import sys
import pandas as pd

# Forzar codificación utf-8 en consola para evitar UnicodeEncodeError en Windows
if sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

def limpiar_texto(valor):
    if pd.isna(valor):
        return valor
    return (
        str(valor)
        .replace("-", "")
        .replace("________", "")
        .strip()
    )

def formatear_fecha(col):
    fechas = pd.to_datetime(
        col.astype(str).str.strip(),
        dayfirst=True,
        errors="coerce"
    )
    return fechas.dt.strftime("%d/%m/%Y")

def obtener_ruta():
    ruta_defecto = r"\\TPCCP-DB20\Dropbox\OffShore\Kestrel Telecom\01.-Diario\GROWTH"
    
    # 1. Si se pasó una ruta por argumentos de consola
    if len(sys.argv) > 1 and os.path.exists(sys.argv[1]):
        print(f"-> Usando ruta proporcionada por argumento: {sys.argv[1]}")
        return sys.argv[1]
    
    # 2. Si la ruta por defecto en la red existe
    if os.path.exists(ruta_defecto):
        print(f"-> Conectado exitosamente a la ruta de red: {ruta_defecto}")
        return ruta_defecto
    
    # 3. Si se ejecuta en una carpeta local que contiene archivos .xlsm
    dir_actual = os.getcwd()
    archivos_locales = [f for f in os.listdir(dir_actual) if f.lower().endswith(".xlsm")]
    if archivos_locales:
        print(f"-> Usando carpeta local actual ({len(archivos_locales)} archivos .xlsm encontrados): {dir_actual}")
        return dir_actual
    
    # 4. Solicitud interactiva al usuario si no se encontró automáticamente
    print("\n[!] No se pudo acceder a la ruta de red predeterminada y la carpeta actual no contiene archivos .xlsm.")
    input_ruta = input("Por favor, ingrese o pegue la ruta de la carpeta con los archivos .xlsm: ").strip('"\' ')
    
    if os.path.exists(input_ruta):
        return input_ruta
    else:
        print(f"[X] La ruta especificada no existe: {input_ruta}")
        return None

def main():
    print("=" * 65)
    print("      CONSOLIDADOR DE ARCHIVOS EXCEL (.XLSM) - GROWTH")
    print("=" * 65)
    
    ruta = obtener_ruta()
    if not ruta:
        print("\n[ERROR] No se pudo determinar una ruta válida de archivos. Operación cancelada.")
        input("\nPresione Enter para salir...")
        sys.exit(1)
        
    print(f"\nProcesando carpeta: {ruta}")
    
    # Crear carpeta "Consolidados" dentro de la ruta si no existe
    ruta_salida = os.path.join(ruta, "Consolidados")
    try:
        os.makedirs(ruta_salida, exist_ok=True)
    except Exception as e:
        print(f"[ERROR] No se pudo crear la carpeta 'Consolidados': {e}")
        input("\nPresione Enter para salir...")
        sys.exit(1)

    # Listar todos los archivos en la carpeta que terminen en .xlsm
    archivos = [os.path.join(ruta, f) for f in os.listdir(ruta) if f.lower().endswith(".xlsm")]
    
    if not archivos:
        print("\n[!] No se encontraron archivos .xlsm en la carpeta especificada.")
        input("\nPresione Enter para salir...")
        sys.exit(0)
        
    print(f"Se encontraron {len(archivos)} archivo(s) .xlsm para procesar.\n")
    
    consolidados = {
        "brutas": [],
        "netas": [],
        "blindajes": [],
        "movimientos OT": []
    }

    # Iterar sobre cada archivo y leer las hojas
    for idx, archivo in enumerate(archivos, 1):
        nombre_base = os.path.basename(archivo)
        print(f"[{idx}/{len(archivos)}] Leyendo {nombre_base}...")
        try:
            hojas = pd.read_excel(archivo, sheet_name=None, engine="openpyxl")
        except Exception as e:
            print(f"   └─ [ERROR] No se pudo leer {nombre_base}: {e}")
            continue

        for nombre_hoja, df in hojas.items():
            nombre_hoja_lower = nombre_hoja.lower().strip()
            df["Origen"] = nombre_base

            # Aplicar limpieza a todas las columnas tipo texto
            for col in df.select_dtypes(include=["object"]).columns:
                df[col] = df[col].apply(limpiar_texto)

            # Si existe una columna llamada "Fecha", formatearla
            if "Fecha" in df.columns:
                df["Fecha"] = formatear_fecha(df["Fecha"])

            if nombre_hoja_lower == "brutas":
                consolidados["brutas"].append(df)
            elif nombre_hoja_lower == "netas":
                consolidados["netas"].append(df)
            elif nombre_hoja_lower == "blindajes":
                consolidados["blindajes"].append(df)
            elif "movimientos" in nombre_hoja_lower:
                consolidados["movimientos OT"].append(df)

    print("\nGenerando archivos consolidados...")
    archivos_creados = 0
    for nombre, lista_df in consolidados.items():
        if lista_df:
            df_final = pd.concat(lista_df, ignore_index=True)
            archivo_salida = os.path.join(ruta_salida, f"{nombre}_consolidado.txt")
            # Guardado seguro con encoding utf-8-sig para caracteres en español
            df_final.to_csv(archivo_salida, sep=";", index=False, encoding="utf-8-sig")
            print(f"  [OK] {nombre}_consolidado.txt -> {len(df_final)} filas consolidadas.")
            archivos_creados += 1
            
    print("\n" + "=" * 65)
    if archivos_creados > 0:
        print(f"ÉXITO: Se crearon {archivos_creados} archivo(s) TXT en: {ruta_salida}")
    else:
        print("AVISO: No se encontraron pestañas coincidentes ('brutas', 'netas', 'blindajes', 'movimientos').")
    print("=" * 65)
    
    input("\nPresione Enter para salir...")

if __name__ == "__main__":
    main()
