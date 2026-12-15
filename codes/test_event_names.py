"""Earthquake names in titles: the established name, never the distance to the nearest town."""

from bp_params import event_place, plain_place


def test_usgs_name_first():
    assert event_place("2005-03-28T16:09:36", "Singkil, Indonesia") == "Nias–Simeulue, Indonesia"


def test_established_name_and_restored_letters():
    assert event_place("2010-01-12T21:53:10", "Léogâne, Haiti") == "Haiti"
    assert event_place("2003-05-26T09:24:33", "27 km SSW of ?funato, Japan") == "Ōfunato, Japan"


def test_place_without_distance():
    assert plain_place("27 km SSW of Iquique, Chile") == "Iquique, Chile"
    assert plain_place("2009 Samoa Earthquake") == "Samoa"
    assert plain_place("120 km SE of southeast of the Loyalty Islands") == "Southeast of the Loyalty Islands"
    assert event_place("2099-01-01T00:00:00", "12 km NE of Somewhere, Peru") == "Somewhere, Peru"
