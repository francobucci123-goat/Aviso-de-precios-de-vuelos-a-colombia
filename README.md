# Notificador de precios de vuelos → Cartagena (CTG)

Este mini‑app consulta **Amadeus Flight Offers Search** y te **avisa por Telegram** cuando hay vuelos
con precio ≤ tu umbral (por defecto **USD 380**) para **Cartagena (CTG)** en fechas específicas
(**2026‑01‑10** o **2026‑01‑11**).

> ⚠️ Importante: Kiwi Tequila API ya no ofrece acceso libre para nuevos usuarios (B2B/partners).
> Recomendamos usar **Amadeus Self‑Service**. Ver notas en la sección _Fuentes_.

## 1) Requisitos

- Python 3.9+
- Una cuenta *gratuita* de **Amadeus for Developers** (obtendrás `API Key` y `API Secret`).
- Un **bot de Telegram** (token) y tu `chat_id` para recibir avisos.

## 2) Instalación

```bash
pip install -r requirements.txt
cp .env.example .env
# Editá .env con tus credenciales y preferencias
```

## 3) Configuración rápida (.env)

- `ORIGINS`: lista de aeropuertos de salida (IATA), por ejemplo `EZE,AEP`.
- `DESTINATION`: `CTG` (Cartagena).
- `DEPARTURE_DATES`: `2026-01-10,2026-01-11`.
- `MAX_PRICE`: `380` (USD).
- `ADULTS`: `1` (cambia si viajás de a 2, etc.).
- `NON_STOP`: `true` si querés solo vuelos directos.
- `TELEGRAM_BOT_TOKEN` y `TELEGRAM_CHAT_ID` para recibir mensajes.

## 4) Uso

```bash
python run.py
```

Si hay resultados ≤ el umbral, el script envía un mensaje a tu Telegram con el **mejor precio** y
un top 10 por origen/fecha. Guarda estado en `state.json` para no spamear si no hay mejoras.

### Programarlo (cron en Buenos Aires)

Ejemplo para ejecutarlo cada 2 horas (zona horaria del sistema):
```
0 */2 * * * cd /ruta/al/proyecto && /usr/bin/python run.py >> tracker.log 2>&1
```

## 5) Notas y alternativas

- **API**: Amadeus devuelve ofertas en tiempo (casi) real y permite filtrar por `maxPrice` y `currencyCode`.
- **Origen**: si querés comparar *todos* los aeropuertos cercanos, agregalos en `ORIGINS`.
- **Notificaciones**: podés cambiar Telegram por e‑mail/SMS añadiendo otro `Notifier` simple.

## 6) Fuentes útiles

- **Amadeus – Autenticación OAuth2 (Client Credentials)**: ver endpoint de token y formato de solicitud.  
- **Amadeus – Flight Offers Search**: parámetros como `originLocationCode`, `destinationLocationCode`, `departureDate`, `adults`, `currencyCode`, `maxPrice`, `max`.  
- **Telegram Bot API – sendMessage**: método para enviar mensajes a tu chat.

## 7) Descargo

Las tarifas cambian rápido. Usá este tracker como referencia y verificá el precio final antes de comprar.


### Notificaciones por Email (opcional)
Completá en `.env` las variables `SMTP_*` y `EMAIL_TO`. El script enviará **también** un email cuando haya una mejora de precio.
- Si tu proveedor es Gmail, podrías usar `smtp.gmail.com:587` con **App Password**.
- Si no configurás SMTP, simplemente se omitirá el envío por correo.


### Restricción de duración
El script descarta automáticamente vuelos cuya duración total exceda **12 horas** (720 minutos), aun si cumplen con el precio.


## Deploy en Render (fácil, plan gratis)
1. Subí este proyecto a un repositorio (GitHub/GitLab).
2. En Render, elegí **New +** → **Blueprint** y apuntá al repo que contiene `render.yaml`.
3. Render creará un **Worker** que ejecuta `start_loop.sh`, el cual corre `python run.py` cada `CHECK_INTERVAL_SECONDS` (2 horas por defecto).
4. En **Environment → Add Environment Variable**, cargá las variables de `.env` (AMAD_CLIENT_ID, AMAD_CLIENT_SECRET, ORIGINS=EZE,AEP, DESTINATION=CTG, DEPARTURE_DATES=2026-01-10,2026-01-11, MAX_PRICE=380, NON_STOP=false, etc.).
5. Deploy. El Worker quedará corriendo 24/7 y te enviará alertas por Telegram y/o Email cuando haya ofertas válidas (≤ 12h y ≤ USD 380).
