import os
import requests
import json
import sqlite3
from dotenv import load_dotenv
from datetime import date

date.today().isoformat()

load_dotenv()

DATA_DIR = os.environ.get("DATA_DIR", ".")

#dicts to loop through in score_location(record) and score_keywords(record):
LOCATION_POINTS = {#locations and their scores
    "austin, texas": 10,
    "remote": 8,
    "new mexico": 5,
    "location negotiable": 3,
}

KEYWORD_POINTS = {#title of jobs and their score 
    "devsecops": 10,#top job search
    "devops": 9,
    "cloud": 8,
    "software": 8,
    "site reliability": 8,
    "cybersecurity": 7,
    "automation": 7,
    "infrastructure": 7,
    "platform": 7,
}

CLEARANCE_POINTS = {#values USA_JOBS lists their clearance level and my personal score for each
    "top secret": 10,
    "q-clearance": 10,
    "secret": 8,
    "sensitive compartmented information": 8,#sci higher on the same ladder. extra access on top of TS
    "confidential": 5,
    "not required": 3,
    "other": 3,
}

def fetch_jobs():
    # 1. Read the key and email from environment variables
    api_key = os.environ["USAJOBS_KEY"]
    email = os.environ["USAJOBS_EMAIL"]

    # 2. Headers: the same three you used with curl
    headers = {
        "Host": "data.usajobs.gov",
        "User-Agent": email,
        "Authorization-Key": api_key,
    }

    # 3. Search filters: the same as your URL, but as a dict
    params = {
        "JobCategoryCode": 2210,
        "LocationName": "Austin, Texas",
    }

    response = requests.get("https://data.usajobs.gov/api/search", headers=headers, params=params)

    # 5. Turn the reply into a Python dict
    data = response.json()
    job_list = data["SearchResult"]["SearchResultItems"]

    # 6. Print how many jobs came back
    print("total jobs listed: " , data["SearchResult"]["SearchResultCount"])
    

    return job_list

    
def to_record(job): #create fucntion to return record of jobs

    job_details = job["MatchedObjectDescriptor"]#top branch of api

    pay = job_details["PositionRemuneration"]# declare the list with pay variable
    clearance = job_details["UserArea"]["Details"].get("SecurityClearance")#security clearance is tucked a few levels deeper than any other variable so far .get() catches missing keys.

    if pay:#dont need len(pay) since if pay is same as len() > 0
        pay_min = int(float(pay[0]["MinimumRange"]))#one brance below
        pay_max = int(float(pay[0]["MaximumRange"]))
        pay_interval = pay[0]["RateIntervalCode"]
    else: 
        pay_min = None
        pay_max = None
        pay_interval = None

    cities = []
    for location in job_details["PositionLocation"]:
        cities.append(location["LocationName"])

    record = {#variables to return. 
        "job_id": job_details["PositionID"],
        "title": job_details["PositionTitle"],
        "org": job_details["OrganizationName"],
        "location": job_details["PositionLocationDisplay"],
        "clearance": clearance,
        "cities": cities,
        "pay_min": pay_min,
        "pay_max": pay_max,
        "pay_interval": pay_interval,
        "link": job_details["ApplyURI"][0], 
        "closing_date": job_details["PositionEndDate"]
    }

    return record

def score_pay(record):#score system for max pay -> record is the parameter. Same naming convention used in to_record
    pay_max = record["pay_max"]#varaible for max pay
    pay_interval = record["pay_interval"]#variable for hourly pay

    if pay_max is None:#is there any pay associated with job
        return 5
    if pay_interval == "PH":
        pay_max = pay_max * 2080
    if pay_max >= 120000:
        return 10
    if pay_max >= 100000:
        return 6
    else:
        return 0

def score_location(record):
    cities = record["cities"]
    location = record["location"]
    best_score = 0#start at 0 so if nothing matches it returns 0
    best_match = None

    for text in cities + [location]:#loop through both cities and locations in records
        text_lower = text.lower()#convert everything to lowercase
        for place, points in LOCATION_POINTS.items():#loop through each: ("austin, texas", 10), ... Key: Value in LOCATION_POINTS
            if place in text_lower and points > best_score:
                best_score = points
                best_match = text
        
    return best_score, best_match#return best score and city 
    
def score_keywords(record):# function to score keywords
    title = record["title"].lower()#convert to lowercase
    best_score = 0
    best_match = None
    
    for keyword, points in KEYWORD_POINTS.items():#loop throug to find the match in job title and its score form KEYWORD_POINTS
        if keyword in title and points > best_score:#conditions to match title and score
            best_score = points
            best_match = keyword
                
    return best_score, best_match

def score_clearance(record):#same function as other score defs this scores the clearance level using CLEARANCE_POINTS
    if record["clearance"] is None:#check if None is listed in the SecurityClearance
            return 3, "not listed"#return no clearance score and reason why
    
    clearance_level = record["clearance"].lower()#if there is a value create a variable
    best_score = 0
    best_match = None
    
    for level, points in CLEARANCE_POINTS.items():
        if level in clearance_level and points > best_score:
            best_score = points
            best_match = level

    return best_score, best_match

def jobs_in_city(jobs: list, city: str) -> list:# jobs will store ranked jobs -> city="ANY CITY OF MY CHOOSING"
    matches = []# empty list to store the city you want. 
    for job in jobs: #loop through jobs/ranked jobs
        for location in job["location_name"]:# loop through locations_names -> API key for city names
            if city in location: 
                matches.append(job)# Add cities into []
                break
    return matches


def save_results(ranked):#save resultst to json file
    os.makedirs(f"{DATA_DIR}/results", exist_ok=True)# create dir results

    file_name = f"{DATA_DIR}/results/usajobs-{date.today().isoformat()}.json"#create the file name. USAJOBS

    with open(file_name, "w", encoding="utf-8") as f: #"Open this file for writing, call it f, and close it automatically when I'm done."
        json.dump(ranked, f, indent=2)#format for json file to be displayed

    print(f"total jobs saved: {len(ranked)} \nsaved to: {file_name}\n")

def init_db():#Create the table only the first time. Only creates the columns with what is inside fo execute
    conn = sqlite3.connect(f"{DATA_DIR}/jobs.db")# opens the database file, and creates it if it doesn't exist.
    #runs whatever SQL you give it, so what it does depends on the SQL - execute is the messanger
    conn.execute("""
        CREATE TABLE IF NOT EXISTS jobs(
            link TEXT PRIMARY KEY,
            title TEXT,
            total INTEGER,
            pay_min INTEGER,
            pay_max INTEGER,
            first_seen TEXT
        )
    """)
    conn.commit()# make the changes permanent otherwise rows wouldnt be saved
    return conn

def save_to_db(conn, jobs):# fills in the rows. 
    for job in jobs:
        conn.execute("""
            INSERT OR IGNORE INTO jobs(
                link,
                title,
                total,
                pay_min,
                pay_max,
                first_seen)
            VALUES(?,?,?,?,?,?)
        """, (job["link"], job["title"], job["total"], job["pay_min"], job["pay_max"], date.today().isoformat()))
    conn.commit()

def new_jobs_today(conn) -> list: # Reads from the db for only the date its run. 
    today = date.today().isoformat()# only returns rows whos first_seen matches the date of the run. 
    result = conn.execute("""
        SELECT title, total, pay_max, pay_min, link
        FROM jobs
        WHERE first_seen = ?
        ORDER BY total DESC
        """,(today,))
    
    return result.fetchall()

def main():

    results = []#empty list for variables I want displayed. 
    conn = init_db()
    job_list = fetch_jobs()#

    for job in job_list:#
        record = to_record(job)#list of all the jobs and the vairiables I chose from the api
        pay_score = score_pay(record)#score fucntion for jobs pay
        loc_score, loc_match = score_location(record)#location match and score determind from LOCATION_POINTS
        kw_score, kw_match = score_keywords(record)#keywords of the job title and score determind by KEYWORD_POINTS
        cl_score, cl_level = score_clearance(record)#clearance level and score determind by CLEARANVE_POINTS
        total = pay_score + loc_score + kw_score + cl_score#sum of all the scores

        results.append({#variables I want displayed 
            "title": record["title"],
            "total": total,
            "pay": pay_score,
            "location": loc_score,
            "location_match": loc_match,
            "keyword": kw_score,
            "keyword_match": kw_match,
            "link": record["link"],
            "clearance": cl_score,
            "clearance_level": cl_level,
            "pay_max": record["pay_max"],
            "pay_min": record["pay_min"],
            "location_name": record["cities"],
            
        })

    ranked = sorted(results, key=lambda job: job["total"], reverse=True)#lambda one time helper like the key=key=lambda job: job["total"]. Small function instead of writine def get_total(job)
    save_results(ranked[:5])#save ranked jobs to results dir 
    austin_jobs = jobs_in_city(jobs=ranked, city="Austin")
    save_to_db(conn, ranked)

    new_jobs = new_jobs_today(conn)
    print(f"todays new jobs {date.today().isoformat()}:", len(new_jobs))# prints: todays new jobs 2026-12-23: 9
    for row in new_jobs: #loop through the new jobs
        print("title:", row[0], "total:", row[1], "pay range:", row[3],"-", row[2], "link:", row[4])# row[] prints the results of the table -> row[0] = title
        

    print("\nAustin matching jobs", len(austin_jobs), "\n")
    for job in ranked[:5]:#return only 5 of the top jobs
        print("total score for job:",job["total"], " ", job["title"])
        #fstring for print values
        print(f"    keyword: {job['keyword']} ({job['keyword_match'] or 'none'}) | Pay: {job['pay']} (${job['pay_min'] or 'none'} - ${job['pay_max'] or 'none'}) | Location: {job['location']} ({job['location_match'] or 'none'}) | Clearance: {job['clearance']} ({job['clearance_level'] or 'none'})")#Clean print want to display PAY_VARiABLES better and 'or "none for a cleanerway to display empty"'
        print("   ", job["link"], "\n")#Display job link

if __name__ == "__main__":
    main() 
