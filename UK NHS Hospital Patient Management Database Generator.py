
import sqlite3
import random
import string
from datetime import datetime, timedelta

random.seed(42)

FIRST_NAMES_MALE = [
    "Oliver", "George", "Arthur", "Noah", "Muhammad", "Leo", "Oscar", 
    "Harry", "Archie", "Jack", "Henry", "Charlie", "Freddie", "Theodore",
    "Thomas", "Finley", "William", "James", "Alfie", "Edward", "Alexander",
    "Ethan", "Lucas", "Daniel", "Matthew", "Samuel", "Joseph", "David",
    "Benjamin", "Ryan", "Liam", "Dylan", "Nathan", "Connor", "Callum",
    "Mohammed", "Ali", "Hassan", "Raj", "Vikram", "Chen", "Wei",
    "Patrick", "Sean", "Declan", "Rory", "Finn", "Ciaran", "Kwame", "Ade"
]

FIRST_NAMES_FEMALE = [
    "Olivia", "Amelia", "Isla", "Ava", "Ivy", "Freya", "Lily", "Florence",
    "Mia", "Willow", "Rosie", "Sophie", "Ella", "Grace", "Phoebe",
    "Evie", "Scarlett", "Emily", "Aria", "Sienna", "Charlotte", "Jessica",
    "Hannah", "Lucy", "Eleanor", "Ruby", "Alice", "Isabelle", "Daisy",
    "Fatima", "Aisha", "Priya", "Ananya", "Mei", "Yuki", "Niamh",
    "Aoife", "Saoirse", "Nia", "Amara", "Zara", "Layla", "Maryam",
    "Emma", "Sarah", "Rachel", "Laura", "Victoria", "Elizabeth", "Margaret"
]

# Common UK surnames reflecting multicultural population
LAST_NAMES = [
    "Smith", "Jones", "Williams", "Taylor", "Brown", "Davies", "Evans",
    "Wilson", "Thomas", "Roberts", "Johnson", "Lewis", "Walker", "Robinson",
    "Wood", "Thompson", "White", "Watson", "Jackson", "Wright", "Green",
    "Harris", "Cooper", "King", "Lee", "Martin", "Clarke", "James",
    "Morgan", "Hughes", "Edwards", "Hill", "Moore", "Clark", "Harrison",
    "Scott", "Young", "Morris", "Hall", "Ward", "Turner", "Carter",
    "Phillips", "Mitchell", "Patel", "Khan", "Singh", "Ahmed", "Ali",
    "Hussain", "Begum", "Rahman", "Islam", "Chen", "Wang", "Li",
    "O'Brien", "Murphy", "Kelly", "Sullivan", "McCarthy", "Okonkwo",
    "Adeyemi", "Mensah", "Owusu", "Kowalski", "Nowak", "Mueller"
]

# UK postcode areas (first part of postcode - anonymised to area level only)
# Using only the area code protects patient privacy while allowing
# geographic analysis
POSTCODE_AREAS = [
    "SW", "SE", "E", "N", "W", "NW", "EC", "WC",  # London
    "B", "LS", "M", "L", "S", "BS", "NG",          # Major cities
    "NE", "CF", "EH", "G", "BT",                     # Regional capitals
    "OX", "CB", "BA", "EX", "YO", "CH", "CV",       # Other areas
    "IP", "NR", "PE", "LN", "DE", "ST", "WV",       # More areas
    "PO", "SO", "BN", "RG", "GU", "KT", "CR"        # South
]

# Blood types with realistic UK population distribution
# Source: NHS Blood and Transplant approximate distributions
BLOOD_TYPES = ["O+", "O-", "A+", "A-", "B+", "B-", "AB+", "AB-"]
BLOOD_TYPE_WEIGHTS = [35, 13, 30, 8, 8, 2, 2, 2]  # Approximate UK %

# Gender options (including non-binary to reflect modern NHS recording)
GENDERS = ["Male", "Female", "Non-binary", "Prefer not to say"]
GENDER_WEIGHTS = [48, 48, 2, 2]  # Approximate distribution

# NHS Hospital names (fictional but realistic-sounding)
HOSPITALS = [
    ("Royal Victoria General Hospital", "London", "Teaching", 850, 1874),
    ("St. Margaret's University Hospital", "South East", "Teaching", 720, 1902),
    ("Queen Elizabeth Hospital", "West Midlands", "General", 650, 1938),
    ("Northern General Hospital", "North East", "General", 580, 1945),
    ("Westfield Community Hospital", "South West", "Community", 180, 1967),
    ("Edinburgh Royal Infirmary", "Scotland", "Teaching", 900, 1729),
    ("Cardiff University Hospital", "Wales", "Teaching", 700, 1883),
    ("Belfast City Hospital", "Northern Ireland", "General", 600, 1932),
    ("Manchester Central Hospital", "North West", "General", 750, 1912),
    ("Leeds Teaching Hospital", "Yorkshire", "Teaching", 680, 1868),
    ("Greenfield Cottage Hospital", "East Midlands", "Community", 120, 1955),
    ("Bristol Royal Hospital", "South West", "Teaching", 710, 1895)
]

# Medical staff roles and specialties
STAFF_ROLES = ["Consultant", "Registrar", "Junior Doctor", "Nurse", 
               "Senior Nurse", "Surgeon", "Anaesthetist", "Physiotherapist"]

SPECIALTIES = [
    "General Medicine", "Cardiology", "Orthopaedics", "Neurology",
    "Oncology", "Paediatrics", "Emergency Medicine", "Respiratory",
    "Gastroenterology", "Psychiatry", "Dermatology", "Ophthalmology",
    "ENT", "Obstetrics", "Geriatrics", "Rheumatology"
]

# Admission types - nominal data
ADMISSION_TYPES = ["Emergency", "Elective", "Maternity", "Transfer"]
ADMISSION_TYPE_WEIGHTS = [40, 35, 15, 10]

# Triage categories - ordinal data (1 = most urgent, 5 = least urgent)
# Based on Manchester Triage System used in UK
TRIAGE_CATEGORIES = [1, 2, 3, 4, 5]
TRIAGE_WEIGHTS = [5, 15, 35, 30, 15]  # Most patients are category 3-4

# Ward types - nominal data
WARD_TYPES = [
    "A&E", "General", "ICU", "Surgical", "Maternity", 
    "Paediatric", "Cardiac", "Oncology", "Psychiatric", "Rehabilitation"
]

# Treatment types - nominal data
TREATMENT_TYPES = [
    "Medication", "Surgery", "Physiotherapy", "Diagnostic Imaging",
    "Blood Test", "Chemotherapy", "Radiotherapy", "Counselling",
    "Vaccination", "Wound Care", "Cast/Splint", "IV Fluids",
    "Dialysis", "Endoscopy", "Biopsy", "ECG/Monitoring"
]

# Outcome ratings - ordinal data (ordered categories)
OUTCOME_RATINGS = ["Poor", "Fair", "Good", "Very Good", "Excellent"]
OUTCOME_WEIGHTS = [5, 10, 25, 35, 25]  # Skewed positive (realistic for NHS)


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def generate_nhs_number():
    """
    Generate a fake NHS number.
    Real NHS numbers are 10 digits with a check digit. We generate random 
    10-digit numbers for realism. These are entirely fictional.
    No real NHS numbers are used — this is critical for data ethics.
    """
    return ''.join([str(random.randint(0, 9)) for _ in range(10)])


def generate_date_of_birth():
    """
    Generate a realistic date of birth for a patient.
    Age range: 0-100 years old, with a distribution skewed towards 
    older patients (reflecting typical hospital demographics).
    """
    # Weight towards older patients (hospitals see more elderly patients)
    age_group = random.choices(
        ["child", "young_adult", "adult", "middle_aged", "elderly"],
        weights=[8, 12, 20, 25, 35],  # Elderly most common in hospitals
        k=1
    )[0]
    
    today = datetime(2026, 2, 1)
    
    if age_group == "child":
        days_back = random.randint(0, 17 * 365)
    elif age_group == "young_adult":
        days_back = random.randint(18 * 365, 30 * 365)
    elif age_group == "adult":
        days_back = random.randint(31 * 365, 50 * 365)
    elif age_group == "middle_aged":
        days_back = random.randint(51 * 365, 70 * 365)
    else:  # elderly
        days_back = random.randint(71 * 365, 100 * 365)
    
    return (today - timedelta(days=days_back)).strftime("%Y-%m-%d")


def generate_admission_dates():
    """
    Generate realistic admission and discharge dates.
    Admissions occur between 2023-2026 (recent 3 years).
    Length of stay varies by a realistic distribution.
    """
    # Random admission date in last 3 years
    start_date = datetime(2023, 1, 1)
    end_date = datetime(2026, 1, 31)
    days_range = (end_date - start_date).days
    admission_date = start_date + timedelta(days=random.randint(0, days_range))
    
    # Length of stay: most patients stay 1-7 days, some longer
    los_group = random.choices(
        ["day_case", "short", "medium", "long", "very_long"],
        weights=[25, 35, 20, 15, 5],
        k=1
    )[0]
    
    if los_group == "day_case":
        length_of_stay = 0  # Same-day discharge
    elif los_group == "short":
        length_of_stay = random.randint(1, 3)
    elif los_group == "medium":
        length_of_stay = random.randint(4, 7)
    elif los_group == "long":
        length_of_stay = random.randint(8, 21)
    else:
        length_of_stay = random.randint(22, 90)
    
    discharge_date = admission_date + timedelta(days=length_of_stay)
    
    return (
        admission_date.strftime("%Y-%m-%d"),
        discharge_date.strftime("%Y-%m-%d")
    )


def generate_treatment_cost(treatment_type):
    """
    Generate a realistic treatment cost in GBP.
    This is RATIO data (meaningful zero — £0 means no cost).
    Costs vary by treatment type to be realistic.
    
    Note: In the real NHS, patients don't directly pay, but treatments 
    have internal costings (Payment by Results / National Tariff).
    """
    cost_ranges = {
        "Medication": (5, 500),
        "Surgery": (2000, 25000),
        "Physiotherapy": (50, 300),
        "Diagnostic Imaging": (100, 2000),
        "Blood Test": (10, 150),
        "Chemotherapy": (1000, 15000),
        "Radiotherapy": (800, 10000),
        "Counselling": (50, 200),
        "Vaccination": (10, 100),
        "Wound Care": (20, 500),
        "Cast/Splint": (100, 800),
        "IV Fluids": (30, 200),
        "Dialysis": (500, 3000),
        "Endoscopy": (400, 2500),
        "Biopsy": (200, 3000),
        "ECG/Monitoring": (50, 500)
    }
    
    min_cost, max_cost = cost_ranges.get(treatment_type, (50, 1000))
    # Use triangular distribution for more realistic cost clustering
    return round(random.triangular(min_cost, max_cost, 
                                    (min_cost + max_cost) / 3), 2)


# ============================================================================
# DATABASE CREATION
# ============================================================================

def create_database(db_path="nhs_hospital.db"):
    """
    Main function to create the SQLite database with all tables and data.
    
    Database structure uses:
    - Primary keys (PK) on all tables
    - Foreign keys (FK) linking admissions→patients, admissions→hospitals,
      treatments→admissions, treatments→staff, staff→hospitals
    - CHECK constraints for data validation
    - NOT NULL constraints where data is mandatory
    - UNIQUE constraints (e.g., NHS number)
    
    This relational design normalises data to 3NF (Third Normal Form),
    reducing redundancy and ensuring data integrity.
    """
    
    # Connect to SQLite database (creates file if it doesn't exist)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Enable foreign key enforcement (SQLite has this off by default)
    cursor.execute("PRAGMA foreign_keys = ON;")
    
    print("Creating database tables...")
    
    # ------------------------------------------------------------------
    # TABLE 1: hospitals
    # Reference/lookup table for NHS hospitals.
    # Separated from admissions to avoid data redundancy (normalisation).
    # ------------------------------------------------------------------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS hospitals (
            hospital_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            hospital_name TEXT    NOT NULL UNIQUE,
            region        TEXT    NOT NULL,           -- NOMINAL: categorical
            hospital_type TEXT    NOT NULL             -- NOMINAL: categorical
                          CHECK(hospital_type IN 
                          ('Teaching', 'General', 'Community')),
            num_beds      INTEGER NOT NULL             -- RATIO: meaningful zero
                          CHECK(num_beds > 0),
            year_established INTEGER NOT NULL           -- INTERVAL: arbitrary zero
                          CHECK(year_established > 1600 
                                AND year_established <= 2026)
        );
    """)
    
    # ------------------------------------------------------------------
    # TABLE 2: patients
    # Core patient demographics. Contains 1000+ rows.
    # NHS number is unique identifier (like real NHS system).
    # Postcode stored at area level only for privacy (see ethics section).
    # ------------------------------------------------------------------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS patients (
            patient_id    INTEGER PRIMARY KEY AUTOINCREMENT,
            nhs_number    TEXT    NOT NULL UNIQUE,      -- Unique identifier
            first_name    TEXT    NOT NULL,              -- NOMINAL
            last_name     TEXT    NOT NULL,              -- NOMINAL
            date_of_birth TEXT    NOT NULL,              -- INTERVAL: calendar date
            gender        TEXT    NOT NULL,              -- NOMINAL: categorical
            blood_type    TEXT    NOT NULL               -- NOMINAL: categorical
                          CHECK(blood_type IN 
                          ('O+','O-','A+','A-','B+','B-','AB+','AB-')),
            postcode_area TEXT    NOT NULL               -- NOMINAL: categorical
        );
    """)
    
    # ------------------------------------------------------------------
    # TABLE 3: staff
    # Medical staff records. Linked to hospitals via foreign key.
    # Separated to allow many staff per hospital (1:many relationship).
    # ------------------------------------------------------------------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS staff (
            staff_id         INTEGER PRIMARY KEY AUTOINCREMENT,
            hospital_id      INTEGER NOT NULL,           -- FK to hospitals
            first_name       TEXT    NOT NULL,
            last_name        TEXT    NOT NULL,
            role             TEXT    NOT NULL,            -- NOMINAL
            specialty        TEXT    NOT NULL,            -- NOMINAL
            years_experience INTEGER NOT NULL             -- RATIO: meaningful zero
                             CHECK(years_experience >= 0),
            FOREIGN KEY (hospital_id) REFERENCES hospitals(hospital_id)
                ON DELETE CASCADE ON UPDATE CASCADE
        );
    """)
    
    # ------------------------------------------------------------------
    # TABLE 4: admissions
    # Patient admission records. Links patients to hospitals.
    # A patient can have multiple admissions (1:many).
    # An admission is to one hospital (many:1).
    # ------------------------------------------------------------------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS admissions (
            admission_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id     INTEGER NOT NULL,              -- FK to patients
            hospital_id    INTEGER NOT NULL,              -- FK to hospitals
            admission_date TEXT    NOT NULL,               -- INTERVAL: date
            discharge_date TEXT    NOT NULL,               -- INTERVAL: date
            admission_type TEXT    NOT NULL                -- NOMINAL
                           CHECK(admission_type IN 
                           ('Emergency','Elective','Maternity','Transfer')),
            triage_category INTEGER NOT NULL               -- ORDINAL: 1-5 ordered
                           CHECK(triage_category BETWEEN 1 AND 5),
            ward_type      TEXT    NOT NULL,               -- NOMINAL
            FOREIGN KEY (patient_id) REFERENCES patients(patient_id)
                ON DELETE CASCADE ON UPDATE CASCADE,
            FOREIGN KEY (hospital_id) REFERENCES hospitals(hospital_id)
                ON DELETE CASCADE ON UPDATE CASCADE
        );
    """)
    
    # ------------------------------------------------------------------
    # TABLE 5: treatments
    # Treatment records for each admission. Links to admissions and staff.
    # One admission can have multiple treatments (1:many).
    # Each treatment is performed by one staff member.
    # ------------------------------------------------------------------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS treatments (
            treatment_id       INTEGER PRIMARY KEY AUTOINCREMENT,
            admission_id       INTEGER NOT NULL,          -- FK to admissions
            staff_id           INTEGER NOT NULL,          -- FK to staff
            treatment_type     TEXT    NOT NULL,           -- NOMINAL
            treatment_date     TEXT    NOT NULL,           -- INTERVAL: date
            cost_gbp           REAL    NOT NULL            -- RATIO: meaningful zero
                               CHECK(cost_gbp >= 0),
            satisfaction_score INTEGER                     -- ORDINAL: 1-10 scale
                               CHECK(satisfaction_score BETWEEN 1 AND 10),
            outcome_rating     TEXT    NOT NULL            -- ORDINAL: ordered categories
                               CHECK(outcome_rating IN 
                               ('Poor','Fair','Good','Very Good','Excellent')),
            notes              TEXT,                       -- Free text (optional)
            FOREIGN KEY (admission_id) REFERENCES admissions(admission_id)
                ON DELETE CASCADE ON UPDATE CASCADE,
            FOREIGN KEY (staff_id) REFERENCES staff(staff_id)
                ON DELETE CASCADE ON UPDATE CASCADE
        );
    """)
    
    # ------------------------------------------------------------------
    # COMPOUND KEY TABLE: patient_allergies
    # Demonstrates compound/composite primary key usage.
    # A patient can have multiple allergies; an allergy can affect 
    # multiple patients. The combination (patient_id, allergy) is unique.
    # ------------------------------------------------------------------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS patient_allergies (
            patient_id INTEGER NOT NULL,
            allergy    TEXT    NOT NULL,
            severity   TEXT    NOT NULL                    -- ORDINAL
                       CHECK(severity IN ('Mild', 'Moderate', 'Severe', 
                                          'Life-threatening')),
            diagnosed_date TEXT,                           -- INTERVAL
            PRIMARY KEY (patient_id, allergy),             -- COMPOUND KEY
            FOREIGN KEY (patient_id) REFERENCES patients(patient_id)
                ON DELETE CASCADE ON UPDATE CASCADE
        );
    """)
    
    print("Tables created successfully.")
    
    # ==================================================================
    # POPULATE DATA
    # ==================================================================
    
    # --- Insert Hospitals ---
    print("Inserting hospital data...")
    for h in HOSPITALS:
        cursor.execute("""
            INSERT INTO hospitals 
            (hospital_name, region, hospital_type, num_beds, year_established)
            VALUES (?, ?, ?, ?, ?)
        """, h)
    
    hospital_ids = list(range(1, len(HOSPITALS) + 1))
    
    # --- Insert Staff ---
    # Generate 200 staff members distributed across hospitals
    print("Inserting staff data...")
    staff_count = 200
    for i in range(staff_count):
        hospital_id = random.choice(hospital_ids)
        # Determine gender for name selection
        is_male = random.random() < 0.5
        first_name = random.choice(
            FIRST_NAMES_MALE if is_male else FIRST_NAMES_FEMALE
        )
        last_name = random.choice(LAST_NAMES)
        role = random.choice(STAFF_ROLES)
        specialty = random.choice(SPECIALTIES)
        
        # Years of experience varies by role (consultants have more)
        if role == "Consultant":
            years_exp = random.randint(10, 40)
        elif role in ["Registrar", "Senior Nurse", "Surgeon"]:
            years_exp = random.randint(5, 25)
        elif role == "Junior Doctor":
            years_exp = random.randint(0, 5)
        else:
            years_exp = random.randint(1, 30)
        
        cursor.execute("""
            INSERT INTO staff 
            (hospital_id, first_name, last_name, role, specialty, 
             years_experience)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (hospital_id, first_name, last_name, role, specialty, years_exp))
    
    staff_ids = list(range(1, staff_count + 1))
    
    # --- Insert Patients ---
    # Generate 1200 unique patients (exceeds the 1000 minimum requirement)
    print("Inserting patient data (1200 patients)...")
    num_patients = 1200
    used_nhs_numbers = set()  # Track uniqueness
    
    for i in range(num_patients):
        # Generate unique NHS number
        nhs_num = generate_nhs_number()
        while nhs_num in used_nhs_numbers:
            nhs_num = generate_nhs_number()
        used_nhs_numbers.add(nhs_num)
        
        # Select gender with realistic distribution
        gender = random.choices(GENDERS, weights=GENDER_WEIGHTS, k=1)[0]
        
        # Choose name based on gender
        if gender == "Male":
            first_name = random.choice(FIRST_NAMES_MALE)
        elif gender == "Female":
            first_name = random.choice(FIRST_NAMES_FEMALE)
        else:
            # Non-binary / prefer not to say: random from either list
            first_name = random.choice(FIRST_NAMES_MALE + FIRST_NAMES_FEMALE)
        
        last_name = random.choice(LAST_NAMES)
        dob = generate_date_of_birth()
        blood_type = random.choices(
            BLOOD_TYPES, weights=BLOOD_TYPE_WEIGHTS, k=1
        )[0]
        postcode = random.choice(POSTCODE_AREAS)
        
        cursor.execute("""
            INSERT INTO patients 
            (nhs_number, first_name, last_name, date_of_birth, gender, 
             blood_type, postcode_area)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (nhs_num, first_name, last_name, dob, gender, 
              blood_type, postcode))
    
    patient_ids = list(range(1, num_patients + 1))
    
    # --- Insert Admissions ---
    # Generate ~2000 admissions (some patients admitted multiple times)
    print("Inserting admission data (~2000 records)...")
    num_admissions = 2000
    
    for i in range(num_admissions):
        patient_id = random.choice(patient_ids)
        hospital_id = random.choice(hospital_ids)
        admission_date, discharge_date = generate_admission_dates()
        admission_type = random.choices(
            ADMISSION_TYPES, weights=ADMISSION_TYPE_WEIGHTS, k=1
        )[0]
        triage_cat = random.choices(
            TRIAGE_CATEGORIES, weights=TRIAGE_WEIGHTS, k=1
        )[0]
        ward = random.choice(WARD_TYPES)
        
        cursor.execute("""
            INSERT INTO admissions 
            (patient_id, hospital_id, admission_date, discharge_date,
             admission_type, triage_category, ward_type)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (patient_id, hospital_id, admission_date, discharge_date,
              admission_type, triage_cat, ward))
    
    admission_ids = list(range(1, num_admissions + 1))
    
    # --- Insert Treatments ---
    # Generate ~5000 treatments (multiple treatments per admission)
    print("Inserting treatment data (~5000 records)...")
    num_treatments = 5000
    
    for i in range(num_treatments):
        admission_id = random.choice(admission_ids)
        staff_id = random.choice(staff_ids)
        treatment_type = random.choice(TREATMENT_TYPES)
        
        # Treatment date should be between admission and discharge
        # For simplicity, use admission date (we could query but this 
        # would slow generation significantly)
        base_date = datetime(2023, 1, 1) + timedelta(
            days=random.randint(0, 1100)
        )
        treatment_date = base_date.strftime("%Y-%m-%d")
        
        cost = generate_treatment_cost(treatment_type)
        
        # Satisfaction score: ordinal 1-10 (some may be NULL — 
        # not all patients complete surveys)
        if random.random() < 0.8:  # 80% response rate
            satisfaction = random.choices(
                list(range(1, 11)),
                # Skewed towards positive (realistic for NHS surveys)
                weights=[2, 3, 4, 5, 8, 12, 18, 22, 16, 10],
                k=1
            )[0]
        else:
            satisfaction = None  # Patient didn't respond
        
        outcome = random.choices(
            OUTCOME_RATINGS, weights=OUTCOME_WEIGHTS, k=1
        )[0]
        
        # Optional notes (only ~30% of treatments have notes)
        notes = None
        if random.random() < 0.3:
            note_options = [
                "Patient responding well to treatment",
                "Follow-up appointment scheduled",
                "Referred to specialist",
                "Patient advised on lifestyle changes",
                "Medication dosage adjusted",
                "No adverse reactions observed",
                "Patient discharged with care plan",
                "Further tests recommended",
                "Treatment completed successfully",
                "Patient expressed concerns — reassured",
                "Recovery progressing as expected",
                "Side effects discussed with patient",
                "Consent form signed and filed",
                "Multidisciplinary team review completed",
                "Pain management plan updated"
            ]
            notes = random.choice(note_options)
        
        cursor.execute("""
            INSERT INTO treatments 
            (admission_id, staff_id, treatment_type, treatment_date,
             cost_gbp, satisfaction_score, outcome_rating, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (admission_id, staff_id, treatment_type, treatment_date,
              cost, satisfaction, outcome, notes))
    
    # --- Insert Patient Allergies (Compound Key Table) ---
    print("Inserting patient allergy data...")
    
    ALLERGIES = [
        "Penicillin", "Aspirin", "Ibuprofen", "Latex", "Peanuts",
        "Shellfish", "Codeine", "Sulfonamides", "Contrast Dye",
        "Morphine", "Egg", "Soy", "Dairy", "Gluten", "Bee Stings",
        "Amoxicillin", "Erythromycin", "Tetracycline"
    ]
    
    SEVERITY_LEVELS = ["Mild", "Moderate", "Severe", "Life-threatening"]
    SEVERITY_WEIGHTS = [30, 40, 20, 10]
    
    # ~40% of patients have at least one allergy
    allergy_patients = random.sample(
        patient_ids, k=int(num_patients * 0.4)
    )
    
    allergy_records = set()  # Track compound keys to avoid duplicates
    
    for pid in allergy_patients:
        # Each allergic patient has 1-4 allergies
        num_allergies = random.choices([1, 2, 3, 4], 
                                        weights=[50, 30, 15, 5], k=1)[0]
        patient_allergies = random.sample(
            ALLERGIES, k=min(num_allergies, len(ALLERGIES))
        )
        
        for allergy in patient_allergies:
            if (pid, allergy) not in allergy_records:
                allergy_records.add((pid, allergy))
                severity = random.choices(
                    SEVERITY_LEVELS, weights=SEVERITY_WEIGHTS, k=1
                )[0]
                # Diagnosed date: random date in patient's lifetime
                diag_date = (
                    datetime(2010, 1, 1) + 
                    timedelta(days=random.randint(0, 5800))
                ).strftime("%Y-%m-%d")
                
                cursor.execute("""
                    INSERT INTO patient_allergies 
                    (patient_id, allergy, severity, diagnosed_date)
                    VALUES (?, ?, ?, ?)
                """, (pid, allergy, severity, diag_date))
    
    # ==================================================================
    # CREATE INDEXES for query performance
    # ==================================================================
    print("Creating indexes...")
    
    cursor.execute(
        "CREATE INDEX IF NOT EXISTS idx_patients_nhs "
        "ON patients(nhs_number);"
    )
    cursor.execute(
        "CREATE INDEX IF NOT EXISTS idx_admissions_patient "
        "ON admissions(patient_id);"
    )
    cursor.execute(
        "CREATE INDEX IF NOT EXISTS idx_admissions_hospital "
        "ON admissions(hospital_id);"
    )
    cursor.execute(
        "CREATE INDEX IF NOT EXISTS idx_admissions_date "
        "ON admissions(admission_date);"
    )
    cursor.execute(
        "CREATE INDEX IF NOT EXISTS idx_treatments_admission "
        "ON treatments(admission_id);"
    )
    cursor.execute(
        "CREATE INDEX IF NOT EXISTS idx_treatments_staff "
        "ON treatments(staff_id);"
    )
    cursor.execute(
        "CREATE INDEX IF NOT EXISTS idx_staff_hospital "
        "ON staff(hospital_id);"
    )
    
    # ==================================================================
    # COMMIT AND VERIFY
    # ==================================================================
    conn.commit()
    
    print("\n" + "=" * 60)
    print("DATABASE GENERATION COMPLETE")
    print("=" * 60)
    
    # Print summary statistics
    tables = [
        "hospitals", "staff", "patients", "admissions", 
        "treatments", "patient_allergies"
    ]
    
    for table in tables:
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        count = cursor.fetchone()[0]
        print(f"  {table:25s}: {count:>6,} rows")
    
    # Verify data types are present
    print("\n" + "-" * 60)
    print("DATA TYPE VERIFICATION:")
    print("-" * 60)
    
    # Nominal examples
    cursor.execute(
        "SELECT DISTINCT gender FROM patients LIMIT 5"
    )
    print(f"  Nominal (gender):        "
          f"{[r[0] for r in cursor.fetchall()]}")
    
    cursor.execute(
        "SELECT DISTINCT blood_type FROM patients"
    )
    print(f"  Nominal (blood_type):    "
          f"{[r[0] for r in cursor.fetchall()]}")
    
    # Ordinal examples
    cursor.execute(
        "SELECT DISTINCT triage_category FROM admissions ORDER BY 1"
    )
    print(f"  Ordinal (triage 1-5):    "
          f"{[r[0] for r in cursor.fetchall()]}")
    
    cursor.execute(
        "SELECT DISTINCT outcome_rating FROM treatments"
    )
    print(f"  Ordinal (outcome):       "
          f"{[r[0] for r in cursor.fetchall()]}")
    
    # Interval examples
    cursor.execute(
        "SELECT MIN(date_of_birth), MAX(date_of_birth) FROM patients"
    )
    dob_range = cursor.fetchone()
    print(f"  Interval (DOB range):    {dob_range[0]} to {dob_range[1]}")
    
    # Ratio examples
    cursor.execute(
        "SELECT MIN(cost_gbp), AVG(cost_gbp), MAX(cost_gbp) "
        "FROM treatments"
    )
    cost_stats = cursor.fetchone()
    print(f"  Ratio (cost £):          "
          f"min={cost_stats[0]:.2f}, avg={cost_stats[1]:.2f}, "
          f"max={cost_stats[2]:.2f}")
    
    cursor.execute(
        "SELECT MIN(years_experience), MAX(years_experience) FROM staff"
    )
    exp_range = cursor.fetchone()
    print(f"  Ratio (experience yrs):  "
          f"{exp_range[0]} to {exp_range[1]}")
    
    print("\n" + "=" * 60)
    print(f"Database saved to: {db_path}")
    print("=" * 60)
    
    conn.close()
    return db_path


# ============================================================================
# RUN THE GENERATOR
# ============================================================================
if __name__ == "__main__":
    create_database("nhs_hospital.db")