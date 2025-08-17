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

# Native audio output model:
model = "gemini-2.5-flash-preview-native-audio-dialog"

config = {
  "response_modalities": ["AUDIO"],
  "system_instruction": Path("prompt.md").read_text(),
}

async def generate_audio_response():
    """Genera una respuesta de audio cuando se recibe la señal"""
    async with client.aio.live.connect(model=model, config=config) as session:
        
        # Enviamos la señal para activar la generación de audio
        await session.send_realtime_input(
            text="_click_"
        )
        
        # Configuramos el archivo de salida
        wf = wave.open("audio_response.wav", "wb")
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(24000)  # Output es 24kHz
        
        print("Generando audio...")
        
        # Recibimos la respuesta de audio
        async for response in session.receive():
            if response.data is not None:
                wf.writeframes(response.data)
                print(".", end="", flush=True)  # Indicador de progreso
            elif response.text:
                print(f"\nTexto recibido: {response.text}")
        
        wf.close()
        print(f"\n¡Audio generado exitosamente! Guardado como 'audio_response.wav'")

async def main():
    """Función principal que espera la señal del usuario"""
    print("=== Robot Consejero Digital ===")
    print("Presiona Enter para generar un nuevo consejo de audio")
    print("Escribe 'salir' para terminar")
    print("=" * 30)
    
    while True:
        user_input = input("\nPresiona Enter para generar audio o 'salir' para terminar: ")
        
        if user_input.lower() == 'salir':
            print("¡Hasta luego! 👋")
            break
        elif user_input == "" or user_input.lower() == "generar":
            try:
                await generate_audio_response()
            except Exception as e:
                print(f"Error al generar audio: {e}")
        else:
            print("Comando no reconocido. Presiona Enter para generar audio o 'salir' para terminar.")

if __name__ == "__main__":
    asyncio.run(main())