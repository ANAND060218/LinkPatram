from engine import enrich,rank
def test_headers_reset_at_boundary():
    p=[dict(doc="a",page=1,text="x",headers=["Year","Value"],columns=2,section="A",unit="INR"),
       dict(doc="a",page=2,text="y",continued=True,columns=2,section="A",unit="INR"),
       dict(doc="b",page=1,text="z",continued=True,columns=2,section="A",unit="INR")]
    a=enrich(p)
    assert "Inherited" in a[1]["enriched"]
    assert a[1]["links"]==[["a",1]]
    assert not a[2]["links"]
def test_conflicting_units_reject_inheritance():
    p=[dict(doc="a",page=1,text="x",headers=["Year","Value"],columns=2,section="A",unit="INR"),
       dict(doc="a",page=2,text="y",continued=True,columns=2,section="A",unit="USD")]
    assert not enrich(p)[1]["links"]
def test_expansion_keeps_budget():
    p=enrich([dict(doc="a",page=1,text="eligibility eligibility see Annexure II"),
              dict(doc="a",page=2,text="Annexure II\nceiling"),
              dict(doc="a",page=3,text="eligibility"),
              dict(doc="a",page=4,text="unrelated")])
    assert len(rank(p,"eligibility",2))==2
