"""Tiny synthetic metadata only. No public archive requests or galaxy data."""
import pytest
from scripts import s3_frame as S, s3_frame_tap as T


def test_distinct_edges_and_components():
    assert S.graph({"a":["x","y"],"b":["y"],"c":["z"]}) == dict(
        cubes=3, exposures=3, edges=4, matching=3, blocks=2)
    # Even the smaller side can overstate capacity when two cubes
    # compete for a single exposure.
    g = S.graph({"a":["x"],"b":["x"],"c":["x","y","z"]})
    assert (g["matching"], g["blocks"]) == (2,1)
    assert S.graph({})["matching"] == 0
    with pytest.raises(ValueError):
        S.graph({"x":["a","a"]})


def test_request_and_cache(tmp_path, monkeypatch):
    monkeypatch.setattr(S, "RAW", tmp_path)
    cfg = S.yaml.safe_load(S.CONFIG.read_text())
    s,k,q = next(S.queries(cfg))
    monkeypatch.setattr(T,"request",lambda req,cap:b"nrows\n7\n")
    assert T.part(cfg,s,k,q,True)[0] == 7
    with pytest.raises(ValueError):
        T.part(cfg,s,k,q+" ")
    (tmp_path/"hst_count.csv").write_bytes(b"nrows\n8\n")
    with pytest.raises(ValueError):
        T.part(cfg,s,k,q)
    for bad in (b"wrong\n2\n",b"nrows\n1",b"nrows\n1\n2\n"):
        with pytest.raises(ValueError):
            T.parsed(bad,k,s,cfg)


def test_projected_polygon_intersection():
    pytest.importorskip("shapely",minversion="2.1")
    def p(s):
        return S.polygon("polygon "+s,1.0)
    a = p("359.9 0 0.1 0 0.1 0.1 359.9 0.1")
    inside = p("0 .02 .02 .02 .02 .05 0 .05")
    cross = p("0.01 -0.1 .02 -0.1 .02 0.2 .01 0.2")
    touch = p("359.9 0 359.9 -0.1 0.1 -0.1 0.1 0")
    far = p("10 0 10.1 0 10.1 0.1")
    links,_ = S.intersect({"inside":inside, "touch":touch, "cross":cross, "far":far},
                          {"m":a},1.e-8)
    assert links == {"m":["cross","inside"]}
    with pytest.raises(ValueError):
        p("0 0 0.1 0.1 0 0.1 0.1 0")
    with pytest.raises(ValueError):
        S.polygon("POINT J2000 100 20", 1)
    pole = p("0 89.9 90 89.9 180 89.9 270 89.9")
    assert S.intersect({"h":pole},{"m":pole},1.e-8)[0] == {"m":["h"]}


def test_exclusions_and_shared_product():
    pytest.importorskip("shapely",minversion="2.1")
    c = S.yaml.safe_load(S.CONFIG.read_text())
    masks = [("prior", S.cKDTree(S.xyz([[0,0]])), .001)]
    p = dict(dp_id="m",s_pixel_scale="0.2",obs_release_date="2020-05-01T12:00:00Z",
             t_exptime="1",s_region="POLYGON J2000 359.999 0 0.001 0 0 .001")
    rows = [p,p,dict(p,dp_id="u",s_region="UNION J2000 (...)"),
            dict(p,dp_id="s",s_pixel_scale="0.0253"),dict(p,dp_id="x",t_exptime="0")]
    a,d = S.select(rows, "muse",c,masks,set())
    assert not a and d["rejected"] == {"prior":1,"exact_duplicate":1,"unverified_sampling":1,
                                        "exposure_time":1,"unsupported_polygon":1}
    with pytest.raises(ValueError,match="conflicting"):
        S.select([p,dict(p,t_exptime="2")],"muse",c,[],set())
    with pytest.raises(ValueError,match="cutoff"):
        S.reason(dict(p,obs_release_date=c["released_before"]),"muse",c,set())
    assert S.reason(dict(observationID="j1234567q",productID="j1234567q-CALIBRATED"),
                    "hst",c,{"j1234567q"}) == "retired_id"


def test_small_graph_certificate_exhaustive():
    from itertools import product
    from scripts.s3_frame_report import certificate, groups
    for mask in range(1 << 9):
        e = {i:[j for j in range(3) if mask & (1 << (3*i+j))] for i in range(3)}
        e = {i:v for i,v in e.items() if v}
        brute = max(len(set(p)-{None}) for p in product(*([None]+v for v in e.values())))
        n,a,b = certificate(e)
        saved = S.graph(e)
        assert brute == n == a+b == saved["matching"]
        assert groups(e) == saved["blocks"]


def test_lineage_bridges_and_namespace():
    from scripts.s3_frame_links import tokens, sensitivity
    edges = {"a":["7"],"b":["x"],"c":["y"],"d":["z"]}
    rows = [dict(dp_id=m,obs_id=o) for m,o in zip(edges,["1","1, 2","2","7"])]
    links = tokens(rows, edges)
    assert sensitivity(edges, links) == dict(original=4, obs_ids=3, crossing=2,
                                            touched=3, linked=2, multiple=1)
    for bad in (rows[:-1], rows+[dict(dp_id="a",obs_id="3")],
                [dict(dp_id="a",obs_id="1,")] + rows[1:]):
        with pytest.raises(ValueError):
            tokens(bad,edges)
