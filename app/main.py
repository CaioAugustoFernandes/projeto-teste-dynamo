from typing import Annotated

from boto3.dynamodb.conditions import Key
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.dynamo import (
    DATA_ATUALIZACAO_INDEX,
    SEGMENTO_INDEX,
    TABLE_NAME,
    ensure_table,
    seed_table_if_needed,
)


app = FastAPI(title="Cadastro Cliente API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

table = None


@app.on_event("startup")
def startup_event():
    global table
    table = ensure_table()
    inserted = seed_table_if_needed(table)
    if inserted:
        print(f"Tabela {TABLE_NAME} populada com {inserted} registros.")


@app.get("/")
def index():
    return FileResponse("static/index.html")


app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/health")
def health():
    return {"status": "ok", "table": TABLE_NAME}


@app.get("/clientes/{id_cliente}")
def get_cliente_by_id(id_cliente: str):
    response = table.get_item(Key={"ID_CLIENTE": id_cliente})
    item = response.get("Item")
    if not item:
        raise HTTPException(status_code=404, detail="Cliente nao encontrado")
    return item


@app.get("/clientes")
def list_clientes(
    limit: Annotated[int, Query(ge=1, le=100)] = 25,
):
    response = table.scan(Limit=limit)
    return {
        "count": len(response.get("Items", [])),
        "items": response.get("Items", []),
    }


@app.get("/clientes/segmento/{segmento}")
def get_clientes_by_segmento(
    segmento: str,
    limit: Annotated[int, Query(ge=1, le=100)] = 25,
):
    response = table.query(
        IndexName=SEGMENTO_INDEX,
        KeyConditionExpression=Key("segmento").eq(segmento),
        Limit=limit,
    )
    return {
        "segmento": segmento,
        "count": len(response.get("Items", [])),
        "items": response.get("Items", []),
    }


@app.get("/clientes/data-atualizacao/{data_atualizacao}")
def get_clientes_by_data_atualizacao(
    data_atualizacao: str,
    limit: Annotated[int, Query(ge=1, le=100)] = 25,
):
    response = table.query(
        IndexName=DATA_ATUALIZACAO_INDEX,
        KeyConditionExpression=Key("data_atualizacao").eq(data_atualizacao),
        Limit=limit,
    )
    return {
        "data_atualizacao": data_atualizacao,
        "count": len(response.get("Items", [])),
        "items": response.get("Items", []),
    }
