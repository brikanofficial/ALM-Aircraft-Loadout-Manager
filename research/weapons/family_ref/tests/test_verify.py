from famref.families import NO_PAGE_FAMILIES, book_of
from famref.model import MasterRow


def mk(name, tab="Other", **kw):
    base = dict(tab=tab, row=2, guidance=None, country="United States", name=name, native=None,
                nato=None, nickname=None, store="s", source=None, first_test=None, ioc=None,
                foc=None, date_sources=None, date_basis=None, notes=None, game_dates=None)
    base.update(kw)
    return MasterRow(**base)


def test_placeholders_get_no_page():
    assert book_of(mk("Pilot")) is None
    assert book_of(mk(None, store="dummy", country="Generic")) is None
    assert book_of(mk(None, store="usaf_pilot_potus")) is None
    assert book_of(mk("President of US escape pod")) is None
    assert book_of(mk("LAU-117")) == "Other"
    assert book_of(mk(None, store="usmc_quad_tow")) == "Other"
    assert "damage" in NO_PAGE_FAMILIES
