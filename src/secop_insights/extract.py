import requests
BASE_URL="https://www.datos.gov.co/resource/jbjy-vk9h.json"

def fetch_page(limit:int,offset:int)->list[dict]:
    """Fetch one page of contracts from the SECOP II API, ordered by :updated_at."""
    response = requests.get(BASE_URL,
                        params={"$limit":limit,"$select":":id,:updated_at,id_contrato",
                                "$offset":offset,"$order":":updated_at,:id"}
                                ,timeout=30,
                                )
    response.raise_for_status()
    data=response.json()
    return data

if __name__ == "__main__":
     records=fetch_page(limit=3,offset=0)
     print(len(records))
     print(records[0])