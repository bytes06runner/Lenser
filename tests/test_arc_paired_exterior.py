import numpy as np

from scripts import s3_arc_paired_exterior as A


def test_hidden_mate_blinding_and_transfer():
    rng = np.random.default_rng(38)
    y,z = rng.normal(size=(2,13))
    t = rng.normal(size=(13,4))
    s,l = rng.normal(size=(2,5,6))
    e,h = np.arange(13)<6,np.arange(13)>7
    c = np.diag(np.arange(1.,6.))
    def predict(first,other):
        return A.observed(first,other,e,h,s+l,s,c,t)
    obs,weights,w = predict(y,z)
    blinded = z.copy()
    blinded[~e] = np.nan
    alt = predict(y,blinded)[0]
    shifted = predict(y+t[:,0],z+t[:,0])[0]
    for k in A.ARMS:
        np.testing.assert_array_equal(alt[k],obs[k])
        np.testing.assert_allclose(shifted[k]-obs[k],w.T@(t[h,0]-(s+l)@t[e,0]))
        np.testing.assert_allclose(weights[k].shape,(6,4))
    np.testing.assert_allclose(obs['source']+obs['lens'],obs['joint']+obs['base'])


def test_gain_requires_preserving_each_radius_win_and_every_control():
    from scripts import s3_arc_paired_exterior_report as R
    r = dict(near=True,j=0,base=dict(inside=True,control=1.,winners=[1]),
             source=dict(inside=True,control=.5,winners=[0]))
    other = dict(r,near=False)
    assert R.screen([r,other],'source')[-1]
    other['source'] = dict(other['source'],control=1.5)
    assert not R.screen([r,other],'source')[-1]
    r['source']['inside'] = False
    assert not R.screen([r],'source')[-1]


def test_scene_and_anchor_are_distinct_join_keys():
    from scripts import s3_arc_paired_exterior_report as R
    for stream in (0,1):
        for scene in (0,1):
            task = (None,{'galaxy':11},scene,stream)
            job = (((task,29,None),None),None)
            assert R.archive_key(job)==(11,29,stream,scene)
