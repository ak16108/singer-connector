import pytest
from singer_connector.api import FakeAPI
from singer_connector.client import APIClient,APIError
from singer_connector.connector import Connector
def test_page_stream_and_state():
    msgs=list(Connector(FakeAPI(7,3)).iter_sync())
    assert sum(m["type"]=="RECORD" for m in msgs)==7
    assert sum(m["type"]=="STATE" for m in msgs)==3
    assert msgs[-1]["value"]["offset"]==7
def test_429_retry_after():
    delays=[]; api=FakeAPI(1,failures=[(429,{"Retry-After":"0.01"})])
    client=APIClient(api,sleep=delays.append,random_fn=lambda:0)
    assert client.fetch_page(0)["records"][0]["id"]==0
    assert delays==[0.01]
def test_5xx_retry():
    api=FakeAPI(1,failures=[(503,{}),(502,{})])
    c=APIClient(api,sleep=lambda _:None,random_fn=lambda:0)
    assert c.fetch_page(0)["records"][0]["id"]==0 and api.calls==3
def test_400_not_retried():
    api=FakeAPI(1,failures=[(400,{})]); c=APIClient(api,sleep=lambda _:None)
    with pytest.raises(APIError,match="Non-retryable"): c.fetch_page(0)
    assert api.calls==1
def test_retry_limit():
    api=FakeAPI(1,failures=[(503,{})]*5); c=APIClient(api,max_retries=2,sleep=lambda _:None)
    with pytest.raises(APIError,match="Retry limit"): c.fetch_page(0)
    assert api.calls==3
