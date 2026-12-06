# content.py - all page content for news-image-20261206 (Sunday 6 Dec 2026).
# Authored fresh for this edition. Facts and sourcing: see SOURCES.md.
# Certainty labels: CONFIRMED (2+ outlets), OFFICIAL (on the record),
# REPORTED (one outlet), CLAIM (one side's account).

PAPER_NAME = "THE DAY'S WORLD"
DATE_LINE = "SUNDAY 6 DECEMBER 2026"
TALLY_LINE = "13 FEATURED - 31 STORIES - 7 REGIONS - WIRES TO 09:30 UTC"

# Numbers band: (big value, label, card number it links to)
NUMBERS = [
    ("62", "killed in Plateau attacks; toll certified Sunday", 2),
    ("55.6%", "Barrow share on 21 of 53 Gambia sheets", 3),
    ("15,000", "square km of ocean to sweep for MH370", 6),
    ("1.5%", "BOJ planned policy rate, up from 1.25%", 7),
    ("456", "points each: Red Bull and McLaren, level", 12),
]

# Featured stories 1-13. tone: light/dark (middle-tier light:dark QA).
# treatment: scene / diagram (white-ground diagrams capped at 3).
# pin: (lon, lat) for the map.
FEATURED = [
    dict(n=1, region="SAUDI ARABIA", cat="WAR", tone="light",
         treatment="scene", scene="air",
         headline="Air defences destroy two Houthi drones bound for Riyadh",
         deck="Coalition strikes missile launchers in Sanaa and Dhamar after "
              "a missile hits the Farasan port pier; a decisive response is vowed.",
         cert="OFFICIAL", source="Coalition via Arab News",
         place="Riyadh", pin=(46.7, 24.6)),
    dict(n=2, region="NIGERIA", cat="VIOLENCE", tone="light",
         treatment="scene", scene="houses",
         headline="Plateau attack toll rises to 62 as 1,000 homes burn",
         deck="A youth association certifies 62 dead, incl. 4 security "
              "officers, after Thu-Fri village attacks; thousands displaced.",
         cert="REPORTED", source="Berom Youth Assoc.; Reuters",
         place="Plateau", pin=(9.5, 9.1)),
    dict(n=3, region="GAMBIA", cat="ELECTION", tone="light",
         treatment="scene", scene="ballot",
         headline="Barrow leads Gambia count on 21 of 53 declared sheets",
         deck="Electoral commission sheets give Barrow 55.6% to Darboe's "
              "27.9%; the final declaration is due Sunday.",
         cert="OFFICIAL", source="Electoral Commission (IEC)",
         place="Banjul", pin=(-16.6, 13.5)),
    dict(n=4, region="ISRAEL", cat="POLITICS", tone="light",
         treatment="diagram", scene="hemicycle",
         headline="Eisenkot faces midnight deadline to form a government",
         deck="Short of the 61 seats needed in the 120-seat Knesset, "
              "his bloc vows a minority emergency government.",
         cert="CONFIRMED", source="Reuters; Al Jazeera",
         place="Jerusalem", pin=(35.2, 31.8)),
    dict(n=5, region="UKRAINE", cat="WAR", tone="dark",
         treatment="scene", scene="grid",
         headline="Round-the-clock power cuts grip most of Ukraine",
         deck="Ukrenergo orders all-day power cuts after a 25-missile, "
              "123-drone wave hit the grid and Kaniv plant.",
         cert="OFFICIAL", source="Ukrenergo",
         place="Kyiv", pin=(30.5, 50.4)),
    dict(n=6, region="MALAYSIA", cat="SEARCH", tone="light",
         treatment="scene", scene="sea_search",
         headline="Search for MH370 resumes in the southern Indian Ocean",
         deck="Ocean Infinity will sweep 15,000 km2; $70M is paid only if "
              "the wreckage of the 2014 flight is found.",
         cert="REPORTED", source="Reuters",
         place="Indian Ocean", pin=(95.0, -28.0)),
    dict(n=7, region="JAPAN", cat="ECONOMY", tone="light",
         treatment="diagram", scene="rate",
         headline="Bank of Japan plans a third 2026 hike, to 1.5%",
         deck="BOJ to lift its rate from 1.25% on Dec 17-18; third hike "
              "in a year, a first in 37 years - Kyodo.",
         cert="REPORTED", source="Kyodo via Reuters",
         place="Tokyo", pin=(139.7, 35.7)),
    dict(n=8, region="STRAIT OF HORMUZ", cat="SHIPPING", tone="light",
         treatment="scene", scene="tanker",
         headline="Tanker burns off Fujairah; Iran claims five ablaze",
         deck="UK monitors confirm a projectile hit off Fujairah Saturday; "
              "Iran's claim of five tankers is unverified.",
         cert="REPORTED", source="UKMTO; Al Jazeera",
         place="Fujairah", pin=(56.3, 25.1)),
    dict(n=9, region="LEBANON", cat="UNREST", tone="dark",
         treatment="scene", scene="roadblock",
         headline="Hezbollah vows open-ended protest; Beirut roads blocked",
         deck="Qassem backs the campaign after an explosives case goes "
              "to court; Saturday clashes injured 29 personnel.",
         cert="CONFIRMED", source="Arab News; L'Orient du Jour",
         place="Beirut", pin=(35.5, 33.9)),
    dict(n=10, region="AUSTRALIA", cat="TECHNOLOGY", tone="light",
         treatment="scene", scene="phone",
         headline="Meta says teen ban removed about 1.5 million accounts",
         deck="First-year compliance figures for Australia's under-16 "
              "social-media ban, reported on Sunday.",
         cert="REPORTED", source="Meta via Reuters",
         place="Canberra", pin=(149.1, -35.3)),
    dict(n=11, region="NEW ZEALAND", cat="POLITICS", tone="light",
         treatment="scene", scene="meeting",
         headline="Luxon to double as acting finance minister from Dec 9",
         deck="The acting prime minister takes the finance portfolio too "
              "while coalition negotiations continue.",
         cert="CONFIRMED", source="Reuters",
         place="Wellington", pin=(174.8, -41.3)),
    dict(n=12, region="ABU DHABI", cat="SPORT", tone="dark",
         treatment="scene", scene="f1",
         headline="Hadjar starts F1 finale on pole; Red Bull, McLaren level",
         deck="Level on 456 points in the fight for third; Russell leads "
              "Hamilton and Norris for third among drivers.",
         cert="CONFIRMED", source="FIA; Formula 1",
         place="Abu Dhabi", pin=(54.4, 24.5)),
    dict(n=13, region="INDIA", cat="BUSINESS", tone="light",
         treatment="scene", scene="plane",
         headline="SpiceJet auditors flag survival concerns after $76M loss",
         deck="Going-concern doubts deepen at the budget carrier as "
              "losses mount and auditors flag concerns.",
         cert="REPORTED", source="Reuters",
         place="Delhi", pin=(77.2, 28.6)),
]

# ALSO briefs 14-31: (n, region label, region key for floor count, text,
# certainty, source). Region keys: EUROPE ASIA MIDEAST NAMERICA
# LATAM AFRICA OCEANIA.
BRIEFS = [
    (14, "DOHA - DIPLOMACY", "MIDEAST",
     "Six regional foreign ministers back intensified diplomacy to "
     "de-escalate tensions; R-4 backs Pakistan-Qatar mediation.",
     "OFFICIAL", "Saudi FM statement"),
    (15, "UNITED KINGDOM - SECURITY", "EUROPE",
     "MI6 chief Metreweli warns at Doha of AI's 'potentially catastrophic "
     "risks' and urges West-China crisis hotlines.",
     "REPORTED", "AP; AFP"),
    (16, "NORTH KOREA - DIPLOMACY", "ASIA",
     "KCNA says Kim Jong Un's China visit capped 'the most significant "
     "year' in bilateral ties.",
     "REPORTED", "Reuters"),
    (17, "GAZA - HUMANITARIAN", "MIDEAST",
     "Flooding raises health risks for families sheltering in tents.",
     "REPORTED", "AP"),
    (18, "UNITED STATES - EXECUTION", "NAMERICA",
     "Fort Hood families meet Nidal Hasan's Saturday execution with "
     "anguish and relief.",
     "REPORTED", "AP"),
    (19, "UNITED STATES - POLITICS", "NAMERICA",
     "Trump names UN ambassador Mike Waltz as next White House press "
     "secretary; Waltz vows to be a 'fighter'.",
     "REPORTED", "AP"),
    (20, "UNITED STATES - SECURITY", "NAMERICA",
     "CIA Director Ratcliffe says Russia is unlikely to end the "
     "Ukraine war this winter.",
     "REPORTED", "AP"),
    (21, "UNITED STATES - IMMIGRATION", "NAMERICA",
     "Man shot by an ICE officer in San Antonio is in critical but "
     "stable condition.",
     "REPORTED", "AP"),
    (22, "ENGLAND - SPORT", "EUROPE",
     "England seal a Women's World Cup berth, beating Ukraine 3-0 "
     "(7-0 agg.); Iceland reach a first finals.",
     "CONFIRMED", "Reuters"),
    (23, "INDONESIA - EARTHQUAKE", "ASIA",
     "M5.6 deep earthquake 108 km NNE of Bangkalan, East Java, at "
     "06:03 UTC; depth 589 km.",
     "OFFICIAL", "USGS"),
    (24, "PERU - EARTHQUAKE", "LATAM",
     "M4.7 earthquake 88 km NW of Campo Verde on Sunday.",
     "OFFICIAL", "USGS"),
    (25, "SOUTH CHINA SEA - STANDOFF", "ASIA",
     "China says its coast guard used water cannon on a Philippine "
     "vessel near a research ship; Manila protests.",
     "CLAIM", "Reuters"),
    (26, "UNITED STATES - TECHNOLOGY", "NAMERICA",
     "Nvidia's Huang answered 'did not know' 200+ times in a "
     "congressional interview as a filing is delayed.",
     "REPORTED", "AP"),
    (27, "SYRIA - DIPLOMACY", "MIDEAST",
     "President al-Sharaa, at Doha on Saturday: a security deal awaits "
     "a new Israeli government, on 1974 terms.",
     "REPORTED", "Arab News; AFP"),
    (28, "BRAZIL - POLITICS", "LATAM",
     "Ex-president Bolsonaro is discharged from a Brasilia hospital; "
     "recovery continues under house arrest.",
     "CONFIRMED", "Reuters"),
    (29, "BRAZIL - HEALTH", "LATAM",
     "President Lula has a cancerous skin lesion removed, his office "
     "says.",
     "REPORTED", "AFP"),
    (30, "MEXICO - PROTESTS", "LATAM",
     "Demonstrations are called in 45 cities on Sunday over the "
     "electoral authority's seat-allocation rules.",
     "REPORTED", "Reuters"),
    (31, "VENEZUELA - POLITICS", "LATAM",
     "Opposition leader Machado's convoy is pelted with stones and "
     "bottles in the west, a witness says.",
     "REPORTED", "Wire reports"),
]

# Timeline: (band, story number, label). Every number must exist on the page.
TIMELINE = [
    ("OVERNIGHT", 1, "Drones downed near Riyadh"),
    ("MORNING", 23, "Java M5.6 at 06:03 UTC"),
    ("MIDDAY", 3, "Gambia sheets to 08:27 GMT"),
    ("AFTERNOON", 12, "F1 finale at 13:00 UTC"),
    ("EVENING", 4, "Eisenkot deadline 21:59 GMT"),
    ("NIGHT", None, "Still to come"),
]

DATE_CHECK = [
    ("Carried over:",
     "Plateau (attacks Dec 3-4; toll certified Sunday) - Fujairah tanker "
     "(Sat) - Beirut roadblocks (day 6)"),
    ("Not Dec 6:",
     "F-16 down over Hormuz (Dec 4) - Kyiv embassy strikes (Dec 2) - "
     "California floods (Dec 1-2)"),
    ("Not yet:",
     "F1 result - Gambia declaration - Eisenkot outcome - chess Game 11 - "
     "Fed Dec 8-9 - BOJ Dec 17-18"),
]

LEGEND = ("CONFIRMED = 2+ outlets - OFFICIAL = on the record - "
          "REPORTED = 1 outlet - CLAIM = one side's account")
FOOTER = ("Every card carries its source. Built from wire reports to "
          "09:30 UTC, Sunday 6 December 2026.")

CERT_COLORS = {
    "CONFIRMED": (31, 122, 62),
    "OFFICIAL": (27, 78, 140),
    "REPORTED": (196, 138, 24),
    "CLAIM": (178, 44, 44),
}
