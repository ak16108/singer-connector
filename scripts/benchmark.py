import argparse,tracemalloc
from singer_connector.api import FakeAPI
from singer_connector.connector import Connector
p=argparse.ArgumentParser(); p.add_argument("--records",type=int,default=100000); args=p.parse_args()
api=FakeAPI(total_records=args.records); tracemalloc.start()
msgs=Connector(api).sync(); _,peak=tracemalloc.get_traced_memory()
print({"records":args.records,"messages":len(msgs),"api_calls":api.calls,"peak_alloc_bytes":peak})
