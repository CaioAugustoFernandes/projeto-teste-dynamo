import os
import time
from datetime import date, timedelta

import boto3
from botocore.exceptions import ClientError, EndpointConnectionError


TABLE_NAME = os.getenv("DYNAMODB_TABLE_NAME", "cadastro_cliente")
ENDPOINT_URL = os.getenv("DYNAMODB_ENDPOINT_URL", "http://localhost:8000")
REGION_NAME = os.getenv("AWS_DEFAULT_REGION", "us-east-1")

DATA_ATUALIZACAO_INDEX = "gsi_data_atualizacao"
SEGMENTO_INDEX = "gsi_segmento"


def dynamodb_resource():
    return boto3.resource(
        "dynamodb",
        endpoint_url=ENDPOINT_URL,
        region_name=REGION_NAME,
        aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID", "local"),
        aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY", "local"),
    )


def dynamodb_client():
    return boto3.client(
        "dynamodb",
        endpoint_url=ENDPOINT_URL,
        region_name=REGION_NAME,
        aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID", "local"),
        aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY", "local"),
    )


def wait_for_dynamodb(max_attempts: int = 30) -> None:
    client = dynamodb_client()
    for attempt in range(1, max_attempts + 1):
        try:
            client.list_tables()
            return
        except EndpointConnectionError:
            if attempt == max_attempts:
                raise
            time.sleep(1)


def ensure_table():
    wait_for_dynamodb()
    resource = dynamodb_resource()
    table = resource.Table(TABLE_NAME)

    try:
        table.load()
        return table
    except ClientError as exc:
        error_code = exc.response.get("Error", {}).get("Code")
        if error_code != "ResourceNotFoundException":
            raise

    table = resource.create_table(
        TableName=TABLE_NAME,
        KeySchema=[
            {"AttributeName": "ID_CLIENTE", "KeyType": "HASH"},
        ],
        AttributeDefinitions=[
            {"AttributeName": "ID_CLIENTE", "AttributeType": "S"},
            {"AttributeName": "data_atualizacao", "AttributeType": "S"},
            {"AttributeName": "segmento", "AttributeType": "S"},
        ],
        GlobalSecondaryIndexes=[
            {
                "IndexName": DATA_ATUALIZACAO_INDEX,
                "KeySchema": [
                    {"AttributeName": "data_atualizacao", "KeyType": "HASH"},
                ],
                "Projection": {"ProjectionType": "ALL"},
            },
            {
                "IndexName": SEGMENTO_INDEX,
                "KeySchema": [
                    {"AttributeName": "segmento", "KeyType": "HASH"},
                ],
                "Projection": {"ProjectionType": "ALL"},
            },
        ],
        BillingMode="PAY_PER_REQUEST",
    )
    table.wait_until_exists()
    return table


def make_seed_customer(index: int) -> dict:
    segmentos = ["varejo", "alta_renda", "empresarial", "publico", "digital"]
    tipos_pessoa = ["PF", "PJ"]
    base_date = date(2026, 1, 1)
    current_date = base_date + timedelta(days=index % 30)
    tipo_pessoa = tipos_pessoa[index % len(tipos_pessoa)]

    if tipo_pessoa == "PF":
        numero_documento = f"{10000000000 + index:011d}"
        nome = f"Cliente Pessoa Fisica {index:03d}"
    else:
        numero_documento = f"{10000000000000 + index:014d}"
        nome = f"Cliente Empresa {index:03d}"

    return {
        "ID_CLIENTE": f"CLI#{index:03d}",
        "segmento": segmentos[index % len(segmentos)],
        "codigo_grupo": f"GRP#{(index % 10) + 1:02d}",
        "data_atualizacao": current_date.isoformat(),
        "tipo_pessoa": tipo_pessoa,
        "nome": nome,
        "numero_documento": numero_documento,
    }


def seed_table_if_needed(table) -> int:
    response = table.scan(Select="COUNT")
    if response.get("Count", 0) >= 100:
        return 0

    items = [make_seed_customer(index) for index in range(1, 101)]
    with table.batch_writer(overwrite_by_pkeys=["ID_CLIENTE"]) as batch:
        for item in items:
            batch.put_item(Item=item)
    return len(items)
