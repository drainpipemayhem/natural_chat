"""Places for each language. Countries are weighted roughly by their share of the language's speakers."""

import random

# language -> [(country, weight, [towns and cities])]
PLACES: dict[str, list[tuple[str, float, list[str]]]] = {
    "english": [
        ("USA", 63, [
            "Tulsa, Oklahoma", "Duluth, Minnesota", "El Paso, Texas", "Spokane, Washington",
            "Mobile, Alabama", "Fresno, California", "Rochester, New York",
            "Pittsburgh, Pennsylvania", "Asheville, North Carolina", "Columbus, Ohio",
            "Phoenix, Arizona", "Atlanta, Georgia", "Naperville, Illinois", "Queens, New York",
            "Boise, Idaho", "Dayton, Ohio", "Baton Rouge, Louisiana", "Sacramento, California",
            "Knoxville, Tennessee", "Lubbock, Texas", "Grand Rapids, Michigan",
            "Worcester, Massachusetts", "Tampa, Florida", "Omaha, Nebraska", "Reno, Nevada",
            "Richmond, Virginia", "Gary, Indiana", "Bangor, Maine", "Anchorage, Alaska",
            "San Antonio, Texas", "Madison, Wisconsin", "Jackson, Mississippi",
        ]),
        ("UK", 16, [
            "Leeds, England", "Bristol, England", "Glasgow, Scotland", "Cardiff, Wales",
            "Stoke-on-Trent, England", "Norwich, England", "Belfast, Northern Ireland",
            "Croydon, London, England", "Sunderland, England", "Aberdeen, Scotland",
            "Swindon, England", "Blackpool, England",
        ]),
        ("Canada", 6, [
            "Hamilton, Ontario", "Halifax, Nova Scotia", "Winnipeg, Manitoba",
            "Calgary, Alberta", "Surrey, British Columbia", "Thunder Bay, Ontario",
        ]),
        ("Australia", 6, [
            "Townsville, Queensland", "Wollongong, New South Wales", "Geelong, Victoria",
            "Perth, Western Australia", "Adelaide, South Australia", "Hobart, Tasmania",
        ]),
        ("Ireland", 1.5, ["Cork", "Limerick", "Dublin", "Galway"]),
        ("New Zealand", 1.3, ["Dunedin", "Hamilton", "Auckland", "Palmerston North"]),
        ("South Africa", 1.3, ["Durban", "Cape Town", "Port Elizabeth (Gqeberha)"]),
        ("Jamaica", 0.8, ["Kingston", "Montego Bay"]),
    ],
    "spanish": [
        ("Mexico", 27, [
            "Guadalajara, Jalisco", "Monterrey, Nuevo León", "Puebla", "Mérida, Yucatán",
            "Tijuana, Baja California", "Iztapalapa, Mexico City", "Oaxaca", "Hermosillo, Sonora",
            "Toluca, Estado de México", "León, Guanajuato",
        ]),
        ("Colombia", 10, ["Medellín", "Cali", "Barranquilla", "Bogotá", "Bucaramanga"]),
        ("Spain", 10, ["Valencia", "Sevilla", "Zaragoza", "Madrid (Vallecas)", "Málaga", "Valladolid"]),
        ("Argentina", 9, ["Rosario", "Córdoba", "La Plata", "Mendoza", "Buenos Aires (Flores)"]),
        ("USA", 9, ["Los Angeles, California", "Houston, Texas", "Miami, Florida", "Brownsville, Texas"]),
        ("Peru", 7, ["Arequipa", "Trujillo", "Lima (San Juan de Lurigancho)", "Cusco"]),
        ("Venezuela", 6, ["Maracaibo", "Valencia", "Barquisimeto"]),
        ("Chile", 4, ["Valparaíso", "Concepción", "Santiago (Maipú)", "Antofagasta"]),
        ("Guatemala", 3, ["Guatemala City", "Quetzaltenango"]),
        ("Ecuador", 3, ["Guayaquil", "Quito", "Cuenca"]),
        ("Cuba", 2.5, ["Havana", "Santiago de Cuba"]),
        ("Dominican Republic", 2.3, ["Santo Domingo", "Santiago de los Caballeros"]),
        ("Bolivia", 2, ["Cochabamba", "El Alto", "Santa Cruz de la Sierra"]),
        ("Honduras", 2, ["Tegucigalpa", "San Pedro Sula"]),
        ("Uruguay", 0.7, ["Montevideo", "Salto"]),
    ],
    "portuguese": [
        ("Brazil", 85, [
            "São Paulo (Zona Leste)", "Belo Horizonte", "Recife", "Porto Alegre", "Salvador",
            "Curitiba", "Fortaleza", "Manaus", "Campinas", "Goiânia", "Niterói",
        ]),
        ("Portugal", 4.5, ["Porto", "Lisbon (Amadora)", "Braga", "Coimbra"]),
        ("Angola", 5, ["Luanda", "Benguela"]),
        ("Mozambique", 3, ["Maputo", "Beira"]),
    ],
    "french": [
        ("France", 55, [
            "Lyon", "Marseille", "Lille", "Nantes", "Toulouse", "Strasbourg", "Rennes",
            "Saint-Denis (Paris suburbs)", "Clermont-Ferrand", "Le Havre", "Montpellier",
        ]),
        ("Canada", 7, ["Montréal, Québec", "Québec City, Québec", "Sherbrooke, Québec"]),
        ("Belgium", 4, ["Liège", "Charleroi", "Brussels (Schaerbeek)"]),
        ("Switzerland", 2, ["Geneva", "Lausanne"]),
        ("DR Congo", 4, ["Kinshasa", "Lubumbashi"]),
        ("Ivory Coast", 3, ["Abidjan", "Bouaké"]),
        ("Cameroon", 3, ["Douala", "Yaoundé"]),
        ("Senegal", 2, ["Dakar", "Saint-Louis"]),
    ],
    "german": [
        ("Germany", 80, [
            "Leipzig", "Dortmund", "Hamburg (Wilhelmsburg)", "Stuttgart", "Bremen", "Nuremberg",
            "Cologne", "Rostock", "Freiburg", "Berlin (Neukölln)", "Kassel", "Augsburg",
        ]),
        ("Austria", 9, ["Vienna (Favoriten)", "Graz", "Linz", "Innsbruck"]),
        ("Switzerland", 6, ["Zürich", "Bern", "Basel", "St. Gallen"]),
    ],
    "italian": [
        ("Italy", 97, [
            "Naples", "Turin", "Bologna", "Palermo", "Bari", "Milan (Quarto Oggiaro)", "Verona",
            "Cagliari", "Rome (Centocelle)", "Genoa", "Reggio Calabria", "Padua",
        ]),
        ("Switzerland", 3, ["Lugano", "Bellinzona"]),
    ],
    "dutch": [
        ("Netherlands", 75, ["Rotterdam", "Utrecht", "Groningen", "Eindhoven", "Amsterdam (Noord)", "Tilburg"]),
        ("Belgium", 25, ["Antwerp", "Ghent", "Leuven", "Bruges"]),
    ],
    "polish": [
        ("Poland", 100, ["Łódź", "Kraków", "Wrocław", "Gdańsk", "Poznań", "Lublin", "Białystok", "Warsaw (Praga)"]),
    ],
    "russian": [
        ("Russia", 85, [
            "Yekaterinburg", "Novosibirsk", "Kazan", "Samara", "Saint Petersburg", "Krasnoyarsk",
            "Moscow (Biryulyovo)", "Vladivostok", "Voronezh", "Omsk",
        ]),
        ("Kazakhstan", 8, ["Almaty", "Karaganda"]),
        ("Belarus", 7, ["Minsk", "Gomel"]),
    ],
    "turkish": [
        ("Turkey", 95, ["Istanbul (Bağcılar)", "Izmir", "Ankara", "Bursa", "Konya", "Trabzon", "Antalya", "Gaziantep"]),
        ("Germany", 5, ["Berlin (Kreuzberg)", "Duisburg"]),
    ],
    "arabic": [
        ("Egypt", 25, ["Cairo (Shubra)", "Alexandria", "Mansoura", "Asyut"]),
        ("Algeria", 10, ["Algiers", "Oran", "Constantine"]),
        ("Sudan", 9, ["Khartoum", "Omdurman"]),
        ("Iraq", 9, ["Baghdad", "Basra", "Mosul"]),
        ("Morocco", 8, ["Casablanca", "Fes", "Marrakesh", "Tangier"]),
        ("Saudi Arabia", 8, ["Riyadh", "Jeddah", "Dammam"]),
        ("Yemen", 6, ["Sanaa", "Aden"]),
        ("Syria", 5, ["Aleppo", "Damascus", "Homs"]),
        ("Tunisia", 3, ["Tunis", "Sfax"]),
        ("Jordan", 2.5, ["Amman", "Irbid"]),
        ("Libya", 2, ["Tripoli", "Benghazi"]),
        ("Lebanon", 1.3, ["Beirut", "Tripoli"]),
        ("United Arab Emirates", 1, ["Sharjah", "Al Ain"]),
    ],
    "hindi": [
        ("India", 100, [
            "Lucknow, Uttar Pradesh", "Jaipur, Rajasthan", "Patna, Bihar", "Bhopal, Madhya Pradesh",
            "Kanpur, Uttar Pradesh", "Indore, Madhya Pradesh", "Delhi (Laxmi Nagar)",
            "Varanasi, Uttar Pradesh", "Ranchi, Jharkhand", "Dehradun, Uttarakhand",
        ]),
    ],
    "chinese": [
        ("China", 90, [
            "Chengdu, Sichuan", "Wuhan, Hubei", "Shenyang, Liaoning", "Hangzhou, Zhejiang",
            "Xi'an, Shaanxi", "Zhengzhou, Henan", "Kunming, Yunnan", "Harbin, Heilongjiang",
            "Beijing (Tongzhou)", "Shanghai (Minhang)", "Changsha, Hunan", "Qingdao, Shandong",
        ]),
        ("Taiwan", 6, ["Taichung", "Kaohsiung", "Taipei"]),
        ("Singapore", 2, ["Singapore (Ang Mo Kio)"]),
        ("Malaysia", 2, ["Kuala Lumpur", "Penang"]),
    ],
    "japanese": [
        ("Japan", 100, [
            "Sapporo, Hokkaido", "Fukuoka", "Sendai, Miyagi", "Nagoya, Aichi", "Hiroshima",
            "Osaka (Sakai)", "Kumamoto", "Niigata", "Tokyo (Nerima)", "Kanazawa, Ishikawa",
            "Matsuyama, Ehime", "Saitama",
        ]),
    ],
    "korean": [
        ("South Korea", 100, ["Busan", "Daegu", "Incheon", "Gwangju", "Daejeon", "Seoul (Nowon)", "Suwon", "Jeonju"]),
    ],
    "vietnamese": [
        ("Vietnam", 97, ["Hanoi", "Ho Chi Minh City", "Da Nang", "Hai Phong", "Can Tho", "Hue"]),
        ("USA", 3, ["Garden Grove, California", "Houston, Texas"]),
    ],
    "indonesian": [
        ("Indonesia", 100, ["Surabaya", "Bandung", "Medan", "Yogyakarta", "Makassar", "Jakarta (Bekasi)", "Semarang"]),
    ],
}

ALIASES = {
    "mandarin": "chinese",
    "mandarin chinese": "chinese",
    "brazilian portuguese": "portuguese",
    "bahasa indonesia": "indonesian",
}


def places_for(language: str) -> list[tuple[str, float, list[str]]]:
    key = language.strip().lower()
    return PLACES.get(ALIASES.get(key, key), [])


def pick_place(rng: random.Random, language: str = "English") -> str:
    """A town and country where the language is spoken, or "" if the language isn't listed."""
    countries = places_for(language)
    if not countries:
        return ""
    weights = [weight for _, weight, _ in countries]
    country, _, towns = rng.choices(countries, weights=weights)[0]
    return f"{rng.choice(towns)}, {country}"
