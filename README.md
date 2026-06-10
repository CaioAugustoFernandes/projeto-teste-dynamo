# Projeto Teste DynamoDB

Projeto simples em Python para testar consultas em uma tabela DynamoDB Local chamada `cadastro_cliente`.

## Estrutura

- DynamoDB Local em container Docker, rodando em memoria.
- API Python com FastAPI.
- Tabela `cadastro_cliente` criada automaticamente no startup.
- Chave primária `ID_CLIENTE`.
- GSI `gsi_data_atualizacao` com partition key `data_atualizacao`.
- GSI `gsi_segmento` com partition key `segmento`.
- Carga inicial automática com 100 registros.
- Frontend simples servido pela própria API.

## Como rodar

```bash
docker compose up --build
```

Depois acesse:

- Frontend: http://localhost:8081
- Swagger/OpenAPI: http://localhost:8081/docs
- DynamoDB Local: http://localhost:8000

## Endpoints

```text
GET /health
GET /clientes?limit=25
GET /clientes/{id_cliente}
GET /clientes/segmento/{segmento}?limit=25
GET /clientes/data-atualizacao/{data_atualizacao}?limit=25
```

## Exemplos

```bash
curl http://localhost:8081/clientes/CLI%23001
curl http://localhost:8081/clientes/segmento/varejo
curl http://localhost:8081/clientes/data-atualizacao/2026-01-02
```

Os IDs criados seguem o formato `CLI#001` ate `CLI#100`.
