import time
class APIClient:
    def __init__(self,api,max_retries=3): self.api=api; self.max_retries=max_retries
    def fetch_page(self,offset):
        retries=0
        while True:
            r=self.api.get_page(offset)
            if r.status_code==200: return r.json()
            retries+=1
            if retries>self.max_retries: raise RuntimeError(f"HTTP {r.status_code}")
            time.sleep(0)
import random,time
RETRYABLE={429,500,502,503,504}
class APIError(RuntimeError): pass
class APIClient:
    def __init__(self,api,max_retries=3,base_delay=.05,max_delay=1.0,sleep=time.sleep,random_fn=random.random):
        self.api=api; self.max_retries=max_retries; self.base_delay=base_delay
        self.max_delay=max_delay; self.sleep=sleep; self.random_fn=random_fn
    def delay(self,attempt,headers):
        value=headers.get("Retry-After") or headers.get("retry-after")
        if value is not None:
            try: return min(max(float(value),0.0),self.max_delay)
            except (ValueError,TypeError): pass
        exp=min(self.base_delay*(2**(attempt-1)),self.max_delay)
        return min(exp*(.5+self.random_fn()),self.max_delay)
    def fetch_page(self,offset):
        retries=0
        while True:
            r=self.api.get_page(offset)
            if r.status_code==200: return r.json()
            if r.status_code not in RETRYABLE:
                raise APIError(f"Non-retryable HTTP {r.status_code}")
            if retries>=self.max_retries: raise APIError(f"Retry limit exhausted: HTTP {r.status_code}")
            retries+=1; self.sleep(self.delay(retries,r.headers))
