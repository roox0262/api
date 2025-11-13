from fastapi import FastAPI, Request, Response, HTTPException
from dotenv import load_dotenv
import aiohttp
import os
import logging

# .env yükle
load_dotenv()

EXTERNAL_API_BASE = os.getenv("EXTERNAL_API_BASE")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)

app = FastAPI(title="Mertcan Proxy API")

@app.api_route("/api/{path:path}", methods=["GET", "POST"])
async def proxy(request: Request, path: str):
    params = dict(request.query_params)
    method = request.method

    logging.info(f"Yeni istek: {method} /api/{path} | params={params}")

    external_url = f"{EXTERNAL_API_BASE}/{path}"

    try:
        async with aiohttp.ClientSession() as session:
            if method == "GET":
                async with session.get(external_url, params=params) as resp:
                    content = await resp.read()
                    return Response(content=content, status_code=resp.status, media_type=resp.content_type)
            elif method == "POST":
                form_data = await request.form()
                async with session.post(external_url, data=form_data) as resp:
                    content = await resp.read()
                    return Response(content=content, status_code=resp.status, media_type=resp.content_type)
    except Exception as e:
        logging.error(f"Hata oluştu: {e}")
        raise HTTPException(status_code=500, detail="Dış API ile bağlantı kurulamadı")