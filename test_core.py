from linkpatram import graph
def test_explicit_reference():
    p=[dict(doc="a",page=1,text="See Annexure II"),dict(doc="a",page=4,text="Annexure II\nConditions")]
    assert graph(p)[("a",1)]=={("a",4)}
def test_ambiguous_anchor():
    p=[dict(doc="a",page=1,text="See Annexure II"),dict(doc="a",page=4,text="Annexure II"),dict(doc="a",page=5,text="Annexure II")]
    assert graph(p)=={}
