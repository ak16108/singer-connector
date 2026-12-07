class Response:
    def __init__(self,status,payload=None,headers=None):
        self.status_code=status; self.payload=payload or {}; self.headers=headers or {}
    def json(self): return self.payload

class FakeAPI:
    def __init__(self,total_records=10000,page_size=500,failures=None,payload_bytes=256):
        self.total_records=total_records; self.page_size=page_size
        self.failures=list(failures or []); self.payload_bytes=payload_bytes; self.calls=0
    def get_page(self,offset):
        self.calls+=1
        if self.failures:
            status,headers=self.failures.pop(0)
            return Response(status,headers=headers)
        end=min(offset+self.page_size,self.total_records)
        value="x"*self.payload_bytes
        return Response(200,{"records":[{"id":i,"value":value} for i in range(offset,end)],
                             "next_offset":end if end<self.total_records else None})
