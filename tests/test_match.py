from datetime import date

from bridge.match import Index, norm
from sim.population import Case, Person, AppUser


def idx():
    cases = [
        Case("1", [Person("MARIA", "GARCIA LOPEZ", date(1980, 3, 9), True)], "85001", "1111"),
        Case("2", [Person("ROBERT", "SMITH", date(1970, 5, 5), False)], "85701", "2222", old_card="2020"),
        Case("3", [Person("MARIA", "GARCIA", date(1980, 3, 9), True)], "85003", "3333"),
    ]
    return Index(cases, {"ROBERT": {"BOB", "ROB"}})


def u(first, last, dob, card="0", zip_="85001"):
    return AppUser("x", "head", first, last, dob, zip_, card)


def test_norm():
    assert norm("Peña-Núñez") == "PENANUNEZ"


def test_two_surnames_typed_as_one_is_ambiguous_when_twin_record_exists():
    # 'Maria Garcia' born 1980-03-09 fits case 1 (Garcia Lopez) and case 3 (Garcia): never guess
    assert idx().name_dob_normalized(u("Maria", "Garcia", date(1980, 3, 9)))[0] == "ambiguous"


def test_nickname():
    assert idx().name_dob_normalized(u("Bob", "Smith", date(1970, 5, 5))) == ("link", "2")


def test_replaced_card_falls_back_to_code():
    i = idx()
    assert i.card_dob(u("Bob", "Smith", date(1970, 5, 5), card="2020"))[0] == "none"
    assert i.chain(u("Bob", "Smith", date(1970, 5, 5), card="2020")) == ("step_up", "2")


def test_card_and_dob_links_directly():
    assert idx().chain(u("M", "X", date(1980, 3, 9), card="1111")) == ("link", "1")


def test_attacks():
    i = idx()
    assert i.opens_case("name_dob_exact", "knows_name_and_birthday")
    assert i.opens_case("card_only", "has_skimmed_card_number")
    assert not i.opens_case("chain", "knows_name_and_birthday")
    assert not i.opens_case("chain", "has_skimmed_card_number")
