"""Country name -> ISO 3166-1 alpha-3 operator codes (plus historical states)."""
from __future__ import annotations

# Names as they appear in the master list (column B) and the moved rows.
COUNTRY_CODES = {
    "Australia": "AUS",
    "Belgium": "BEL",
    "Canada": "CAN",
    "China": "CHN",
    "France": "FRA",
    "Germany": "DEU",
    "Greece": "GRC",
    "Hungary": "HUN",
    "Iran": "IRN",
    "Israel": "ISR",
    "Italy": "ITA",
    "Japan": "JPN",
    "Netherlands": "NLD",
    "New Zealand": "NZL",
    "Norway": "NOR",
    "Poland": "POL",
    "Russia": "RUS",
    "South Korea": "KOR",
    "Spain": "ESP",
    "Sweden": "SWE",
    "United Arab Emirates": "ARE",
    "United Kingdom": "GBR",
    "United States": "USA",
    # Historical states.
    "Soviet Union": "SUN",
    "East Germany": "DDR",
    "Czechoslovakia": "CSK",
    "North Yemen": "YEM",  # Yemen Arab Republic
    "South Yemen": "YMD",  # ISO 3166-3, People's Democratic Republic of Yemen
    "Yugoslavia": "YUG",
    # Other states that SIPRI lists and later tasks may need.
    "Algeria": "DZA", "Angola": "AGO", "Argentina": "ARG", "Austria": "AUT",
    "Bangladesh": "BGD", "Brazil": "BRA", "Bulgaria": "BGR", "Chile": "CHL",
    "Colombia": "COL", "Croatia": "HRV", "Cuba": "CUB", "Czech Republic": "CZE",
    "Denmark": "DNK", "Egypt": "EGY", "Ethiopia": "ETH", "Finland": "FIN",
    "India": "IND", "Indonesia": "IDN", "Iraq": "IRQ", "Ireland": "IRL",
    "Jordan": "JOR", "Kuwait": "KWT", "Libya": "LBY", "Malaysia": "MYS",
    "Mexico": "MEX", "Morocco": "MAR", "Myanmar": "MMR", "Nigeria": "NGA",
    "North Korea": "PRK", "Oman": "OMN", "Pakistan": "PAK", "Peru": "PER",
    "Philippines": "PHL", "Portugal": "PRT", "Qatar": "QAT", "Romania": "ROU",
    "Saudi Arabia": "SAU", "Serbia": "SRB", "Singapore": "SGP", "Slovakia": "SVK",
    "Slovenia": "SVN", "South Africa": "ZAF", "Sri Lanka": "LKA", "Switzerland": "CHE",
    "Syria": "SYR", "Taiwan": "TWN", "Thailand": "THA", "Turkey": "TUR",
    "Ukraine": "UKR", "Venezuela": "VEN", "Vietnam": "VNM", "Yemen": "YEM",
}

# Further SIPRI recipients (ISO 3166-1 alpha-3). North and South Yemen are coded above (YEM,
# YMD). Non-ISO entities (Biafra, Katanga, South Vietnam, Northern Cyprus, Western Sahara, rebel
# groups) get no code.
_MORE = """
Afghanistan AFG|Albania ALB|Antigua and Barbuda ATG|Armenia ARM|Azerbaijan AZE|Bahamas BHS|
Bahrain BHR|Barbados BRB|Belarus BLR|Belize BLZ|Benin BEN|Bhutan BTN|Bolivia BOL|
Bosnia-Herzegovina BIH|Botswana BWA|Brunei BRN|Burkina Faso BFA|Burundi BDI|Cabo Verde CPV|
Cambodia KHM|Cameroon CMR|Central African Republic CAF|Chad TCD|Comoros COM|Congo COG|
Costa Rica CRI|Cote d'Ivoire CIV|Cyprus CYP|Djibouti DJI|Dominican Republic DOM|DR Congo COD|
Ecuador ECU|El Salvador SLV|Equatorial Guinea GNQ|Eritrea ERI|Estonia EST|eSwatini SWZ|Fiji FJI|
Gabon GAB|Gambia GMB|Georgia GEO|Ghana GHA|Guatemala GTM|Guinea GIN|Guinea-Bissau GNB|
Guyana GUY|Haiti HTI|Honduras HND|Iceland ISL|Jamaica JAM|Kazakhstan KAZ|Kenya KEN|
Kyrgyzstan KGZ|Laos LAO|Latvia LVA|Lebanon LBN|Lesotho LSO|Liberia LBR|Lithuania LTU|
Luxembourg LUX|Madagascar MDG|Malawi MWI|Maldives MDV|Mali MLI|Malta MLT|Mauritania MRT|
Mauritius MUS|Moldova MDA|Mongolia MNG|Montenegro MNE|Mozambique MOZ|Namibia NAM|Nepal NPL|
Nicaragua NIC|Niger NER|North Macedonia MKD|Palestine PSE|Panama PAN|Papua New Guinea PNG|
Paraguay PRY|Rwanda RWA|Senegal SEN|Seychelles SYC|Sierra Leone SLE|Somalia SOM|
South Sudan SSD|Sudan SDN|Suriname SUR|Tajikistan TJK|Tanzania TZA|Togo TGO|Tonga TON|
Trinidad and Tobago TTO|Tunisia TUN|Turkmenistan TKM|Uganda UGA|Uruguay URY|Uzbekistan UZB|
Zambia ZMB|Zimbabwe ZWE
"""
for _item in _MORE.replace("\n", "").split("|"):
    _name, _code = _item.strip().rsplit(" ", 1)
    COUNTRY_CODES.setdefault(_name, _code)

# SIPRI and other spellings that differ from the names above.
ALIASES = {
    "Korea South": "South Korea",
    "Korea, South": "South Korea",
    "Korea North": "North Korea",
    "Korea, North": "North Korea",
    "UAE": "United Arab Emirates",
    "East Germany (GDR)": "East Germany",
    "GDR": "East Germany",
    "Germany (FRG)": "Germany",
    "West Germany (FRG)": "Germany",
    "United States of America": "United States",
    "USA": "United States",
    "UK": "United Kingdom",
    "Viet Nam": "Vietnam",
    "Czech Rep.": "Czech Republic",
    "Czechia": "Czech Republic",
    "Russian Federation": "Russia",
    "USSR": "Soviet Union",
    "Turkiye": "Turkey",
    "Yemen Arab Republic (North Yemen)": "North Yemen",
    "T\u00fcrkiye": "Turkey",
    "C\u00f4te d'Ivoire": "Cote d'Ivoire",
}

SOVIET_UNION_RUSSIA = "Soviet Union / Russia"


def code_for(country: str, year: int | None = None) -> str:
    """Return the operator code for a country name; KeyError if unknown.

    "Soviet Union / Russia" is SUN up to 1991 (and when the year is unknown or not a number)
    and RUS from 1992.
    """
    name = country.strip()
    if name == SOVIET_UNION_RUSSIA:
        known = isinstance(year, (int, float)) and not isinstance(year, bool)
        return "RUS" if known and year >= 1992 else "SUN"
    name = ALIASES.get(name, name)
    try:
        return COUNTRY_CODES[name]
    except KeyError:
        raise KeyError(f"no country code for {country!r}") from None


def format_codes(codes) -> str:
    """Sorted, de-duplicated codes joined with ', '."""
    return ", ".join(sorted(set(codes)))
