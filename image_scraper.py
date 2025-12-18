import os
import requests
import time
import random
from duckduckgo_search import DDGS
from PIL import Image
from io import BytesIO

def download_images(query, max_images=20):
    # 1. Variabelen direct initialiseren om UnboundLocalError te voorkomen
    count = 0
    save_folder = f"images_{query.replace(' ', '_')}"
    
    if not os.path.exists(save_folder):
        os.makedirs(save_folder)

    print(f"Zoeken naar '{query}' op DuckDuckGo...")
    
    headers_search = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
    }

    try:
        # 2. De zoekopdracht uitvoeren
        with DDGS(headers=headers_search) as ddgs:
            results = ddgs.images(query, max_results=max_images)
            
            # Controleer of er resultaten zijn
            if not results:
                print("Geen resultaten gevonden.")
                return

            for res in results:
                if count >= max_images:
                    break
                    
                image_url = res.get('image')
                if not image_url:
                    continue

                try:
                    # 3. Langere pauze voor extra veiligheid
                    pauze = random.uniform(4, 7)
                    print(f"Wachten... ({pauze:.1f}s pauze voor veiligheid)")
                    time.sleep(pauze) 
                    
                    response = requests.get(image_url, timeout=15, headers=headers_search)
                    response.raise_for_status()
                    
                    img = Image.open(BytesIO(response.content))
                    img_format = img.format.lower()
                    
                    file_path = os.path.join(save_folder, f"image_{count+1}.{img_format}")
                    with open(file_path, "wb") as f:
                        f.write(response.content)
                    
                    print(f" ✅ [{count+1}/{max_images}] Gedownload: {image_url}")
                    count += 1
                    
                except Exception as e:
                    print(f" ❌ Fout bij downloaden van {image_url}: {e}")
                    continue

    except Exception as e:
        if "Ratelimit" in str(e) or "403" in str(e):
            print("\n❌ Error: DuckDuckGo blokkeert de aanvraag nog steeds (Ratelimit/403).")
            print("BELANGRIJK: Je huidige IP-adres staat waarschijnlijk op een zwarte lijst.")
            print("OPLOSSINGEN:")
            print("1. Schakel je wifi uit en gebruik je mobiele hotspot (nieuw IP).")
            print("2. Wacht minimaal 15-30 minuten zonder het script te starten.")
            print("3. Gebruik een VPN als je die hebt.")
        else:
            print(f"Er is een onverwachte fout opgetreden: {e}")

    print(f"\nKlaar! {count} afbeeldingen verwerkt.")

if __name__ == "__main__":
    zoekterm = input("Voer een zoekterm in voor afbeeldingen: ")
    download_images(zoekterm, max_images=5)