import hashlib
import os
import time

import requests
from dotenv import load_dotenv

load_dotenv()
BASE_URL="https://www.datos.gov.co/resource/jbjy-vk9h.json"
REQUEST_TIME_SECONDS= 60
SELECTED_COLUMNS= [":id",":updated_at","nombre_entidad","departamento","nit_entidad",
                   "id_contrato","estado_contrato","fecha_de_firma","fecha_de_inicio_del_contrato",
                   "fecha_de_fin_del_contrato","documento_proveedor","proveedor_adjudicado",
                   "valor_del_contrato","valor_de_pago_adelantado","valor_facturado",
                   "valor_pendiente_de_pago","valor_pagado","valor_pendiente_de",
                   "valor_pendiente_de_ejecucion","el_contrato_puede_ser_prorrogado","modalidad_de_contratacion",
                   "dias_adicionados","tipo_de_contrato"]
def fetch_page(limit:int,offset:int,max_retries:int=3)->list[dict]:
    """Fetch one page of contracts from the SECOP II API, ordered by :updated_at."""
    retry=1
    while retry<=max_retries:
        try:    
            response = requests.get(BASE_URL,
                        params={"$limit":limit,"$select":",".join(SELECTED_COLUMNS),
                                "$offset":offset,"$order":":updated_at,:id"}
                                ,timeout=REQUEST_TIME_SECONDS,
                                )
            response.raise_for_status()
            data=response.json()
            return data
        except (requests.exceptions.Timeout,requests.exceptions.ConnectionError) as err:
            if retry==max_retries:
                raise
            else:
                wait_seconds= 2 ** retry
                print(f"Attempt {retry} failed ({type(err).__name__}). Retrying in {wait_seconds}s...")
                time.sleep(wait_seconds)
            retry+=1    

def fetch_all(page_size:int, max_pages: int, max_retries=3)->list[dict]:
    """Fetch the amount of pages desired from the SECOP II API"""
    offset=0
    pages=0
    data_complete = []
    while True:
        data=fetch_page(page_size,offset)
        data_complete.extend(data)
        offset+=page_size
        pages+=1
        print(f"Page {pages}: {len(data)} records (total: {len(data_complete)})")
        if len(data)<page_size or pages>=max_pages:
            break
    return data_complete


def get_salt() -> str:
    """Read the hashing salt from the environment, failing loudly if missing."""
    salt = os.environ.get("SUPPLIER_HASH_SALT")
    if not salt:
        raise RuntimeError("SUPPLIER_HASH_SALT is not set. Copy .env.example to .env and fill it in.")
    return salt


def pseudonymize(value: str, salt: str) -> str:
    """Return a salted SHA-256 hash: same input gives same output, but it cannot be reversed."""
    return hashlib.sha256((salt + value.strip()).encode("utf-8")).hexdigest()


def pseudonymize_records(records: list[dict], salt: str) -> list[dict]:
    """Replace documento_proveedor with proveedor_hash in every record."""
    for record in records:
        document = record.pop("documento_proveedor", None)
        record["proveedor_hash"] = pseudonymize(document, salt) if document else None
    return records


if __name__ == "__main__":
    salt = get_salt()
    records = fetch_all(page_size=1000, max_pages=1)
    records = pseudonymize_records(records, salt)
    print(len(records))
    print(records[0])