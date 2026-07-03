import os
import requests
from dotenv import load_dotenv
from supabase import create_client, Client
from anthropic import Anthropic

# 1. Cargar variables de entorno
load_dotenv(dotenv_path=".env.local")

SUPABASE_URL = os.getenv("SUPABASE_URL") or os.getenv("NEXT_PUBLIC_SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")

if not all([SUPABASE_URL, SUPABASE_KEY, ANTHROPIC_API_KEY]):
    print("❌ Error: Faltan variables de entorno en .env.local")
    exit()

# 2. Inicializar clientes
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
anthropic_client = Anthropic(api_key=ANTHROPIC_API_KEY)

def obtener_proxima_keyword():
    """Trae la primera palabra clave disponible que NO esté completada o fallida."""
    # Filtramos para que ignore 'completed' y 'failed' y solo traiga las pendientes
    response = (
        supabase.table("keywords_queue")
        .select("*")
        .not_.in_("status", ["completed", "failed"])
        .limit(1)
        .execute()
    )
    if response.data:
        return response.data[0]
    return None

def actualizar_estado_keyword(id_fila, nuevo_estado="completed", mensaje_error=None):
    """Actualiza el estado de la fila en Supabase para que no se repita."""
    print(f"🔄 Actualizando estado de la keyword en Supabase a '{nuevo_estado}'...")
    datos_actualizar = {"status": nuevo_estado}
    
    if mensaje_error:
        datos_actualizar["error_message"] = mensaje_error
        
    try:
        supabase.table("keywords_queue").update(datos_actualizar).eq("id", id_fila).execute()
        print("✅ ¡Base de datos actualizada correctamente!")
    except Exception as e:
        print(f"⚠️ No se pudo actualizar el estado en Supabase: {e}")

def generar_articulo_con_claude(keyword, secundarias, intencion):
    """Le pide a Claude que redacte el post."""
    print(f"🤖 Claude está redactando el artículo para: '{keyword}'...")
    
    prompt = f"""
    Actúa como un experto en SEO y redacción de contenidos. 
    Escribe un artículo de blog extenso y optimizado para SEO basado en la siguiente información:
    
    - Palabra clave principal: "{keyword}"
    - Palabras clave secundarias a incluir naturalmente: {secundarias}
    - Intención de búsqueda del usuario: "{intencion}"
    
    Requisitos estrictos:
    - Idioma: Español neutro.
    - Estructura: Usa títulos H2 y H3 (formato Markdown con ## y ###).
    - Estilo: Atrapante, informativo y natural.
    - No incluyas el título H1 dentro del texto, empieza directamente en el contenido o H2.
    - Incluye una breve introducción y una conclusión.
    """

    message = anthropic_client.messages.create(
        model="claude-sonnet-5",
        max_tokens=3000,
        system="Eres un redactor SEO profesional que escribe en español neutro.",
        messages=[{"role": "user", "content": prompt}]
    )
    
    # Filtrar solo el bloque de texto ignorando el razonamiento interno de Claude 5
    texto_articulo = ""
    for block in message.content:
        if block.type == "text":
            texto_articulo += block.text
            
    if not texto_articulo:
        raise Exception("No se pudo extraer texto del artículo de la respuesta de Claude.")
        
    return texto_articulo

def generar_url_imagen_pollinations(keyword):
    """Genera una URL de imagen usando Pollinations.ai (Gratis)."""
    prompt_imagen = f"blog post cover about {keyword}, professional photography, high resolution"
    prompt_encodado = requests.utils.quote(prompt_imagen)
    return f"https://image.pollinations.ai/p/{prompt_encodado}?width=800&height=500&nologo=true"

def guardar_articulo_local(keyword, contenido, url_imagen):
    """Guarda el artículo en un archivo .md dentro de la carpeta 'articulos'."""
    os.makedirs("src/articulos", exist_ok=True)
    nombre_archivo = f"src/articulos/{keyword.lower().replace(' ', '_')}.md"
    
    with open(nombre_archivo, "w", encoding="utf-8") as f:
        f.write(f"# {keyword.title()}\n\n")
        f.write(f"![Imagen de portada]({url_imagen})\n\n")
        f.write(contenido)
    print(f"💾 ¡Artículo guardado localmente en: {nombre_archivo}!")

# --- FLUJO PRINCIPAL ---
if __name__ == "__main__":
    print("🚀 Iniciando el Generador Automático de Artículos...")
    
    keyword_data = obtener_proxima_keyword()
    
    if not keyword_data:
        print("☕ No se encontraron palabras clave pendientes en Supabase. ¡Todo procesado!")
    else:
        id_fila = keyword_data.get("id")
        keyword_texto = keyword_data.get("keyword_principal")
        secundarias = f"{keyword_data.get('keyword_secundaria_1', '')}, {keyword_data.get('keyword_secundaria_2', '')}"
        intencion = keyword_data.get("intencion_busqueda", "Informativa")
        
        print(f"📌 Keyword principal encontrada: '{keyword_texto}' (ID: {id_fila})")
        
        try:
            # 1. Generar contenido
            articulo_markdown = generar_articulo_con_claude(keyword_texto, secundarias, intencion)
            
            # 2. Generar Imagen
            url_imagen = generar_url_imagen_pollinations(keyword_texto)
            
            # 3. Guardar localmente
            guardar_articulo_local(keyword_texto, articulo_markdown, url_imagen)
            
            # 4. Actualizar base de datos
            actualizar_estado_keyword(id_fila, nuevo_estado="completed")
            print("🎉 ¡Proceso terminado con éxito!")
            
        except Exception as e:
            print(f"❌ Ocurrió un error durante el proceso: {e}")
            actualizar_estado_keyword(id_fila, nuevo_estado="failed", mensaje_error=str(e))