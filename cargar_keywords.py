import os
from supabase import create_client, Client

# 1. Configuración de tu proyecto
# Acá ya te dejé puesta tu URL real que vimos en las capturas
SUPABASE_URL = "https://wkztyrengowhzgcbkouw.supabase.co"

# ¡IMPORTANTE! Reemplazá este texto con tu clave service_role real (la súper larga)
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6IndrenR5cmVuZ293aHpnY2Jrb3V3Iiwicm9sZSI6InNlcnZpY2Vfcm9sZSIsImlhdCI6MTc4MzA4NzkzMywiZXhwIjoyMDk4NjYzOTMzfQ.HFPixiZEo_9iHIslbTfs-2UwO46ox2B_rJwHcc2FPZQ"

# Conectamos Python con Supabase
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# 2. Lista de palabras clave de prueba (después podés cambiarlas por las tuyas)
mis_keywords = [
    {
        "keyword_principal": "mejor cafetera express 2026",
        "keyword_secundaria_1": "cafeteras profesionales baratas",
        "keyword_secundaria_2": "que cafetera comprar",
        "intencion_busqueda": "comercial"
    },
    {
        "keyword_principal": "como hacer cafe de especialidad en casa",
        "keyword_secundaria_1": "receta cafe filtrado",
        "keyword_secundaria_2": "molienda de cafe perfecta",
        "intencion_busqueda": "informativa"
    }
]

print("Iniciando la carga de palabras clave...")

# 3. El proceso que sube las keywords una por una
for kw in mis_keywords:
    try:
        response = supabase.table("keywords_queue").insert(kw).execute()
        print(f"✅ Subida con éxito: {kw['keyword_principal']}")
    except Exception as e:
        print(f"❌ No se pudo subir '{kw['keyword_principal']}': Puede que ya exista.")

print("¡Proceso terminado!")