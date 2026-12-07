from .client import APIClient
def record(stream,record): return {"type":"RECORD","stream":stream,"record":record}
def state(value): return {"type":"STATE","value":value}
class Connector:
    def __init__(self,api): self.client=APIClient(api)
    def sync(self,start_offset=0):
        all_records=[]; offset=start_offset
        while True:
            page=self.client.fetch_page(offset); all_records.extend(page["records"])
            nxt=page.get("next_offset")
            if nxt is None: break
            offset=nxt
        messages=[record("items",r) for r in all_records]
        messages.append(state({"offset":offset+len(all_records)}))
        return messages
