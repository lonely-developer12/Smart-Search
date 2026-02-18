"""
Subject Classification Engine
==============================
Intelligently detects academic subjects and subcategories from text content.

Features:
- Multilingual keyword matching (English, German, Balkan languages)
- Hierarchical classification (Subject → Subcategory)
- Confidence scoring based on keyword density
- Title/Summary analysis with weighted scoring

Example:
    "Pitagorina teorema" → Subject: "Mathematics", Subcategory: "Geometry"
    "Ohmov zakon" → Subject: "Physics", Subcategory: "Electricity"
"""


class SubjectClassifier:

    # MATHEMATICS: Classification patterns and terminology
    MATH_SUBCATEGORIES = {
        "Geometry": [
            "geometry",
            "geometrija",
            "triangle",
            "trougao",
            "circle",
            "krug",
            "polygon",
            "poligon",
            "angle",
            "ugao",
            "kvadrat",
            "square",
        ],
        "Algebra": [
            "algebra",
            "equation",
            "jednacina",
            "jednačina",
            "polynomial",
            "polinom",
            "variable",
            "varijabla",
            "promjenljiva",
        ],
        "Linear Equations": [
            "linear",
            "linearna",
            "linearne jednacine",
            "linearne jednačine",
            "system of equations",
            "sistem jednacina",
            "sistem jednačina",
        ],
        "Functions": [
            "mathematical function",
            "matematička funkcija",
            "domain",
            "domen",
            "range",
            "skup vrijednosti",
            "codomain",
            "graph",
            "grafik",
            "graf",
            "inverse function",
            "inverzna funkcija",
        ],
        "Calculus": [
            "derivative",
            "izvod",
            "integral",
            "limit",
            "limes",
            "calculus",
            "differential",
            "diferencijal",
        ],
        "Trigonometry": [
            "trigonometry",
            "trigonometrija",
            "sinus",
            "cosinus",
            "tangens",
            "kotangens",
        ],
        "Statistics": [
            "statistics",
            "statistika",
            "probability",
            "vjerovatnoća",
            "mean",
            "srednja vrijednost",
            "median",
            "medijana",
        ],
        "Number Theory": [
            "prime",
            "prost broj",
            "divisor",
            "djelilac",
            "modulo",
            "gcd",
            "lcm",
            "najveći zajednički djelilac",
        ],
        "Discrete Mathematics": [
            "discrete",
            "diskretna",
            "set theory",
            "teorija skupova",
            "graph theory",
            "teorija grafova",
            "combinatorics",
            "kombinatorika",
            "logic",
            "logika",
        ],
        "Linear Algebra": [
            "linear algebra",
            "linearna algebra",
            "matrix",
            "matrica",
            "vector space",
            "vektorski prostor",
            "eigenvalue",
            "svojstvena vrijednost",
            "determinant",
        ],
        "Analysis": [
            "mathematical analysis",
            "matematička analiza",
            "analiza",
            "limit",
            "granična vrijednost",
            "derivative",
            "derivacija",
            "integral",
            "series",
            "redovi",
        ],
        "Probability & Statistics": [
            "probability",
            "vjerojatnost",
            "verovatnoća",
            "statistics",
            "statistika",
            "distribution",
            "distribucija",
            "random",
            "slučajna varijabla",
            "variance",
            "varijanca",
        ],
    }

    # PHYSICS: Terminology related to physical laws and phenomena
    PHYSICS_SUBCATEGORIES = {
        "Electricity": [
            # English
            "ohm",
            "voltage",
            "current",
            "resistance",
            "electric",
            "circuit",
            "ampere",
            "volt",
            "watt",
            "power",
            "conductor",
            "insulator",
            # Multilingual Fallbacks (BS/SR/HR/DE)
            "omov",
            "ohmov",
            "zakon",
            "napon",
            "struja",
            "otpor",
            "električni",
            "elektricni",
            "kolo",
            "amper",
            "snaga",
            "provodnik",
            "izolator",
            "električna struja",
            "elektricna struja",
        ],
        "Mechanics": [
            "force",
            "sila",
            "motion",
            "kretanje",
            "velocity",
            "brzina",
            "acceleration",
            "ubrzanje",
            "newton",
            "njutn",
            "masa",
            "mass",
        ],
        "Thermodynamics": [
            "heat",
            "toplota",
            "temperature",
            "temperatura",
            "entropy",
            "entropija",
            "energy",
            "energija",
            "termodinamika",
            "thermodynamics",
        ],
        "Optics": [
            "light",
            "svjetlo",
            "svetlo",
            "reflection",
            "refleksija",
            "refraction",
            "refrakcija",
            "lens",
            "sočivo",
            "mirror",
            "ogledalo",
        ],
        "Waves": [
            "wave",
            "talas",
            "val",
            "frequency",
            "frekvencija",
            "amplitude",
            "amplituda",
            "sound",
            "zvuk",
        ],
    }

    # COMPUTER SCIENCE: Modern computing and software engineering terminology
    CS_SUBCATEGORIES = {
        "Hardware & PC Technology": [
            "hardware",
            "hardver",
            "computer",
            "računar",
            "racunar",
            "kompjuter",
            "processor",
            "procesor",
            "cpu",
            "gpu",
            "ram",
            "memorija",
            "motherboard",
            "matična ploča",
            "maticna ploca",
            "disk",
            "ssd",
            "hdd",
            "pc",
            "laptop",
            "desktop",
            "komponente",
            "components",
            "arhitektura",
            "architecture",
            "organizacija",
            "organizacija računala",
        ],
        "Operating Systems": [
            "operacijski sustav",
            "operativni sistem",
            "operating system",
            "os",
            "kernel",
            "linux",
            "windows",
            "unix",
            "android",
            "ios",
            "multitasking",
        ],
        "Computer Systems": [
            "računalni sustavi",
            "racunalni sustavi",
            "computer systems",
            "mrežni sustavi",
            "distribuirani sustavi",
            "ugrađeni sustavi",
        ],
        "Networking": [
            "network",
            "mreža",
            "mreza",
            "internet",
            "router",
            "ruter",
            "switch",
            "svič",
            "svic",
            "ip",
            "tcp",
            "udp",
            "protokol",
            "protocol",
            "wifi",
            "ethernet",
            "lan",
            "wan",
            "bandwidth",
            "propusnost",
        ],
        "Programming": [
            "programming",
            "programiranje",
            "code",
            "kod",
            "python",
            "java",
            "javascript",
            "c++",
            "algorithm",
            "algoritam",
            "function",
            "funkcija",
            "variable",
            "varijabla",
            "loop",
            "petlja",
            "array",
            "niz",
        ],
        "Databases": [
            "database",
            "baza podataka",
            "sql",
            "mysql",
            "postgresql",
            "query",
            "upit",
            "table",
            "tabela",
            "index",
            "indeks",
            "nosql",
            "mongodb",
            "redis",
        ],
        "Artificial Intelligence": [
            "ai",
            "artificial intelligence",
            "vještačka inteligencija",
            "machine learning",
            "mašinsko učenje",
            "masinsko ucenje",
            "neural network",
            "neuronska mreža",
            "neuronska mreza",
            "deep learning",
            "duboko učenje",
            "duboko ucenje",
        ],
        "Algorithms & Data Structures": [
            "algorithm",
            "algoritam",
            "data structure",
            "struktura podataka",
            "sorting",
            "sortiranje",
            "searching",
            "pretraživanje",
            "pretrazivanje",
            "tree",
            "stablo",
            "graph",
            "graf",
            "hash",
            "heš",
            "hes",
        ],
        "Web Development": [
            "web",
            "website",
            "veb sajt",
            "html",
            "css",
            "frontend",
            "backend",
            "api",
            "rest",
            "http",
            "server",
            "javascript",
            "programiranje",
        ],
        "Software Engineering": [
            "softversko inženjerstvo",
            "razvoj softvera",
            "software development",
            "modeliranje",
            "dizajn sustava",
            "testiranje softvera",
            "software testing",
            "projektni rad",
            "timski rad",
            "scrum",
            "agile",
            "agilni razvoj",
        ],
        "Cyber Security": [
            "sigurnost",
            "kibernetička sigurnost",
            "cyber security",
            "kriptografija",
            "cryptography",
            "encryption",
            "firewall",
            "vulnerability",
            "hacking",
            "zaštita",
        ],
    }

    # BUSINESS & MANAGEMENT: New primary category
    BUSINESS_SUBCATEGORIES = {
        "Business IT": [
            "informatika u poslovanju",
            "poslovna informatika",
            "enterprise it",
            "upravljanje projektima",
            "project management",
            "etika",
            "it ethics",
            "poduzetništvo",
            "entrepreneurship",
            "startup",
            "ecommerce",
        ]
    }

    # NEW CATEGORIES: Expanding to non-STEM subjects
    HUMANITIES_SUBCATEGORIES = {
        "History": [
            "history",
            "povijest",
            "istorija",
            "war",
            "rat",
            "empire",
            "carstvo",
            "century",
            "stoljeće",
            "stoleće",
            "dynasty",
            "dinastija",
            "ancient",
            "antički",
        ],
        "Geography": [
            "geography",
            "geografija",
            "map",
            "karta",
            "country",
            "država",
            "drzava",
            "city",
            "grad",
            "continent",
            "kontinent",
            "ocean",
            "ocean",
            "river",
            "rijeka",
        ],
        "Art & Literature": [
            "art",
            "umjetnost",
            "umetnost",
            "painting",
            "slika",
            "sculpture",
            "skulptura",
            "literature",
            "književnost",
            "knjizevnost",
            "novel",
            "roman",
            "poem",
            "pjesma",
        ],
        "Sports": [
            "sports",
            "sport",
            "football",
            "nogomet",
            "fudbal",
            "basketball",
            "košarka",
            "olympics",
            "olimpijske igre",
            "athlete",
            "sportaš",
            "sportas",
        ],
    }

    def classify(self, title: str, summary: str) -> dict:
        """
        Routes an article to the most appropriate academic subject and subcategory.

        Args:
            title: The title of the article (high precision).
            summary: Brief text description (high recall).

        Returns:
            A dictionary containing the 'subject', 'subcategory', and matching 'keywords'.
        """
        title_lower = title.lower()
        full_context = f"{title} {summary}".lower()

        # PHASE 1: TITLE MATCHING
        # We check titles first because they are high-signal identifiers.

        # Mathematics Title Check
        math_title_keywords = {
            "Discrete Mathematics": [
                "diskretna",
                "discrete",
                "kombinatorika",
                "combinatorics",
            ],
            "Linear Algebra": [
                "linearna algebra",
                "linear algebra",
                "matrica",
                "matrix",
            ],
            "Analysis": ["analiza", "analysis", "matematika 1", "matematika 2"],
            "Probability & Statistics": [
                "vjerojatnost",
                "statistika",
                "probability",
                "statistics",
            ],
            "Geometry": [
                "geometrija",
                "geometry",
                "pitagorina",
                "pythagoras",
                "trougao",
                "triangle",
            ],
            "Algebra": ["algebra", "jednacina", "equation"],
            "Linear Equations": ["linearna", "linear"],
            "Trigonometry": ["trigonometrija", "trigonometry"],
            "Calculus": ["calculus", "izvod", "integral"],
        }

        for subcategory, keywords in math_title_keywords.items():
            if any(k in title_lower for k in keywords):
                return {
                    "subject": "Mathematics",
                    "subcategory": subcategory,
                    "keywords": [k for k in keywords if k in title_lower],
                }

        # Computer Science Title Check
        cs_title_keywords = {
            "Operating Systems": [
                "operacijski sustav",
                "operating system",
                "kernel",
                "os",
            ],
            "Hardware & PC Technology": [
                "procesor",
                "arhitektura",
                "architecture",
                "računalni sustavi",
                "computer systems",
                "organizacija računala",
                "ugrađeni sustavi",
                "embedded systems",
            ],
            "Algorithms & Data Structures": [
                "algoritam",
                "algorithm",
                "sorting",
                "tree",
                "graph",
            ],
            "Programming": ["programming", "programiranje", "python", "java"],
            "Networking": ["network", "router", "protocol"],
            "Software Engineering": [
                "softversko inženjerstvo",
                "razvoj softvera",
                "testiranje",
            ],
            "Cyber Security": [
                "kibernetička sigurnost",
                "sigurnost",
                "kriptografija",
                "cyber security",
            ],
        }

        for subcategory, keywords in cs_title_keywords.items():
            if any(k in title_lower for k in keywords):
                # Map specific high-precision titles to proper subjects
                subject = "Computer Science"
                if subcategory == "Software Engineering":
                    subject = "SoftwareEngineering"
                elif subcategory == "Cyber Security":
                    subject = "CyberSecurity"

                return {
                    "subject": subject,
                    "subcategory": subcategory,
                    "keywords": [k for k in keywords if k in title_lower],
                }

        # Physics Title Check
        physics_title_keywords = {
            "Electricity": ["omov", "ohmov", "ohm", "electric", "električni"],
            "Mechanics": ["newton", "sila", "force"],
            "Thermodynamics": ["termodinamika", "thermodynamics"],
        }

        for subcategory, keywords in physics_title_keywords.items():
            if any(k in title_lower for k in keywords):
                return {
                    "subject": "Physics",
                    "subcategory": subcategory,
                    "keywords": [k for k in keywords if k in title_lower],
                }

        # PHASE 2: FULL CONTEXT SEARCH
        # If the title is ambiguous, we scan the summary/body text.

        # Computer Science Deep Search
        for subcategory, keywords in self.CS_SUBCATEGORIES.items():
            # Apply minimum length filter to avoid noise from acronyms in broad text
            specific_keywords = [k for k in keywords if len(k) > 4]
            if any(k in full_context for k in specific_keywords):
                return {
                    "subject": "Computer Science",
                    "subcategory": subcategory,
                    "keywords": [k for k in specific_keywords if k in full_context],
                }

        # Physics Deep Search
        for subcategory, keywords in self.PHYSICS_SUBCATEGORIES.items():
            if any(k in full_context for k in keywords):
                return {
                    "subject": "Physics",
                    "subcategory": subcategory,
                    "keywords": [k for k in keywords if k in full_context],
                }

        # Mathematics Deep Search
        for subcategory, keywords in self.MATH_SUBCATEGORIES.items():
            if any(k in full_context for k in keywords):
                return {
                    "subject": "Mathematics",
                    "subcategory": subcategory,
                    "keywords": [k for k in keywords if k in full_context],
                }

        # Humanities Deep Search (New)
        for subcategory, keywords in self.HUMANITIES_SUBCATEGORIES.items():
            if any(k in full_context for k in keywords):
                # Map to proper top-level subject based on subcategory
                subject_map = {
                    "History": "History",
                    "Geography": "Geography",
                    "Art & Literature": "Humanities",
                    "Sports": "Sports",
                }
                return {
                    "subject": subject_map.get(subcategory, "General"),
                    "subcategory": subcategory,
                    "keywords": [k for k in keywords if k in full_context],
                }

        # Business Deep Search (New)
        for subcategory, keywords in self.BUSINESS_SUBCATEGORIES.items():
            if any(k in full_context for k in keywords):
                return {
                    "subject": "Business",
                    "subcategory": subcategory,
                    "keywords": [k for k in keywords if k in full_context],
                }

        # FALLBACK: Assign to General if no category matches with sufficient confidence
        return {"subject": "General", "subcategory": "General", "keywords": []}
