import numpy as np
from scripts.s3_arc_oracle_grid import score


def test_true_position_unique_signal_win_but_noise_flips():
    signal = np.array([1.,0.])
    templates = np.column_stack([[0.,1.],[1.,1.],signal])
    out = score(np.column_stack([signal*0,signal,[0.,2.]]),templates)
    ideal = np.array(out['terms'][1])-.5*np.array(out['energy'])
    assert ideal.argmax()==2 and ideal[-1]==.5*out['power']
    assert (ideal+out['terms'][2]).argmax()==1


def test_center_never_in_candidate_set():
    from scripts.s3_arc_oracle_grid_report import summarize
    q = summarize(dict(terms=[[0.,0.,0.],[1.,2.,3.],[0.,0.,0.]],energy=[1.,1.,1.]),
                  np.array([.2,.1]))
    assert q['win'].all() and (q['gap']==1).all()
    assert (q['indices']==1).all()
