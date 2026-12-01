from helpers.graph import min_dist


def test_min_dist_picks_the_last_closest_vertex():
    dist = {0: 5, 1: 2, 2: 7, 3: 2}
    assert min_dist([0, 1, 2, 3], dist, 10**9) == 3
