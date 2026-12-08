from .client import APIClient
def record(stream,item): return {"type":"RECORD","stream":stream,"record":item}
def state(value): return {"type":"STATE","value":value}
class Connector:
    def __init__(self,api,client=None): self.client=client or APIClient(api)

    def iter_sync(self,start_offset=0):
        offset=start_offset
        while True:
            page=self.client.fetch_page(offset); records=page.get("records",[])
            nxt=page.get("next_offset")
            for item in records: yield record("items",item)
            # Checkpoint follows the complete page; consumer persists only after processing prior records.
            new_offset=(records[-1].get("id",offset+len(records)-1)+1) if records else offset
            yield state({"offset":new_offset})
            if nxt is None: break
            offset=nxt

    def sync(self,start_offset=0):
        # Convenience collector for small tests only; production should consume iter_sync().
        return list(self.iter_sync(start_offset))
