import argparse,json,pathlib,tracemalloc
from singer_connector.api import FakeAPI
from singer_connector.connector import Connector
p=argparse.ArgumentParser(); p.add_argument("--config"); p.add_argument("--records",type=int,default=100000); p.add_argument("--page-size",type=int,default=500); a=p.parse_args()
cfg=json.loads(pathlib.Path(a.config).read_text()) if a.config else {}
bench=cfg.get("benchmark",{})
n=a.records or bench.get("record_counts",[100000])[-1]
size=a.page_size or bench.get("page_size",500)
api=FakeAPI(total_records=n,page_size=size,payload_bytes=bench.get("record_payload_bytes",256))
tracemalloc.start(); count=0
for msg in Connector(api).iter_sync():
    if msg["type"]=="RECORD": count+=1
_,peak=tracemalloc.get_traced_memory(); tracemalloc.stop()
print(json.dumps({"records_requested":n,"records_emitted":count,"api_calls":api.calls,"tracemalloc_peak_bytes":peak},indent=2))
