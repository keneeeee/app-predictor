# Deploy en Render — app-predictor

1. Ve a https://render.com y crea una cuenta (si no tienes).
2. En el dashboard haz click en **New + → Web Service**.
3. Conecta tu repositorio de GitHub (puedes subir este ZIP a un nuevo repo).
4. Cuando Render te pida configurar el servicio:
   - **Name**: app-predictor
   - **Environment**: Python
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python app.py`
5. Presiona **Create Web Service**. Render instalará dependencias y pondrá la app disponible en:
   `https://app-predictor.onrender.com` (si el nombre está libre).

Alternativa (subir ZIP manualmente):
- Si no quieres usar GitHub, crea un nuevo repo en GitHub y sube todo el contenido de este ZIP allí, luego sigue los pasos arriba.
