from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from playwright.sync_api import sync_playwright
import os
from dotenv import load_dotenv

# 1. Inicializar FastAPI
app = FastAPI()

# 2. Configurar CORS (Vital para que React pueda leer los datos)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_methods=["*"],
    allow_headers=["*"],
)

load_dotenv()

# 3. Convertir tu lógica en un "Endpoint" de la API
@app.get("/consultar")
def consultar_cfe():
    with sync_playwright() as p:
        # headless=True para producción, False para pruebas
        browser = p.chromium.launch(headless=False) 
        page = browser.new_page()
        
        try:
            page.goto("https://app.cfe.mx/Aplicaciones/CCFE/MiEspacio/Login.aspx")
            
            # Llenar datos desde tu .env
            page.fill('input#Usuario', os.getenv("CFE_USER"))
            page.fill('input#Password', os.getenv("CFE_PASS"))
            page.click('input#btnLogin')
            
            page.wait_for_load_state("networkidle")
            
            # Extraer datos
            # Nota: Si estos selectores fallan, usa page.pause() para investigar
            saldo = page.locator(".monto-a-pagar").inner_text()
            fecha = page.locator(".fecha-vencimiento").inner_text()
            
            browser.close()
            return {
                "status": "success",
                "saldo": saldo,
                "vencimiento": fecha
            }
            
        except Exception as e:
            browser.close()
            return {"status": "error", "message": str(e)}

# Bloque para ejecución directa (opcional con uvicorn)
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
