import random
from datetime import date, time, datetime, timedelta
import logging
from sqlalchemy import insert, delete
from sqlalchemy.orm import Session

from app.models import (
    Base, District, PoliceStation, Officer, CrimeType,
    FIR, Victim, Suspect, Evidence
)
from app.models.junctions import fir_victims, fir_suspects, fir_evidence

logger = logging.getLogger("app.seed")

# Kannada first and last names for generating realistic names
KANNADA_FIRST_NAMES = [
    "Ramesh", "Suresh", "Anil", "Priya", "Venkatesh", "Lakshmi", "Santosh", "Manjunath",
    "Ravi", "Sandeep", "Deepa", "Shwetha", "Mohan", "Sunil", "Raghu", "Vijay", "Anand",
    "Girish", "Harish", "Rajesh", "Prakash", "Vinay", "Savitha", "Kavitha", "Asha",
    "Naveen", "Kiran", "Arjun", "Kumar", "Guru", "Prashanth", "Shankar", "Basavaraj",
    "Shivakumar", "Lingaraju", "Rangappa", "Kempegowda", "Siddaramaiah", "Yediyurappa",
    "Devegowda", "Bommai", "Shettar", "Sadananda", "Kharge", "Deshpande", "Horatti",
    "Jagadish", "Madhusudhan", "Preeti", "Sunitha", "Geetha", "Roopa", "Bharathi"
]

KANNADA_LAST_NAMES = [
    "Kumar", "Gowda", "Patil", "Naik", "Shastry", "Narayana", "Hegde", "Bhat", "Shetty",
    "Rao", "Reddy", "Prasad", "Joshi", "Murthy", "Kulkarni", "Desai", "Deshpande", "Shenoy",
    "Acharya", "Nayak", "Pujari", "Biradar", "Hiremath", "Angadi", "Jarkiholi", "Lad",
    "Badami", "Hunasagi", "Koppal", "Gadag", "Gokak", "Chikkodi", "Nippani", "Sindagi",
    "Salimath", "Bandi", "Kambar", "Karanth", "Lankesh"
]

MIDDLE_INITIALS = ["A.", "B.", "C.", "D.", "H.", "K.", "M.", "N.", "P.", "R.", "S.", "T.", "V.", "Y."]

# Crime Types templates for titles and descriptions
CRIME_TEMPLATES = {
    "Theft": {
        "titles": [
            "Theft of mobile phone from pocket",
            "Two-wheeler theft from parking lot",
            "Stolen gold chain from house",
            "Theft of laptop from office",
            "Shop lifting at grocery store"
        ],
        "descriptions": [
            "The complainant reported that their mobile phone was stolen while travelling in a crowded bus near {location}.",
            "A two-wheeler parked in front of the house at {location} was found missing in the morning.",
            "Gold ornaments weighing approximately 40 grams were stolen from the cupboard when the family was out.",
            "An unknown person stole a laptop from the office table at {location} during lunch hour.",
            "Security guards caught a suspect attempting to shoplift items worth Rs 5,000 from the store."
        ]
    },
    "Burglary": {
        "titles": [
            "House burglary during daytime",
            "Night burglary in commercial shop",
            "Locked house break-in at night"
        ],
        "descriptions": [
            "The lock of the front door was broken during daytime, and cash worth Rs 50,000 was stolen from the house.",
            "Intruders broke open the shutter of the electronic shop at night and stole 5 smart TVs.",
            "A locked residence was broken into while the family was away on vacation. Gold jewelry was stolen."
        ]
    },
    "Robbery": {
        "titles": [
            "Robbery of pedestrian at knifepoint",
            "Snatching of bag on public road"
        ],
        "descriptions": [
            "The victim was stopped by two men on a motorcycle and robbed of their wallet and phone at knifepoint near {location}.",
            "Two suspects on a scooter snatched a handbag containing Rs 15,000 and documents from a pedestrian."
        ]
    },
    "Dacoity": {
        "titles": [
            "Armed dacoity at commercial warehouse",
            "Dacoity at highway toll plaza"
        ],
        "descriptions": [
            "A group of 5 armed men entered the warehouse, threatened the security guards, and looted copper wire worth Rs 3 Lakhs.",
            "Six masked men attacked the toll plaza staff at midnight, broke cash registers, and fled with Rs 2.5 Lakhs in cash."
        ]
    },
    "Murder": {
        "titles": [
            "Homicide over property dispute",
            "Fatal assault with sharp weapon"
        ],
        "descriptions": [
            "Following a heated argument regarding a property boundary dispute, the victim was fatally assaulted by suspects.",
            "An unidentified body with multiple stab wounds was discovered in an open field near {location}."
        ]
    },
    "Attempt to Murder": {
        "titles": [
            "Assault with attempt to murder",
            "Stabbing incident on street"
        ],
        "descriptions": [
            "A dispute between two groups escalated, and the suspect assaulted the victim with an iron rod, causing critical injuries.",
            "The victim was stabbed in the abdomen during a street fight near {location} and is currently undergoing treatment."
        ]
    },
    "Assault": {
        "titles": [
            "Physical assault over parking dispute",
            "Assault in public place"
        ],
        "descriptions": [
            "A verbal altercation over vehicle parking escalated into physical assault, resulting in minor injuries to the complainant.",
            "The complainant was assaulted by an acquaintance following a personal dispute near {location}."
        ]
    },
    "Kidnapping": {
        "titles": [
            "Kidnapping of minor for ransom",
            "Abduction of businessman"
        ],
        "descriptions": [
            "A minor boy was reported missing, and the parents subsequently received a ransom call demanding Rs 10 Lakhs.",
            "A local businessman was forcibly abducted in a SUV by four unidentified suspects near {location}."
        ]
    },
    "Extortion": {
        "titles": [
            "Extortion call by local gang",
            "Extortion of shopkeeper"
        ],
        "descriptions": [
            "The complainant received threat calls from an unknown number demanding Rs 5 Lakhs protection money.",
            "A shopkeeper was threatened with physical violence by local rowdy elements demanding weekly extortion payments."
        ]
    },
    "Cyber Fraud": {
        "titles": [
            "OTP scam and bank fraud",
            "Phishing email bank login fraud",
            "Online job scam"
        ],
        "descriptions": [
            "The victim shared their bank OTP with a caller pretending to be a bank official, resulting in the unauthorized transfer of Rs 1.5 Lakhs.",
            "The complainant received a fraudulent email link and lost Rs 80,000 after entering their internet banking credentials.",
            "The victim was defrauded of Rs 2 Lakhs by scammers promising a work-from-home job and asking for registration fees."
        ]
    },
    "Identity Theft": {
        "titles": [
            "Creation of fake social media profile",
            "Impersonation and credit card fraud"
        ],
        "descriptions": [
            "An unknown suspect created a fake profile of the complainant using their photos and asked contacts for money.",
            "The suspect used the complainant's identity documents to obtain and spend Rs 50,000 on a credit card."
        ]
    },
    "Bribery/Corruption": {
        "titles": [
            "Demand and acceptance of bribe",
            "Corruption by public official"
        ],
        "descriptions": [
            "A public servant was trapped by the police while demanding and accepting a bribe of Rs 10,000 for approving a permit.",
            "Allegations of corruption and bribery in the awarding of a municipal contract near {location}."
        ]
    },
    "Dowry Harassment": {
        "titles": [
            "Harassment for dowry by husband and in-laws",
            "Domestic harassment over dowry demand"
        ],
        "descriptions": [
            "The complainant alleged that her husband and in-laws subjected her to physical and mental harassment demanding Rs 5 Lakhs dowry.",
            "Case registered against husband and in-laws for continuous dowry harassment and torture."
        ]
    },
    "Domestic Violence": {
        "titles": [
            "Domestic violence and assault",
            "Physical abuse by spouse"
        ],
        "descriptions": [
            "The complainant was subjected to physical assault and verbal abuse by her spouse following a domestic dispute.",
            "Police intervened in a case of severe domestic abuse and registered a complaint against the spouse."
        ]
    },
    "Drug Trafficking": {
        "titles": [
            "Seizure of large commercial quantity of MDMA",
            "Interception of drug peddling vehicle"
        ],
        "descriptions": [
            "Based on credible information, police raided a location and seized 100g of MDMA crystals and arrested two traffickers.",
            "A vehicle search near {location} led to the recovery of 20kg of Ganja hidden in the trunk. The driver was arrested."
        ]
    },
    "Drug Possession": {
        "titles": [
            "Possession of small quantity of Ganja",
            "Arrest for consumption and possession of drugs"
        ],
        "descriptions": [
            "A suspect was found in possession of 50 grams of Ganja during a routine patrol near {location}.",
            "Two youths were detained for consuming banned substances and found with small packets of narcotics in their possession."
        ]
    },
    "Gambling": {
        "titles": [
            "Raid on illegal gambling club",
            "Online betting racket busted"
        ],
        "descriptions": [
            "Police raided a residential house and arrested 8 people engaged in illegal card gambling. Cash worth Rs 45,000 was seized.",
            "An online cricket betting racket was busted near {location}. Police seized 5 mobile phones and laptop devices."
        ]
    },
    "Riot/Unlawful Assembly": {
        "titles": [
            "Unlawful assembly and stone pelting",
            "Riot during political protest"
        ],
        "descriptions": [
            "A mob assembled unlawfully, shouted slogans, and resorted to stone pelting, causing damage to public buses near {location}.",
            "A clash broke out between two groups during a protest rally, leading to rioting and damage to local shops."
        ]
    },
    "Vandalism": {
        "titles": [
            "Vandalism of public property",
            "Damage to private vehicle in residential area"
        ],
        "descriptions": [
            "Unidentified vandals spray-painted and damaged municipal property near {location} during the night.",
            "An unknown person damaged three cars parked on the street by slashing tires and breaking side mirrors."
        ]
    },
    "Traffic Violations (Criminal/DUI)": {
        "titles": [
            "Drunk and dangerous driving",
            "Reckless driving causing accident"
        ],
        "descriptions": [
            "A motorist was arrested for driving under the influence of alcohol (BAC level 180mg/100ml) and driving dangerously near {location}.",
            "A speeding SUV rammed into a divider near {location}, causing injury to pedestrians due to reckless driving."
        ]
    }
}

EVIDENCE_TEMPLATES = {
    "Weapon": [
        "Kitchen knife with stains found at the crime scene",
        "Iron rod measuring 2.5 feet recovered from the bushes",
        "Country-made pistol (.32 caliber) along with 2 live cartridges",
        "Wooden club used in the assault",
        "Sharp machete recovered from suspect's residence"
    ],
    "Document": [
        "Extortion letter written in black ink demanding cash",
        "Forged land deed registration papers",
        "Fake bank statement sheets used for fraud",
        "Rent agreement under a fictitious name",
        "Lease document containing forged signatures"
    ],
    "CCTV Footage": [
        "CCTV footage backup on a USB drive showing suspects entering the building",
        "DVR recorded footage of the traffic junction showing the getaway vehicle",
        "Video recording from a nearby shop camera capturing the chain snatching incident",
        "Dashcam footage of the accident event"
    ],
    "Digital Evidence": [
        "Mobile phone (Samsung) seized from the suspect containing incriminating call logs",
        "IP address logs and server logins retrieved from the internet service provider",
        "WhatsApp chat exports detailing drug transaction negotiations",
        "Hard disk containing unauthorized databases",
        "Laptop (Lenovo) used to execute bank transactions"
    ],
    "Fingerprint": [
        "Latent fingerprints recovered from the main locker handle",
        "Fingerprint lift from the window glass pane at the entry point",
        "Fingerprint samples lifted from the weapon surface"
    ],
    "Narcotics": [
        "10 packets of MDMA crystals weighing 5 grams each",
        "Plastic container containing 2kg of dried Ganja leaves",
        "Small paper wraps of heroin powder",
        "Synthetic drug pills seized from the spot"
    ],
    "Recovered Property": [
        "Gold chain weighing 24 grams recovered from the suspect",
        "Stolen laptop (Dell) recovered from a pawn shop",
        "Stolen two-wheeler (KA-01-XX-XXXX) parked at a remote location",
        "Black leather handbag containing Rs 10,000 cash"
    ]
}

def generate_karnataka_names(n: int) -> list:
    """Generate unique South Indian/Kannada names."""
    names = set()
    while len(names) < n:
        fn = random.choice(KANNADA_FIRST_NAMES)
        mi = random.choice(MIDDLE_INITIALS)
        ln = random.choice(KANNADA_LAST_NAMES)
        name = f"{fn} {mi} {ln}"
        names.add(name)
    return list(names)

def seed_database(db: Session) -> None:
    """Seed the database with realistic Karnataka police data."""
    # Seed the randomizer for consistency and reproducibility
    random.seed(42)
    
    logger.info("Clearing existing data...")
    # Clean up tables in dependency order
    db.execute(delete(fir_victims))
    db.execute(delete(fir_suspects))
    db.execute(delete(fir_evidence))
    db.query(Evidence).delete()
    db.query(Suspect).delete()
    db.query(Victim).delete()
    db.query(FIR).delete()
    db.query(Officer).delete()
    db.query(PoliceStation).delete()
    db.query(CrimeType).delete()
    db.query(District).delete()
    db.commit()
    logger.info("Existing data cleared.")

    # 1. Generate Districts (Exactly 30)
    logger.info("Generating Districts...")
    districts_data = [
        {"name": "Bengaluru Urban", "lat": 12.9716, "lon": 77.5946, "urban": True},
        {"name": "Mysuru", "lat": 12.2958, "lon": 76.6394, "urban": True},
        {"name": "Belagavi", "lat": 15.8497, "lon": 74.4977, "urban": False},
        {"name": "Dakshina Kannada", "lat": 12.9141, "lon": 74.8560, "urban": True},
        {"name": "Kalaburagi", "lat": 17.3297, "lon": 76.8343, "urban": False},
        {"name": "Dharwad", "lat": 15.3647, "lon": 75.1240, "urban": True},
        {"name": "Tumakuru", "lat": 13.3392, "lon": 77.1015, "urban": False},
        {"name": "Mandya", "lat": 12.5218, "lon": 76.8951, "urban": False},
        {"name": "Hassan", "lat": 13.0068, "lon": 76.1026, "urban": False},
        {"name": "Shivamogga", "lat": 13.9299, "lon": 75.5681, "urban": False},
        {"name": "Davanagere", "lat": 14.4644, "lon": 75.9218, "urban": False},
        {"name": "Ballari", "lat": 15.1394, "lon": 76.9214, "urban": False},
        {"name": "Vijayapura", "lat": 16.8302, "lon": 75.7100, "urban": False},
        {"name": "Bidar", "lat": 17.9104, "lon": 77.5199, "urban": False},
        {"name": "Raichur", "lat": 16.2120, "lon": 77.3555, "urban": False},
        {"name": "Koppal", "lat": 15.3468, "lon": 76.1554, "urban": False},
        {"name": "Gadag", "lat": 15.4284, "lon": 75.6261, "urban": False},
        {"name": "Haveri", "lat": 14.7954, "lon": 75.3995, "urban": False},
        {"name": "Uttara Kannada", "lat": 14.8093, "lon": 74.5934, "urban": False},
        {"name": "Udupi", "lat": 13.3409, "lon": 74.7421, "urban": True},
        {"name": "Chikkamagaluru", "lat": 13.3161, "lon": 75.7720, "urban": False},
        {"name": "Kodagu", "lat": 12.4244, "lon": 75.7380, "urban": False},
        {"name": "Chamarajanagar", "lat": 11.9261, "lon": 76.9402, "urban": False},
        {"name": "Ramanagara", "lat": 12.7150, "lon": 77.2813, "urban": False},
        {"name": "Chikkaballapura", "lat": 13.4354, "lon": 77.7244, "urban": False},
        {"name": "Kolar", "lat": 13.1373, "lon": 78.1293, "urban": False},
        {"name": "Bengaluru Rural", "lat": 13.2284, "lon": 77.5784, "urban": False},
        {"name": "Chitradurga", "lat": 14.2251, "lon": 76.3980, "urban": False},
        {"name": "Bagalkote", "lat": 16.1817, "lon": 75.6958, "urban": False},
        {"name": "Yadgir", "lat": 16.7606, "lon": 77.1377, "urban": False}
    ]
    
    districts = []
    for d in districts_data:
        district = District(name=d["name"])
        districts.append(district)
        db.add(district)
    db.commit()
    logger.info(f"Seeded {len(districts)} districts.")

    # Map districts for quick retrieval
    district_obj_map = {d.name: d for d in districts}

    # 2. Generate Police Stations (Exactly 120)
    logger.info("Generating Police Stations...")
    # Allocations to sum up to exactly 120:
    # Bengaluru Urban: 15, Mysuru: 6, Dharwad: 5, Belagavi: 5, Dakshina Kannada: 5,
    # Kalaburagi: 4, Ballari: 4, Vijayapura: 4, Tumakuru: 4, Shivamogga: 4, Davanagere: 4,
    # Bidar: 4, Raichur: 4, Bagalkote: 4
    # Total = 15+6+5+5+5 + 4*9 = 36 + 36 = 72
    # 16 other districts get 3 each: 16 * 3 = 48
    # Grand total = 72 + 48 = 120.
    station_allocations = {
        "Bengaluru Urban": 15,
        "Mysuru": 6,
        "Dharwad": 5,
        "Belagavi": 5,
        "Dakshina Kannada": 5,
        "Kalaburagi": 4,
        "Ballari": 4,
        "Vijayapura": 4,
        "Tumakuru": 4,
        "Shivamogga": 4,
        "Davanagere": 4,
        "Bidar": 4,
        "Raichur": 4,
        "Bagalkote": 4
    }

    blr_station_names = [
        "Koramangala PS", "Indiranagar PS", "Jayanagar PS", "Whitefield PS", "Majestic PS",
        "Hebbal PS", "HSR Layout PS", "Electronic City PS", "Yelahanka PS", "Banashankari PS",
        "Malleshwaram PS", "Rajajinagar PS", "Ulsoor PS", "Cubbon Park PS", "Sadashivanagar PS"
    ]
    
    mys_station_names = [
        "Devaraja PS", "Lashkar PS", "Mandi PS", "Kuvempunagar PS", "Saraswathipuram PS", "Vijayanagar PS"
    ]
    
    other_suffixes = ["Town PS", "Rural PS", "Traffic PS", "Cyber Crime PS", "Industrial Area PS"]

    stations = []
    station_id_counter = 1
    
    for d in districts_data:
        name = d["name"]
        center_lat = d["lat"]
        center_lon = d["lon"]
        district_id = district_obj_map[name].id
        num_stations = station_allocations.get(name, 3)
        
        for i in range(num_stations):
            # Select station name
            if name == "Bengaluru Urban" and i < len(blr_station_names):
                station_name = blr_station_names[i]
            elif name == "Mysuru" and i < len(mys_station_names):
                station_name = mys_station_names[i]
            else:
                suffix = other_suffixes[i % len(other_suffixes)]
                if i == 0:
                    station_name = f"{name} Town PS"
                elif i == 1:
                    station_name = f"{name} Rural PS"
                else:
                    station_name = f"{name} {suffix}"
            
            # Slightly offset coordinates within district bounds
            lat = center_lat + random.uniform(-0.04, 0.04)
            lon = center_lon + random.uniform(-0.04, 0.04)
            
            station = PoliceStation(
                name=station_name,
                district_id=district_id,
                latitude=lat,
                longitude=lon
            )
            stations.append(station)
            db.add(station)
            
    db.commit()
    logger.info(f"Seeded {len(stations)} police stations.")

    # 3. Generate Officers (Exactly 400)
    logger.info("Generating Officers...")
    # Balanced assignments across 120 stations
    # Base 3 officers per station: 120 * 3 = 360
    # First 40 stations get 1 extra: 40 * 1 = 40. Total = 400.
    officer_names = generate_karnataka_names(400)
    ranks_list = ["Police Constable", "Head Constable", "Assistant Sub-Inspector", "Police Sub-Inspector", "Police Inspector"]
    officers = []
    
    officer_idx = 0
    for s_idx, station in enumerate(stations):
        num_officers = 4 if s_idx < 40 else 3
        for o_num in range(num_officers):
            full_name = officer_names[officer_idx]
            badge_number = f"KSP-{2024 + (officer_idx // 100):04d}-{officer_idx + 1:04d}"
            
            # Assign ranks based on hierarchy in station
            if o_num == 0:
                rank = "Police Inspector" if num_officers == 4 else "Police Sub-Inspector"
            elif o_num == 1:
                rank = "Police Sub-Inspector" if num_officers == 4 else "Assistant Sub-Inspector"
            elif o_num == 2:
                rank = "Head Constable"
            else:
                rank = "Police Constable"
                
            officer = Officer(
                badge_number=badge_number,
                full_name=full_name,
                rank=rank,
                station_id=station.id
            )
            officers.append(officer)
            db.add(officer)
            officer_idx += 1
            
    db.commit()
    logger.info(f"Seeded {len(officers)} officers.")

    # Group officers by station for FIR officer assignment
    officers_by_station = {}
    for officer in officers:
        if officer.station_id not in officers_by_station:
            officers_by_station[officer.station_id] = []
        officers_by_station[officer.station_id].append(officer)

    # 4. Generate Crime Types (Exactly 20)
    logger.info("Generating Crime Types...")
    crime_types_data = [
        {"name": "Theft", "category": "Property Crimes"},
        {"name": "Burglary", "category": "Property Crimes"},
        {"name": "Robbery", "category": "Property Crimes"},
        {"name": "Dacoity", "category": "Property Crimes"},
        {"name": "Murder", "category": "Violent Crimes"},
        {"name": "Attempt to Murder", "category": "Violent Crimes"},
        {"name": "Assault", "category": "Violent Crimes"},
        {"name": "Kidnapping", "category": "Violent Crimes"},
        {"name": "Extortion", "category": "Financial Crimes"},
        {"name": "Cyber Fraud", "category": "Cyber Crimes"},
        {"name": "Identity Theft", "category": "Cyber Crimes"},
        {"name": "Bribery/Corruption", "category": "Financial Crimes"},
        {"name": "Dowry Harassment", "category": "Domestic Crimes"},
        {"name": "Domestic Violence", "category": "Domestic Crimes"},
        {"name": "Drug Trafficking", "category": "Narcotic Crimes"},
        {"name": "Drug Possession", "category": "Narcotic Crimes"},
        {"name": "Gambling", "category": "Public Order"},
        {"name": "Riot/Unlawful Assembly", "category": "Public Order"},
        {"name": "Vandalism", "category": "Property Crimes"},
        {"name": "Traffic Violations (Criminal/DUI)", "category": "Traffic Crimes"}
    ]
    
    crime_types = []
    for ct in crime_types_data:
        crime_type = CrimeType(name=ct["name"], category=ct["category"])
        crime_types.append(crime_type)
        db.add(crime_type)
    db.commit()
    logger.info(f"Seeded {len(crime_types)} crime types.")
    
    crime_type_obj_map = {ct.name: ct for ct in crime_types}

    # 5. Generate FIRs (Exactly 5000)
    logger.info("Generating FIRs...")
    
    # Establish weights for police stations to make urban stations more crime-heavy
    # Bengaluru Urban stations: 35, Mysuru stations: 15, other urban: 12, others: 4
    station_weights = []
    for station in stations:
        dist_name = station.district.name
        if dist_name == "Bengaluru Urban":
            station_weights.append(35)
        elif dist_name == "Mysuru":
            station_weights.append(15)
        elif dist_name in ["Dharwad", "Dakshina Kannada", "Udupi"]:
            station_weights.append(12)
        else:
            station_weights.append(4)

    # Establish weights for crime types (Theft heavy, Murder rare)
    crime_weights = {
        "Theft": 180,
        "Burglary": 120,
        "Assault": 120,
        "Cyber Fraud": 100,
        "Traffic Violations (Criminal/DUI)": 100,
        "Domestic Violence": 80,
        "Drug Possession": 50,
        "Robbery": 50,
        "Vandalism": 50,
        "Dowry Harassment": 40,
        "Identity Theft": 30,
        "Gambling": 30,
        "Drug Trafficking": 20,
        "Attempt to Murder": 10,
        "Murder": 8,
        "Kidnapping": 6,
        "Extortion": 4,
        "Bribery/Corruption": 2,
        "Riot/Unlawful Assembly": 2,
        "Dacoity": 1
    }
    crime_type_selection_list = list(crime_weights.keys())
    crime_type_selection_weights = [crime_weights[name] for name in crime_type_selection_list]

    # Generate FIR details over the last 2 years (approx. 730 days)
    end_date = date(2026, 7, 24)
    start_date = end_date - timedelta(days=730)
    total_days = 730
    
    firs = []
    fir_numbers = set()
    
    for fir_idx in range(5000):
        # Choose station using weights
        station = random.choices(stations, weights=station_weights, k=1)[0]
        district_id = station.district_id
        
        # Choose officer from that station
        station_officers = officers_by_station.get(station.id, [])
        officer = random.choice(station_officers) if station_officers else None
        officer_id = officer.id if officer else None
        
        # Choose crime type using weights
        ct_name = random.choices(crime_type_selection_list, weights=crime_type_selection_weights, k=1)[0]
        crime_type = crime_type_obj_map[ct_name]
        
        # Incident date & time
        random_days = random.randint(0, total_days)
        incident_d = start_date + timedelta(days=random_days)
        incident_t = time(
            random.randint(0, 23),
            random.randint(0, 59),
            random.randint(0, 59)
        )
        
        incident_dt = datetime.combine(incident_d, incident_t)
        current_dt = datetime(2026, 7, 24, 15, 57, 0)
        
        # Limit incident_dt to be in the past (before current_dt)
        if incident_dt >= current_dt:
            incident_dt = current_dt - timedelta(hours=random.randint(1, 24))
            incident_d = incident_dt.date()
            incident_t = incident_dt.time()
            
        # Created at is incident date + some delay (1 hour to 3 days)
        delay_hours = random.randint(1, 72)
        created_dt = incident_dt + timedelta(hours=delay_hours)
        if created_dt > current_dt:
            created_dt = current_dt
            
        # Coordinates: offset slightly from station coordinates
        lat = station.latitude + random.uniform(-0.015, 0.015)
        lon = station.longitude + random.uniform(-0.015, 0.015)
        
        # Status
        status = random.choices(
            ["Under Investigation", "Chargesheeted", "Closed", "Untraced"],
            weights=[45, 30, 15, 10],
            k=1
        )[0]
        
        # Unique FIR number
        # Format: FIR/[STATION_CODE]/[YEAR]/[SEQUENCE]
        station_code = "".join([w[0] for w in station.name.split() if w[0].isupper()])[:4]
        if not station_code:
            station_code = station.name[:3].upper()
            
        # Guarantee uniqueness
        seq = fir_idx + 1
        fir_number = f"FIR/{station_code}/{incident_d.year}/{seq:04d}"
        
        # Titles and Descriptions based on templates
        templates = CRIME_TEMPLATES[ct_name]
        template_idx = random.randint(0, len(templates["titles"]) - 1)
        title = templates["titles"][template_idx]
        desc_template = templates["descriptions"][template_idx]
        
        # Render description
        desc_val = str(random.choice([10000, 25000, 50000, 100000, 150000]))
        desc = desc_template.format(location=station.name.replace(" PS", ""), value=desc_val)
        
        fir = FIR(
            fir_number=fir_number,
            title=title,
            description=desc,
            incident_date=incident_d,
            incident_time=incident_t,
            latitude=lat,
            longitude=lon,
            status=status,
            district_id=district_id,
            station_id=station.id,
            officer_id=officer_id,
            crime_type_id=crime_type.id,
            created_at=created_dt
        )
        firs.append(fir)
        db.add(fir)

    db.commit()
    logger.info(f"Seeded {len(firs)} FIRs.")

    # 6. Generate Victims (Exactly 7000)
    logger.info("Generating Victims...")
    victim_names = generate_karnataka_names(7000)
    genders = ["Male", "Female", "Other"]
    gender_weights = [60, 39, 1]
    
    victims = []
    for i in range(7000):
        gender = random.choices(genders, weights=gender_weights, k=1)[0]
        age = random.randint(18, 70) if random.random() > 0.05 else random.randint(3, 17)
        
        victim = Victim(
            name=victim_names[i],
            gender=gender,
            age=age
        )
        victims.append(victim)
        db.add(victim)
    db.commit()
    logger.info(f"Seeded {len(victims)} unique victims.")

    # Map Victims to FIRs in M:N junction table (Exactly 7500 links)
    logger.info("Linking Victims to FIRs...")
    fir_victim_links = []
    
    # First link every victim to at least 1 random FIR to ensure all 7000 victims are utilized
    for v_idx in range(7000):
        fir_obj = random.choice(firs)
        fir_victim_links.append((fir_obj.id, victims[v_idx].id))
        
    # Then randomly add 500 extra links (to hit exactly 7500 links, demonstrating repeat victims/linkages)
    existing_pairs = set(fir_victim_links)
    extra_links_count = 0
    while extra_links_count < 500:
        fir_obj = random.choice(firs)
        victim_obj = random.choice(victims)
        pair = (fir_obj.id, victim_obj.id)
        if pair not in existing_pairs:
            existing_pairs.add(pair)
            fir_victim_links.append(pair)
            extra_links_count += 1
            
    # Bulk insert junction table records
    junction_data = [{"fir_id": f_id, "victim_id": v_id} for f_id, v_id in fir_victim_links]
    db.execute(insert(fir_victims), junction_data)
    db.commit()
    logger.info(f"Created {len(fir_victim_links)} victim-FIR links.")

    # 7. Generate Suspects (Exactly 6500)
    logger.info("Generating Suspects...")
    suspect_names = generate_karnataka_names(6500)
    suspect_genders = ["Male", "Female", "Other"]
    suspect_gender_weights = [85, 14, 1]
    suspect_statuses = ["Arrested", "Absconding", "Under Investigation", "Released on Bail"]
    suspect_status_weights = [50, 15, 25, 10]
    
    suspects = []
    for i in range(6500):
        gender = random.choices(suspect_genders, weights=suspect_gender_weights, k=1)[0]
        age = random.randint(18, 55) if random.random() > 0.02 else random.randint(15, 17)
        status = random.choices(suspect_statuses, weights=suspect_status_weights, k=1)[0]
        
        suspect = Suspect(
            name=suspect_names[i],
            gender=gender,
            age=age,
            status=status
        )
        suspects.append(suspect)
        db.add(suspect)
    db.commit()
    logger.info(f"Seeded {len(suspects)} unique suspects.")

    # Map Suspects to FIRs in M:N junction table (Exactly 7000 links)
    logger.info("Linking Suspects to FIRs...")
    fir_suspect_links = []
    
    # First link every suspect to at least 1 random FIR to ensure all 6500 suspects are utilized
    for s_idx in range(6500):
        fir_obj = random.choice(firs)
        fir_suspect_links.append((fir_obj.id, suspects[s_idx].id))
        
    # Then randomly add 500 extra links (to hit exactly 7000 links, representing repeat offenders/serial crime links)
    existing_sus_pairs = set(fir_suspect_links)
    extra_sus_links_count = 0
    while extra_sus_links_count < 500:
        fir_obj = random.choice(firs)
        suspect_obj = random.choice(suspects)
        pair = (fir_obj.id, suspect_obj.id)
        if pair not in existing_sus_pairs:
            existing_sus_pairs.add(pair)
            fir_suspect_links.append(pair)
            extra_sus_links_count += 1
            
    # Bulk insert junction table records
    junction_sus_data = [{"fir_id": f_id, "suspect_id": s_id} for f_id, s_id in fir_suspect_links]
    db.execute(insert(fir_suspects), junction_sus_data)
    db.commit()
    logger.info(f"Created {len(fir_suspect_links)} suspect-FIR links.")

    # 8. Generate Evidence Records (Exactly 9000)
    logger.info("Generating Evidence records...")
    
    # Map Evidence items to FIRs in M:N junction table (Exactly 9500 links)
    # First step: construct link mapping to ensure every evidence item is associated with at least 1 FIR
    fir_evidence_links = []
    for e_idx in range(9000):
        fir_obj = random.choice(firs)
        fir_evidence_links.append((fir_obj.id, e_idx + 1))  # We assume evidence IDs will start at 1
        
    # Then randomly add 500 extra links (to hit exactly 9500 links, representing shared/linked evidence items)
    existing_ev_pairs = set(fir_evidence_links)
    extra_ev_links = 0
    while extra_ev_links < 500:
        fir_obj = random.choice(firs)
        evidence_id = random.randint(1, 9000)
        pair = (fir_obj.id, evidence_id)
        if pair not in existing_ev_pairs:
            existing_ev_pairs.add(pair)
            fir_evidence_links.append(pair)
            extra_ev_links += 1

    # Invert the relationship to find all FIRs linked to each evidence item ID
    firs_linked_to_evidence = {}
    for f_id, e_id in fir_evidence_links:
        if e_id not in firs_linked_to_evidence:
            firs_linked_to_evidence[e_id] = []
        firs_linked_to_evidence[e_id].append(f_id)

    # Make a quick mapping of FIR ID to incident date/time for chronology calculations
    fir_dt_map = {f.id: datetime.combine(f.incident_date, f.incident_time) for f in firs}
    # And mapping of FIR ID to crime type name
    id_to_ct_name = {f.id: next(ct.name for ct in crime_types if ct.id == f.crime_type_id) for f in firs}

    evidences = []
    evidence_types = list(EVIDENCE_TEMPLATES.keys())
    
    # Generate the 9000 Evidence entities
    for e_idx in range(9000):
        e_id = e_idx + 1
        linked_fir_ids = firs_linked_to_evidence[e_id]
        
        # Enforce Chronological consistency: collected_at must be AFTER the latest incident_date/time among linked FIRs
        latest_incident_dt = max(fir_dt_map[f_id] for f_id in linked_fir_ids)
        
        # Add random delay: 1 hour to 10 days
        delay_seconds = random.randint(3600, 864000)
        collected_dt = latest_incident_dt + timedelta(seconds=delay_seconds)
        
        # Limit to local max time
        current_dt = datetime(2026, 7, 24, 15, 57, 0)
        if collected_dt > current_dt:
            if current_dt > latest_incident_dt:
                collected_dt = current_dt
            else:
                collected_dt = latest_incident_dt + timedelta(minutes=random.randint(5, 60))
            
        # Match evidence type and description realistically to the primary crime type of the first linked FIR
        primary_fir_id = linked_fir_ids[0]
        ct_name = id_to_ct_name[primary_fir_id]
        
        # Select matching evidence category
        if ct_name in ["Theft", "Burglary", "Robbery", "Dacoity", "Vandalism"]:
            ev_type = random.choices(["Recovered Property", "CCTV Footage", "Fingerprint"], weights=[50, 30, 20], k=1)[0]
        elif ct_name in ["Murder", "Attempt to Murder", "Assault", "Riot/Unlawful Assembly"]:
            ev_type = random.choices(["Weapon", "CCTV Footage", "Fingerprint"], weights=[60, 25, 15], k=1)[0]
        elif ct_name in ["Cyber Fraud", "Identity Theft"]:
            ev_type = "Digital Evidence"
        elif ct_name in ["Drug Trafficking", "Drug Possession"]:
            ev_type = "Narcotics"
        else:
            ev_type = random.choice(evidence_types)
            
        desc = random.choice(EVIDENCE_TEMPLATES[ev_type])
        
        evidence = Evidence(
            id=e_id,
            type=ev_type,
            description=desc,
            collected_at=collected_dt
        )
        evidences.append(evidence)
        db.add(evidence)

    db.commit()
    logger.info(f"Seeded {len(evidences)} unique evidence records.")

    # Bulk insert junction table records for evidence
    logger.info("Linking Evidence records to FIRs...")
    junction_ev_data = [{"fir_id": f_id, "evidence_id": e_id} for f_id, e_id in fir_evidence_links]
    db.execute(insert(fir_evidence), junction_ev_data)
    db.commit()
    logger.info(f"Created {len(fir_evidence_links)} evidence-FIR links.")
    
    logger.info("Database seeding successfully completed!")
