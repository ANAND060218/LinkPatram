import pytest
from workflow import decode,read_page
class Reader:
    def __init__(self,outputs):self.outputs=iter(outputs);self.calls=0
    def read(self,*args):self.calls+=1;return next(self.outputs)
@pytest.mark.parametrize("raw",["null","[]",'"text"',"","42"])
def test_reject_nonobjects(raw):
    with pytest.raises(ValueError):decode(raw)
def test_fenced():
    assert decode('```json\n{"text":"visible"}\n```')=={"text":"visible"}
def test_null_recovers():
    r=Reader(["null",'{"text":"Visible page content"}'])
    assert read_page(r,None)["text"]=="Visible page content"
    assert r.calls==2
def test_fallback_does_not_invent_structure():
    r=Reader(["null","{}", "# Visible heading\nPage body"])
    p=read_page(r,None)
    assert p["format"]=="markdown_fallback" and p["headers"]==[] and not p["continued"]
def test_all_failures_remain_failures():
    r=Reader(["null","[]","NOT_FOUND"])
    with pytest.raises(ValueError) as e:read_page(r,None)
    assert len(e.value.attempts)==3
