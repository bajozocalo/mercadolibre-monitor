from google.cloud import firestore
import requests
import os

# --- CONFIG ---
# These are loaded from Google Cloud Function Environment Variables
ML_API_URL = "https://api.mercadolibre.com/sites/MLM/search?q={}&sort=date_desc"
TELEGRAM_TOKEN = os.environ.get('TELEGRAM_TOKEN')
TELEGRAM_CHAT_ID = os.environ.get('TELEGRAM_CHAT_ID')
PRODUCT_QUERY = os.environ.get('PRODUCT_QUERY', 'puerta trasera derecha renault koleos 2019') # Default if unset
FIRESTORE_COLLECTION = os.environ.get('FIRESTORE_COLLECTION', 'vistos_autopartes')

db = firestore.Client()

def send_telegram_alert(item):
    msg = f"📦 **¡Nuevo item encontrado!**\n\n🔎 **Query:** {PRODUCT_QUERY}\n🏷️ **Titulo:** {item['title']}\n💰 **Precio:** ${item['price']}\n🔗 [Ver publicación]({item['permalink']})"
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {"chat_id": TELEGRAM_CHAT_ID, "text": msg, "parse_mode": "Markdown"}
    requests.post(url, json=payload)

def check_marketplace(request):
    print(f"🔎 Checking MercadoLibre for: {PRODUCT_QUERY}")
    
    # 1. Consultar API de MercadoLibre
    response = requests.get(ML_API_URL.format(PRODUCT_QUERY))
    if response.status_code != 200:
        return f"Error contacting ML API: {response.text}", 500
        
    data = response.json()
    results = data.get('results', [])[:5]  # Check top 5 most recent
    
    # 2. Referencia a Firestore para no repetir alertas
    collection_ref = db.collection(FIRESTORE_COLLECTION)
    new_items_count = 0
    
    for item in results:
        item_id = item['id']
        doc_ref = collection_ref.document(item_id)
        
        # Si el documento no existe, es nuevo
        if not doc_ref.get().exists:
            print(f"🚀 New item found: {item['title']}")
            send_telegram_alert(item)
            doc_ref.set({
                'title': item['title'],
                'price': item['price'],
                'url': item['permalink'],
                'query': PRODUCT_QUERY,
                'found_at': firestore.SERVER_TIMESTAMP
            })
            new_items_count += 1
            
    return f"Scan complete. {new_items_count} new alerts sent for query: {PRODUCT_QUERY}."
