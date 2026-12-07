from singer_connector.api import FakeAPI
from singer_connector.connector import Connector
def test_records_and_state():
    m=Connector(FakeAPI(7,3)).sync()
    assert sum(x["type"]=="RECORD" for x in m)==7
    assert m[-1]["type"]=="STATE"
