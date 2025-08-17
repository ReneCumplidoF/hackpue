# Test file: https://storage.googleapis.com/generativeai-downloads/data/16000.wav
# Install helpers for converting files: pip install librosa soundfile
import asyncio
import io
from pathlib import Path
import wave
from google import genai
from google.genai import types
import soundfile as sf
import librosa
import os

client = genai.Client(
    api_key=os.environ.get("GEMINI_API_KEY")
)

# ========================================
# CONFIGURACIONES DEL MODELO - MODIFICA AQUÍ
# ========================================

# Modelo de IA a utilizar
MODEL_NAME = "gemini-2.5-flash-preview-native-audio-dialog"

# Configuraciones del modelo
MODEL_CONFIG = {
    # Modalidades de respuesta
    "response_modalities": ["AUDIO"],
    
    # Instrucciones del sistema (lee desde prompt.md)
    "system_instruction": Path("prompt.md").read_text(),
    
    # Configuración de voz (opcional)
    "speech_config": {
        "voice_config": {
            "prebuilt_voice_config": {
                "voice_name": "Zephyr"  # Opciones: Zephyr, Echo, Nova, etc.
            }
        }
    },
    
    # Configuración de compresión de contexto (opcional)
    "context_window_compression": {
        "trigger_tokens": 25600,
        "sliding_window": {
            "target_tokens": 12800
        }
    },
    
    # Configuración de resolución de medios (opcional)
    "media_resolution": "MEDIA_RESOLUTION_MEDIUM",  # Opciones: LOW, MEDIUM, HIGH
    
    # Configuración de temperatura (opcional - para modelos que lo soporten)
    "temperature": 0.9,  # Rango: 0.0 a 1.0 (0.0 = determinístico, 1.0 = muy creativo)
    
    # Configuración de top_p (opcional)
    "top_p": 0.95,  # Rango: 0.0 a 1.0
    
    # Configuración de top_k (opcional)
    "top_k": 40,  # Número de tokens a considerar
    
    # Configuración de max_output_tokens (opcional)
    "max_output_tokens": 1000,  # Máximo de tokens en la respuesta
}

# Configuración de audio de salida
AUDIO_CONFIG = {
    "sample_rate": 24000,  # Hz - Calidad del audio de salida
    "channels": 1,         # Mono
    "sample_width": 2,     # 16-bit
    "output_filename": "audio_response.wav"
}

# Configuración de la API
API_CONFIG = {
    "api_version": "v1beta",
    "timeout": 300,  # segundos
    "retry_attempts": 3
}

# ========================================
# FIN DE CONFIGURACIONES
# ========================================

# Aplicar configuraciones
client = genai.Client(
    http_options={"api_version": API_CONFIG["api_version"]},
    api_key=os.environ.get("GEMINI_API_KEY")
)

# Usar las configuraciones definidas arriba
model = MODEL_NAME
config = MODEL_CONFIG

async def generate_audio_response():
    """Genera una respuesta de audio cuando se recibe la señal"""
    async with client.aio.live.connect(model=model, config=config) as session:
        
        # Enviamos la señal para activar la generación de audio
        await session.send_realtime_input(
            text="_click_"
        )
        
        # Configuramos el archivo de salida usando las configuraciones
        wf = wave.open(AUDIO_CONFIG["output_filename"], "wb")
        wf.setnchannels(AUDIO_CONFIG["channels"])
        wf.setsampwidth(AUDIO_CONFIG["sample_width"])
        wf.setframerate(AUDIO_CONFIG["sample_rate"])
        
        print("Generando audio...")
        
        # Recibimos la respuesta de audio
        async for response in session.receive():
            if response.data is not None:
                wf.writeframes(response.data)
                print(".", end="", flush=True)  # Indicador de progreso
            elif response.text:
                print(f"\nTexto recibido: {response.text}")
        
        wf.close()
        print(f"\n¡Audio generado exitosamente! Guardado como '{AUDIO_CONFIG['output_filename']}'")

def show_current_config():
    """Muestra la configuración actual del modelo"""
    print("\n" + "="*50)
    print("CONFIGURACIÓN ACTUAL DEL MODELO")
    print("="*50)
    print(f"Modelo: {MODEL_NAME}")
    print(f"Voz: {MODEL_CONFIG.get('speech_config', {}).get('voice_config', {}).get('prebuilt_voice_config', {}).get('voice_name', 'No configurada')}")
    print(f"Temperatura: {MODEL_CONFIG.get('temperature', 'No configurada')}")
    print(f"Resolución de medios: {MODEL_CONFIG.get('media_resolution', 'No configurada')}")
    print(f"Archivo de salida: {AUDIO_CONFIG['output_filename']}")
    print(f"Calidad de audio: {AUDIO_CONFIG['sample_rate']} Hz, {AUDIO_CONFIG['channels']} canal(es), {AUDIO_CONFIG['sample_width']*8}-bit")
    print("="*50)

def modify_config():
    """Permite modificar configuraciones básicas"""
    global MODEL_CONFIG, AUDIO_CONFIG
    
    print("\n" + "="*50)
    print("MODIFICAR CONFIGURACIÓN")
    print("="*50)
    print("1. Cambiar voz")
    print("2. Cambiar temperatura")
    print("3. Cambiar resolución de medios")
    print("4. Cambiar archivo de salida")
    print("5. Cambiar calidad de audio")
    print("6. Volver al menú principal")
    
    choice = input("\nSelecciona una opción (1-6): ")
    
    if choice == "1":
        voices = ["Zephyr", "Echo", "Nova", "Shimmer", "Breeze"]
        print(f"Voces disponibles: {', '.join(voices)}")
        new_voice = input("Nueva voz: ").strip()
        if new_voice in voices:
            if "speech_config" not in MODEL_CONFIG:
                MODEL_CONFIG["speech_config"] = {}
            if "voice_config" not in MODEL_CONFIG["speech_config"]:
                MODEL_CONFIG["speech_config"]["voice_config"] = {}
            if "prebuilt_voice_config" not in MODEL_CONFIG["speech_config"]["voice_config"]:
                MODEL_CONFIG["speech_config"]["voice_config"]["prebuilt_voice_config"] = {}
            MODEL_CONFIG["speech_config"]["voice_config"]["prebuilt_voice_config"]["voice_name"] = new_voice
            print(f"✅ Voz cambiada a: {new_voice}")
        else:
            print("❌ Voz no válida")
    
    elif choice == "2":
        try:
            new_temp = float(input("Nueva temperatura (0.0-1.0): "))
            if 0.0 <= new_temp <= 1.0:
                MODEL_CONFIG["temperature"] = new_temp
                print(f"✅ Temperatura cambiada a: {new_temp}")
            else:
                print("❌ Temperatura debe estar entre 0.0 y 1.0")
        except ValueError:
            print("❌ Valor no válido")
    
    elif choice == "3":
        resolutions = ["LOW", "MEDIUM", "HIGH"]
        print(f"Resoluciones disponibles: {', '.join(resolutions)}")
        new_res = input("Nueva resolución: ").strip().upper()
        if new_res in resolutions:
            MODEL_CONFIG["media_resolution"] = new_res
            print(f"✅ Resolución cambiada a: {new_res}")
        else:
            print("❌ Resolución no válida")
    
    elif choice == "4":
        new_filename = input("Nuevo nombre de archivo (con extensión .wav): ").strip()
        if new_filename.endswith('.wav'):
            AUDIO_CONFIG["output_filename"] = new_filename
            print(f"✅ Archivo de salida cambiado a: {new_filename}")
        else:
            print("❌ El archivo debe terminar en .wav")
    
    elif choice == "5":
        print("Calidades disponibles:")
        print("1. Baja (16kHz, 16-bit)")
        print("2. Media (24kHz, 16-bit)")
        print("3. Alta (48kHz, 24-bit)")
        quality_choice = input("Selecciona calidad (1-3): ")
        
        if quality_choice == "1":
            AUDIO_CONFIG.update({"sample_rate": 16000, "sample_width": 2})
        elif quality_choice == "2":
            AUDIO_CONFIG.update({"sample_rate": 24000, "sample_width": 2})
        elif quality_choice == "3":
            AUDIO_CONFIG.update({"sample_rate": 48000, "sample_width": 3})
        else:
            print("❌ Opción no válida")
            return
        
        print(f"✅ Calidad de audio cambiada a: {AUDIO_CONFIG['sample_rate']} Hz, {AUDIO_CONFIG['sample_width']*8}-bit")
    
    elif choice == "6":
        return
    
    else:
        print("❌ Opción no válida")

async def main():
    """Función principal que espera la señal del usuario"""
    print("=== Robot Consejero Digital ===")
    print("Presiona Enter para generar un nuevo consejo de audio")
    print("Escribe 'config' para ver/modificar configuración")
    print("Escribe 'salir' para terminar")
    print("=" * 30)
    
    while True:
        user_input = input("\nPresiona Enter para generar audio, 'config' para configuración o 'salir' para terminar: ")
        
        if user_input.lower() == 'salir':
            print("¡Hasta luego! 👋")
            break
        elif user_input.lower() == 'config':
            show_current_config()
            modify_config()
        elif user_input == "" or user_input.lower() == "generar":
            try:
                await generate_audio_response()
            except Exception as e:
                print(f"Error al generar audio: {e}")
        else:
            print("Comando no reconocido. Presiona Enter para generar audio, 'config' para configuración o 'salir' para terminar.")

if __name__ == "__main__":
    asyncio.run(main())