from fetch import score_pay, score_clearance, score_location, score_keywords, jobs_in_city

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

def test_score_location_austin():
    #Arrange : if job has austin listed in its locaiton
    record = {# cities as a list holding one city hence the [], and locations as a single txt value.
        "cities": ["Austin, Texas"],
        "location": "Austin, Texas",
    }
    # Act: score and match for austin
    score, match = score_location(record)
    # Assert score and match. Must match spelling form USAJOBS
    assert score == 10
    assert match == "Austin, Texas"

def test_locations_multiple_cities():#test exactly what we name the fucntion
    record = {#cities as a list holding multiple cities hence the [], and locations as a single txt value "multiple loca".
        "cities":["Location Negotiable", "New Mexico", "Remote", "Austin, Texas",],# hit different entry points. The more the better
        "location": "Multiple Locations" # single text value testing exactly as the fucntion is named multiple locations
    }

    score, match = score_location(record)
    # Assert is only looking at the fucntion score_location results. Testing score to 8 and match to remote will not work becauase score_location only returns best match and score
    assert score == 10
    assert match == "Austin, Texas"

def test_score_keywords_devsecops():
    #Arrange: test function score_keywords: if job has title: value -> DevSecOps and score = 10
    record = {"title": "Senior DevSecOps Engineer"}
    #Act: call it and unpack. Score and match values from function score_keywords()
    score, match = score_keywords(record)
    #Assert: check the points and match
    assert score == 10
    assert match == "devsecops"

def test_score_keywords_no_match():
    #Arrange: test no keywords/score exist in score_keywords()
    record = {"title": "Administrative Assistant"}
    #Act: call it and unpack. Testing no matching values
    score, match = score_keywords(record)
    #Assert: 
    assert score == 0
    assert match is None

def test_jobs_in_city():
    #Arrange
    jobs = [{"title": "DevSecOps Engineer", "location_name": ["Denver, Colorado", "Austin, Texas"]},#Job A list Autin so it should return and test pass
    {"title": "Software Developer", "location_name": ["Miami, Florida", "Santa Fe, New Mexico"]}] # doesnt list austin so it should be left out. 
    #act
    austin_jobs = jobs_in_city(jobs=jobs, city="Austin, Texas")#jobs=jobs hands your fake job list to the function as its input; city= is the target location. 
    #Assert
    assert len(austin_jobs) == 1#len counts how many items are inside of something. 1 because one of the 2 fake jobs lists Austin. 
    assert austin_jobs[0]["title"] == "DevSecOps Engineer"# first item in index with target title
    


