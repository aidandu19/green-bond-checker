from checker.spend import score, as_of_date, POINTS


def base(**kw):
    r = {"as_of": "2025-12-31", "categories": [{"name": "Wind", "amount": 10, "pct": 100}], "unallocated": 0,
         "refinancing_pct": 20, "impact": [{"metric": "MW", "value": 1, "unit": "MW"}],
         "assurance": {"provider": "KPMG", "scope": "allocation"}, "tags": []}
    r.update(kw)
    return r


def test_full_marks():
    assert score(base())["total"] == sum(w for _, w, _ in POINTS) == 100


def test_missing_report_scores_zero_and_flags_red():
    s = score({"missing": True})
    assert s["total"] == 0 and s["flags"][0][0] == "missing_report"


def test_pool_loses_project_points():
    assert score(base(tags=["portfolio_pool"]))["total"] == 85


def test_heavy_refinancing_flagged():
    assert any(f == "refinancing_heavy" for f, _ in score(base(refinancing_pct=60))["flags"])


def test_unknown_amount_loses_amount_points():
    r = base(categories=[{"name": "Grid", "amount": None}])
    assert score(r)["earned"]["amounts"] == 0


def test_stale_report():
    s = score(base(as_of="2020-05"))
    assert s["earned"]["fresh"] == 0 and any(f == "stale" for f, _ in s["flags"])


def test_assurance_needs_allocation_scope():
    assert score(base(assurance={"provider": "X", "scope": "impact"}))["earned"]["assurance"] == 0


def test_dates():
    assert as_of_date("2024-03").year == 2024 and as_of_date("FY 2024-25").year == 2024
