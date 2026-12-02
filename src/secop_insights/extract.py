import requests
BASE_URL="https://www.datos.gov.co/resource/jbjy-vk9h.json"

def fetch_page(limit:int,offset:int)->list[dict]:
    """Fetch one page of contracts from the SECOP II API, ordered by :updated_at."""
    response = requests.get(BASE_URL,
                        params={"$limit":limit,"$select":":id,:updated_at,id_contrato",
                                "$offset":offset,"$order":":updated_at,:id"}
                                ,timeout=60,
                                )
    response.raise_for_status()
    data=response.json()
    return data

def fetch_all(page_size:int, max_pages: int)->list[dict]:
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


if __name__ == "__main__":
     records=fetch_all(page_size=1000,max_pages=3)
     print(len(records))
