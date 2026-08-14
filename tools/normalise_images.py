"""
Isometric normalisation and asset preparation.

Applies three rules to every candidate stimulus:
  1. discard portrait-oriented images (by `_v` filename suffix and by pixel ratio)
  2. resize to a fixed resolution using Lanczos resampling
  3. pad the encoded file with null bytes towards a common target size, so that
     transfer time does not vary with visual complexity

The padding does not alter the visible image. It approximates network isochrony;
it does not achieve it, since browser, hardware and local network conditions
still vary. Files that remain above target after compression are reported and
left unpadded rather than silently accepted.
"""

import os
from PIL import Image

# --- CONFIGURAÇÕES ---
INPUT_FOLDER = os.environ.get("STIMULUS_INPUT", "./NAPS_images")
OUTPUT_FOLDER = os.environ.get("STIMULUS_OUTPUT", "./images_normalized_fixed")
TARGET_SIZE = (500, 375)           # Resolução 4:3
TARGET_FILE_SIZE_KB = 100          # Tamanho fixo em KB (ajustável)
OUTPUT_FORMAT = "JPEG"             # Pode mudar-se para "PNG" ou "WEBP"
QUALITY = 85                       # Qualidade inicial para o encoder

if not os.path.exists(OUTPUT_FOLDER):
    os.makedirs(OUTPUT_FOLDER)

def normalize_and_filter():
    print(f"A iniciar normalização ({OUTPUT_FORMAT}). Alvo: {TARGET_FILE_SIZE_KB}KB")
    excluded_count = 0
    processed_count = 0
    
    for filename in os.listdir(INPUT_FOLDER):
        if filename.lower().endswith(('.jpg', '.jpeg', '.png')):
            # 1. Filtro por Nome (terminados em _v)
            if filename.lower().rsplit('.', 1)[0].endswith('_v'):
                print(f"✘ Excluída (Nome vertical): {filename}")
                excluded_count += 1
                continue

            try:
                img_path = os.path.join(INPUT_FOLDER, filename)
                with Image.open(img_path) as img:
                    # 2. Filtro por Proporção Real (Segurança extra)
                    width, height = img.size
                    if height > width:
                        print(f"✘ Excluída (Proporção vertical): {filename}")
                        excluded_count += 1
                        continue

                    # 3. Processamento
                    img = img.convert("RGB")
                    img_resized = img.resize(TARGET_SIZE, Image.Resampling.LANCZOS)
                    
                    extension = "jpg" if OUTPUT_FORMAT == "JPEG" else OUTPUT_FORMAT.lower()
                    clean_name = os.path.splitext(filename)[0]
                    output_path = os.path.join(OUTPUT_FOLDER, f"{clean_name}.{extension}")
                    
                    # Guardar imagem
                    img_resized.save(output_path, OUTPUT_FORMAT, quality=QUALITY, optimize=True)

                # 4. Padding Binário (Isocronia absoluta)
                target_bytes = TARGET_FILE_SIZE_KB * 1024
                current_size = os.path.getsize(output_path)
                
                if current_size <= target_bytes:
                    with open(output_path, "ab") as f:
                        f.write(b'\0' * (target_bytes - current_size))
                    processed_count += 1
                else:
                    print(f"⚠️ Aviso: {filename} excedeu o tamanho alvo ({current_size/1024:.1f}KB)")

            except Exception as e:
                print(f"Erro em {filename}: {e}")

    print(f"\n--- RELATÓRIO FINAL ---")
    print(f"Processadas com sucesso: {processed_count}")
    print(f"Excluídas (Verticais): {excluded_count}")
    print(f"Pasta de destino: {OUTPUT_FOLDER}")

if __name__ == "__main__":
    normalize_and_filter()