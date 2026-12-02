import requests , time
BASE_URL="https://www.datos.gov.co/resource/jbjy-vk9h.json"
REQUEST_TIME_SECONDS= 60
def fetch_page(limit:int,offset:int,max_retries:int=3)->list[dict]:
    """Fetch one page of contracts from the SECOP II API, ordered by :updated_at."""
    retry=1
    while retry<=max_retries:
        try:    
            response = requests.get(BASE_URL,
                        params={"$limit":limit,"$select":":id,:updated_at,id_contrato",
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


if __name__ == "__main__":
     records=fetch_all(page_size=1000,max_pages=3)
     print(len(records))
