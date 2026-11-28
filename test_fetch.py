from fetch import score_pay, score_clearance

def test_score_pay_high_salary():
    # Arrange: a made-up job paying $130,000 a year
    record = {"pay_max": 120000, "pay_interval": "PA"}
    # Act: score it
    score = score_pay(record)
    # Assert: check the points
    assert score == 10

def test_score_no_pay():
    #Arrange: if job has no pay
    record = {"pay_max": None, "pay_interval": None}
    # Act: score it
    score = score_pay(record)
    #Assert: check the points
    assert score == 5

def test_score_clearance_top_secret():
    #Arrang: if job has clearance: value -> top secrect
    record = {"clearance": "top secret"}
    #Act score it
    score, match = score_clearance(record)
    #Assert: check the points and match
    assert score == 10
    assert match == "top secret"

def test_score_no_clearance():
    #Arrange: if job has no clearance: value -> None
    record = {"clearance": None}
    #Act score and match it
    score, match = score_clearance(record)
    #Assert: check points scored for no clearance -> 3, and reasoning -> match
    assert score == 3
    assert match == "not listed"

def test_score_clearance_no_match():# if clearance level !> best_score = 0 && clearance level is None
    #Arrange: if job has no clearance: value -> unknown 
    record = {"clearance": "unknown"}
    #Act score and match it
    score, match = score_clearance(record)
    #Assert: score is 0 and match is None
    assert score == 0
    assert match is None