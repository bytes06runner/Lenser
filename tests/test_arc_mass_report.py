import numpy as np
import pytest
from scripts.s3_arc_mass_report import verify_profile


def test_mass_angular_scaling_checks_truncation_and_bending():
    profile = dict(Rs=.12,r_trunc=.25,alpha_Rs=.08)
    smaller = dict(Rs=.06,r_trunc=.125,alpha_Rs=.02)
    verify_profile(profile,smaller,1./8)
    for key in smaller:
        invalid = dict(smaller)
        invalid[key]*=.9
        with pytest.raises(AssertionError):
            verify_profile(profile,invalid,1./8)
    with pytest.raises(ValueError):
        verify_profile(profile,profile,1.)
