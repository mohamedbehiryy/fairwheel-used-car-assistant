"""Limits of the deal label (good deal / fair / overpriced).

They are used by code_06_create_label.py, code_08_fake_data.py and the app, so
they are kept in one place: the app must judge an offer with exactly the same
limits the labels were made with.
"""
# A car at least 10 % cheaper than similar cars counts as a good deal,
# at least 10 % more expensive as overpriced. In between is fair.
GOOD_DEAL_MAX_RATIO = 0.90
OVERPRICED_MIN_RATIO = 1.10
