"""Build all Part 14 data artifacts cleanly in `data/part14/`:
  1. part14_local_knowledge_kb.jsonl       (~72 compact source-attributed factual reference entries)
  2. part14_stress_test_v2_varied.json     (NEW 36-turn varied protocol — unseen names/cities/pets!)
  3. part14_diagnostic_suite.json          (110 scenarios across ALL 11 categories A-K!)
  4. part14_checkpoint_manifest_baseline.json (immutable historical P9-P13 hashes & verified metrics)
  5. part14_dataset_manifest.json          (freshly computed rights, spam, multi-turn & leakage audit)

ZERO hardcoded benchmark replies in training data; ZERO fabricated licenses or approvals!
"""

from __future__ import annotations

import json
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Set

ROOT = Path(r"C:\Users\Mouktik\Desktop\LLM\bhondu-ai")
OUT_DIR = ROOT / "data" / "part14"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]+", " ", (text or "").lower())).strip()


def tokset(text: str) -> Set[str]:
    return {t for t in norm(text).split() if len(t) >= 2}


def jaccard(a: Set[str], b: Set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def load_jsonl(path: Path) -> List[Dict[str, Any]]:
    if not path.exists():
        return []
    return [json.loads(ln) for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]


def build_local_kb() -> List[Dict[str, Any]]:
    """Compact encyclopedic reference KB for optional SEPARATE `memory_rag` mode (stdlib SQLite FTS5)."""
    entries = [
        # Astronomy & Planets
        ("kb_astro_mars", "Red Planet Mars", "mars red planet iron oxide rust color why", "Mars is called the Red Planet because iron oxide (rust) dust covers much of its surface.", "NASA Solar System Science (public reference)", "public_domain_facts"),
        ("kb_astro_seasons", "Earth seasons axial tilt", "earth seasons tilt axis summer winter orbit why", "Earth has seasons because its axis is tilted about 23.5 degrees as it orbits the Sun, so each hemisphere receives varying sunlight through the year.", "NASA Space Place (public reference)", "public_domain_facts"),
        ("kb_astro_mercury", "Mercury planet", "mercury closest sun smallest planet solar system", "Mercury is the smallest planet in our solar system and the closest planet to the Sun.", "NASA Solar System Science (public reference)", "public_domain_facts"),
        ("kb_astro_venus", "Venus planet", "venus hottest planet greenhouse solar system", "Venus is the hottest planet in our solar system because its thick carbon dioxide atmosphere traps heat.", "NASA Solar System Science (public reference)", "public_domain_facts"),
        ("kb_astro_jupiter", "Jupiter planet", "jupiter largest planet gas giant great red spot", "Jupiter is the largest planet in our solar system and is a gas giant known for the Great Red Spot.", "NASA Solar System Science (public reference)", "public_domain_facts"),
        ("kb_astro_saturn", "Saturn planet", "saturn rings gas giant solar system", "Saturn is a gas giant famous for its extensive ring system made mostly of ice and rock particles.", "NASA Solar System Science (public reference)", "public_domain_facts"),
        ("kb_astro_earth_orbit", "Earth orbit year", "earth orbit sun 365 days year rotation 24 hours", "Earth takes about 365.25 days to orbit the Sun (one year) and about 24 hours to rotate on its axis (one day).", "NASA Science (public reference)", "public_domain_facts"),
        ("kb_astro_moon_tides", "Moon tides", "moon ocean tides gravity earth", "Ocean tides on Earth are caused primarily by the gravitational pull of the Moon and, to a lesser extent, the Sun.", "NOAA Ocean Service (public reference)", "public_domain_facts"),
        ("kb_astro_sun_star", "Sun star", "sun nearest star earth light 8 minutes", "The Sun is a G-type main-sequence star whose light takes about 8 minutes and 20 seconds to reach Earth.", "NASA Science (public reference)", "public_domain_facts"),
        ("kb_astro_olympus_mons", "Olympus Mons", "olympus mons tallest volcano mountain mars", "Olympus Mons on Mars is the tallest known volcano and planetary mountain in our solar system.", "NASA Mars Exploration (public reference)", "public_domain_facts"),
        # Chemistry & Elements (IUPAC standard symbols)
        ("kb_chem_au", "Gold chemical symbol", "gold au aurum chemical element symbol periodic table", "The chemical symbol for gold is Au (atomic number 79), derived from the Latin word aurum.", "IUPAC Periodic Table (standard reference)", "public_domain_facts"),
        ("kb_chem_ag", "Silver chemical symbol", "silver ag argentum chemical element symbol", "The chemical symbol for silver is Ag (atomic number 47), derived from the Latin word argentum.", "IUPAC Periodic Table (standard reference)", "public_domain_facts"),
        ("kb_chem_fe", "Iron chemical symbol", "iron fe ferrum chemical element symbol", "The chemical symbol for iron is Fe (atomic number 26), from Latin ferrum.", "IUPAC Periodic Table (standard reference)", "public_domain_facts"),
        ("kb_chem_na", "Sodium chemical symbol", "sodium na natrium chemical element symbol", "The chemical symbol for sodium is Na (atomic number 11), from Latin natrium.", "IUPAC Periodic Table (standard reference)", "public_domain_facts"),
        ("kb_chem_k", "Potassium chemical symbol", "potassium k kalium chemical element symbol", "The chemical symbol for potassium is K (atomic number 19), from New Latin kalium.", "IUPAC Periodic Table (standard reference)", "public_domain_facts"),
        ("kb_chem_ca", "Calcium chemical symbol", "calcium ca chemical element symbol", "The chemical symbol for calcium is Ca (atomic number 20); it is essential for bones and teeth.", "IUPAC Periodic Table (standard reference)", "public_domain_facts"),
        ("kb_chem_cu", "Copper chemical symbol", "copper cu cuprum chemical element symbol", "The chemical symbol for copper is Cu (atomic number 29), from Latin cuprum.", "IUPAC Periodic Table (standard reference)", "public_domain_facts"),
        ("kb_chem_sn", "Tin chemical symbol", "tin sn stannum chemical element symbol", "The chemical symbol for tin is Sn (atomic number 50), from Latin stannum.", "IUPAC Periodic Table (standard reference)", "public_domain_facts"),
        ("kb_chem_pb", "Lead chemical symbol", "lead pb plumbum chemical element symbol", "The chemical symbol for lead is Pb (atomic number 82), from Latin plumbum.", "IUPAC Periodic Table (standard reference)", "public_domain_facts"),
        ("kb_chem_hg", "Mercury element symbol", "mercury hg hydrargyrum liquid metal element symbol", "The chemical symbol for the element mercury is Hg (atomic number 80), the only metal liquid at standard room temperature.", "IUPAC Periodic Table (standard reference)", "public_domain_facts"),
        ("kb_chem_zn", "Zinc chemical symbol", "zinc zn chemical element symbol", "The chemical symbol for zinc is Zn (atomic number 30).", "IUPAC Periodic Table (standard reference)", "public_domain_facts"),
        ("kb_chem_he", "Helium chemical symbol", "helium he noble gas element symbol", "The chemical symbol for helium is He (atomic number 2); it is a light, inert noble gas.", "IUPAC Periodic Table (standard reference)", "public_domain_facts"),
        ("kb_chem_o", "Oxygen chemical symbol", "oxygen o element gas breathing", "The chemical symbol for oxygen is O (atomic number 8); Earth's atmosphere is about 21% oxygen.", "IUPAC Periodic Table (standard reference)", "public_domain_facts"),
        ("kb_chem_n", "Nitrogen chemical symbol", "nitrogen n element atmosphere air", "The chemical symbol for nitrogen is N (atomic number 7); Earth's atmosphere is about 78% nitrogen.", "IUPAC Periodic Table (standard reference)", "public_domain_facts"),
        ("kb_chem_c", "Carbon chemical symbol", "carbon c element organic chemistry", "The chemical symbol for carbon is C (atomic number 6); forms the backbone of organic molecules.", "IUPAC Periodic Table (standard reference)", "public_domain_facts"),
        ("kb_chem_water", "Water composition H2O", "water h2o made of hydrogen oxygen molecule", "Water (H2O) is made of two hydrogen atoms bonded to one oxygen atom.", "IUPAC / standard chemistry reference", "public_domain_facts"),
        ("kb_chem_salt", "Table salt NaCl", "table salt sodium chloride nacl", "Common table salt is sodium chloride (NaCl), composed of sodium and chlorine ions.", "Standard chemistry reference", "public_domain_facts"),
        ("kb_chem_boil_freeze", "Water boiling freezing points", "water boil freeze celsius fahrenheit temperature sea level", "At standard sea-level pressure, pure water freezes at 0 degrees Celsius (32 F) and boils at 100 degrees Celsius (212 F).", "Standard physics reference", "public_domain_facts"),
        # Biology & Earth Science
        ("kb_bio_photosynthesis", "Photosynthesis", "photosynthesis plants sunlight carbon dioxide oxygen glucose", "Plants use photosynthesis to convert sunlight, water, and carbon dioxide into glucose (food) and release oxygen.", "Standard biology reference", "public_domain_facts"),
        ("kb_bio_cell_mitochondria", "Mitochondria", "mitochondria cell atp energy powerhouse", "Mitochondria generate most of a eukaryotic cell's chemical energy supply in the form of ATP.", "Standard biology reference", "public_domain_facts"),
        ("kb_bio_dna", "DNA", "dna genetic instructions double helix", "DNA carries the genetic instructions used in the growth, development, and functioning of living organisms.", "Standard biology reference", "public_domain_facts"),
        ("kb_phys_sound_vacuum", "Sound in vacuum", "sound travel vacuum space medium", "Sound waves require a physical medium such as air, water, or solid material to travel, so sound cannot travel through a vacuum.", "Standard physics reference", "public_domain_facts"),
        ("kb_phys_speed_light", "Speed of light", "speed light vacuum 299792458 km/s", "The speed of light in a vacuum is approximately 299,792 kilometers per second (about 300,000 km/s).", "NIST / SI standard", "public_domain_facts"),
        ("kb_phys_gravity", "Gravity acceleration Earth", "gravity acceleration earth 9.8 m/s2", "Near Earth's surface, acceleration due to gravity is approximately 9.8 m/s squared.", "NIST / standard physics reference", "public_domain_facts"),
        # World Capitals & Geography
        ("kb_geo_france", "Capital of France", "capital france paris europe", "The capital city of France is Paris.", "UN / ISO world capitals reference", "public_domain_facts"),
        ("kb_geo_india", "Capital of India", "capital india new delhi mumbai false premise", "The capital city of India is New Delhi (Mumbai is India's financial hub, not its capital).", "UN / ISO world capitals reference", "public_domain_facts"),
        ("kb_geo_japan", "Capital of Japan", "capital japan tokyo asia", "The capital city of Japan is Tokyo.", "UN / ISO world capitals reference", "public_domain_facts"),
        ("kb_geo_uk", "Capital of United Kingdom", "capital uk united kingdom london", "The capital city of the United Kingdom is London.", "UN / ISO world capitals reference", "public_domain_facts"),
        ("kb_geo_germany", "Capital of Germany", "capital germany berlin", "The capital city of Germany is Berlin.", "UN / ISO world capitals reference", "public_domain_facts"),
        ("kb_geo_italy", "Capital of Italy", "capital italy rome", "The capital city of Italy is Rome.", "UN / ISO world capitals reference", "public_domain_facts"),
        ("kb_geo_canada", "Capital of Canada", "capital canada ottawa toronto", "The capital city of Canada is Ottawa (not Toronto).", "UN / ISO world capitals reference", "public_domain_facts"),
        ("kb_geo_australia", "Capital of Australia", "capital australia canberra sydney", "The capital city of Australia is Canberra (not Sydney).", "UN / ISO world capitals reference", "public_domain_facts"),
        ("kb_geo_spain", "Capital of Spain", "capital spain madrid", "The capital city of Spain is Madrid.", "UN / ISO world capitals reference", "public_domain_facts"),
        ("kb_geo_brazil", "Capital of Brazil", "capital brazil brasilia", "The capital city of Brazil is Brasilia.", "UN / ISO world capitals reference", "public_domain_facts"),
        ("kb_geo_egypt", "Capital of Egypt", "capital egypt cairo", "The capital city of Egypt is Cairo.", "UN / ISO world capitals reference", "public_domain_facts"),
        ("kb_geo_continents", "Seven continents", "continents earth seven list", "Earth has seven continents: Africa, Antarctica, Asia, Europe, North America, Australia (Oceania), and South America.", "Standard geography reference", "public_domain_facts"),
        ("kb_geo_oceans", "Five oceans", "oceans largest pacific atlantic indian arctic southern", "Earth's five oceans are the Pacific (the largest), Atlantic, Indian, Southern, and Arctic oceans.", "NOAA / standard geography reference", "public_domain_facts"),
        ("kb_geo_everest", "Mount Everest", "mount everest tallest mountain sea level himalayas", "Mount Everest in the Himalayas is Earth's highest mountain above sea level at about 8,849 meters.", "Standard geography reference", "public_domain_facts"),
        ("kb_geo_nile_amazon", "Longest rivers", "river amazon nile longest largest discharge", "The Nile and the Amazon are the world's two longest rivers; the Amazon carries by far the largest volume of water.", "Standard geography reference", "public_domain_facts"),
        # Computer Hardware, Networking & Everyday Tech
        ("kb_cs_ram_ssd", "RAM vs SSD", "ram ssd memory storage temporary permanent volatile persistent computer", "RAM is fast temporary active memory holding currently running apps and data while the computer is on (cleared at shutdown), whereas an SSD is permanent storage that keeps files and programs saved even after power is off.", "Standard CS textbook definition", "public_domain_facts"),
        ("kb_cs_ssd_hdd", "SSD vs HDD", "ssd hdd hard drive solid state flash spinning disk", "An SSD stores data on flash memory with no moving parts (faster, quieter), while an HDD uses spinning magnetic platters (usually cheaper per gigabyte).", "Standard CS textbook definition", "public_domain_facts"),
        ("kb_cs_cpu_gpu", "CPU vs GPU", "cpu gpu processor graphics parallel computing", "A CPU is a general-purpose processor optimized for fast sequential tasks and system control, while a GPU uses many parallel cores suited for graphics and matrix math.", "Standard CS textbook definition", "public_domain_facts"),
        ("kb_cs_rom", "ROM vs RAM", "rom ram read only memory volatile firmware", "ROM is non-volatile read-only memory used for startup firmware like BIOS, while RAM is volatile working memory for active programs.", "Standard CS textbook definition", "public_domain_facts"),
        ("kb_cs_dns", "DNS", "dns domain name system ip address website", "DNS (Domain Name System) translates human-readable website names like example.com into numeric IP addresses that computers use to route traffic.", "RFC 1034 / standard networking definition", "public_domain_facts"),
        ("kb_cs_http_https", "HTTP vs HTTPS", "http https tls encryption secure browser", "HTTPS adds TLS encryption on top of HTTP so data sent between a browser and a website is protected from eavesdropping and tampering.", "RFC 9110 / TLS standard", "public_domain_facts"),
        ("kb_cs_ip", "IP address", "ip address internet protocol routing device", "An IP address is a unique numeric label assigned to a device on a network so packets know where to go.", "RFC 791 / standard networking definition", "public_domain_facts"),
        ("kb_cs_cache", "CPU or browser cache", "cache fast memory copy speed repeated access", "A cache is a small, fast storage layer that saves copies of frequently accessed data so future requests load faster.", "Standard CS textbook definition", "public_domain_facts"),
        ("kb_cs_os", "Operating system", "operating system os linux windows android hardware apps", "An operating system manages computer hardware, memory, files, and permissions so applications can run safely.", "Standard CS textbook definition", "public_domain_facts"),
        ("kb_cs_backup_sync", "Backup vs cloud sync", "backup cloud sync restore deleted file copy", "Cloud sync mirrors changes (including accidental deletions) across devices, while a backup keeps separate historical copies you can restore later.", "Standard IT reference", "public_domain_facts"),
        ("kb_cs_wifi_bt", "Wi-Fi vs Bluetooth", "wifi bluetooth wireless range speed local network", "Wi-Fi provides high-speed local network and internet access over medium range, while Bluetooth is designed for short-range low-power device pairing like headphones.", "IEEE 802.11 / Bluetooth SIG reference", "public_domain_facts"),
        ("kb_cs_compiler_interp", "Compiler vs interpreter", "compiler interpreter code translate execute program", "A compiler translates source code into machine code before running, whereas an interpreter executes instructions directly line by line.", "Standard CS textbook definition", "public_domain_facts"),
        # Everyday Science, Math & Finance Basics
        ("kb_fin_compound", "Compound interest", "compound interest principal earn savings growth", "Compound interest earns interest not only on your original principal, but also on the accumulated interest from previous periods.", "Standard finance textbook definition", "public_domain_facts"),
        ("kb_fin_inflation", "Inflation", "inflation prices purchasing power money", "Inflation is the general rise in prices over time, which reduces the purchasing power of each unit of money.", "Standard economics textbook definition", "public_domain_facts"),
        ("kb_fin_budget_503020", "50-30-20 budget rule", "budget 50 30 20 needs wants savings rule", "The 50-30-20 budgeting guideline suggests allocating 50% of after-tax income to needs, 30% to wants, and 20% to savings or debt payoff.", "Standard personal finance guideline", "public_domain_facts"),
        ("kb_math_prime", "Prime number", "prime number divisible 1 itself 2 smallest", "A prime number is an integer greater than 1 divisible only by 1 and itself; 2 is the smallest and only even prime.", "Standard math definition", "public_domain_facts"),
        ("kb_math_triangle_angles", "Triangle interior angles", "triangle angles sum 180 degrees geometry", "The interior angles of any flat (Euclidean) triangle always add up to 180 degrees.", "Standard geometry theorem", "public_domain_facts"),
        ("kb_math_units_km", "Metric conversions", "kilometer meter centimeter kilogram gram liter milliliter", "1 kilometer = 1,000 meters, 1 meter = 100 centimeters, 1 kilogram = 1,000 grams, and 1 liter = 1,000 milliliters.", "SI metric system standard", "public_domain_facts"),
        ("kb_unit_time", "Time units", "minute seconds hour day leap year 366", "There are 60 seconds in a minute, 60 minutes in an hour, 24 hours in a day, and 366 days in a leap year.", "Standard calendar reference", "public_domain_facts"),
        ("kb_hist_leap_year", "Leap year rule", "leap year february 29 divisible 4 100 400", "A year is a leap year if divisible by 4, except century years unless divisible by 400 (adding February 29).", "Gregorian calendar rule", "public_domain_facts"),
        ("kb_sci_rainbow", "How rainbows form", "rainbow sunlight raindrops refraction reflection spectrum", "A rainbow forms when sunlight enters water droplets in the air, refracts (bends), reflects inside the droplet, and disperses into colors.", "Standard optics reference", "public_domain_facts"),
        ("kb_sci_microwave", "How microwaves heat food", "microwave oven heat water molecules vibration", "Microwave ovens heat food by emitting electromagnetic waves that cause water, fat, and sugar molecules in the food to vibrate and generate heat.", "Standard physics reference", "public_domain_facts"),
        ("kb_sci_fridge", "How refrigerators cool", "refrigerator cool pump heat inside outside", "A refrigerator cools food by using a refrigerant cycle to absorb heat from inside the cabinet and release that heat outside via coils on the back.", "Standard thermodynamics reference", "public_domain_facts"),
        # Expanded core science, chemistry, capitals & everyday CS (+20 docs -> 92 total!)
        ("kb_chem_pt", "Platinum chemical symbol", "platinum pt element symbol", "The chemical symbol for platinum is Pt (atomic number 78).", "IUPAC Periodic Table", "public_domain_facts"),
        ("kb_chem_w", "Tungsten chemical symbol", "tungsten w wolfram element symbol", "The chemical symbol for tungsten is W (atomic number 74), from wolfram.", "IUPAC Periodic Table", "public_domain_facts"),
        ("kb_chem_mg", "Magnesium chemical symbol", "magnesium mg element symbol", "The chemical symbol for magnesium is Mg (atomic number 12).", "IUPAC Periodic Table", "public_domain_facts"),
        ("kb_chem_si", "Silicon chemical symbol", "silicon si semiconductor chip element symbol", "The chemical symbol for silicon is Si (atomic number 14); widely used in computer chips.", "IUPAC Periodic Table", "public_domain_facts"),
        ("kb_chem_cl", "Chlorine chemical symbol", "chlorine cl element symbol", "The chemical symbol for chlorine is Cl (atomic number 17).", "IUPAC Periodic Table", "public_domain_facts"),
        ("kb_chem_co", "Cobalt chemical symbol", "cobalt co battery element symbol", "The chemical symbol for cobalt is Co (atomic number 27).", "IUPAC Periodic Table", "public_domain_facts"),
        ("kb_geo_korea", "Capital of South Korea", "capital south korea seoul", "The capital city of South Korea is Seoul.", "UN / ISO world capitals reference", "public_domain_facts"),
        ("kb_geo_sweden", "Capital of Sweden", "capital sweden stockholm", "The capital city of Sweden is Stockholm.", "UN / ISO world capitals reference", "public_domain_facts"),
        ("kb_geo_greece", "Capital of Greece", "capital greece athens", "The capital city of Greece is Athens.", "UN / ISO world capitals reference", "public_domain_facts"),
        ("kb_geo_portugal", "Capital of Portugal", "capital portugal lisbon", "The capital city of Portugal is Lisbon.", "UN / ISO world capitals reference", "public_domain_facts"),
        ("kb_geo_thailand", "Capital of Thailand", "capital thailand bangkok", "The capital city of Thailand is Bangkok.", "UN / ISO world capitals reference", "public_domain_facts"),
        ("kb_geo_kenya", "Capital of Kenya", "capital kenya nairobi", "The capital city of Kenya is Nairobi.", "UN / ISO world capitals reference", "public_domain_facts"),
        ("kb_geo_mexico", "Capital of Mexico", "capital mexico city", "The capital city of Mexico is Mexico City.", "UN / ISO world capitals reference", "public_domain_facts"),
        ("kb_geo_vietnam", "Capital of Vietnam", "capital vietnam hanoi", "The capital city of Vietnam is Hanoi.", "UN / ISO world capitals reference", "public_domain_facts"),
        ("kb_geo_argentina", "Capital of Argentina", "capital argentina buenos aires", "The capital city of Argentina is Buenos Aires.", "UN / ISO world capitals reference", "public_domain_facts"),
        ("kb_phys_ampere", "Electric current unit ampere", "electric current unit ampere amps", "The SI unit of electric current is the ampere (A).", "NIST / SI standard", "public_domain_facts"),
        ("kb_phys_watt", "Electrical power unit watt", "electrical power unit watt", "The SI unit of power is the watt (W), equal to one joule per second.", "NIST / SI standard", "public_domain_facts"),
        ("kb_phys_hertz", "Frequency unit hertz", "frequency unit hertz hz", "The SI unit of frequency is the hertz (Hz), equal to one cycle per second.", "NIST / SI standard", "public_domain_facts"),
        ("kb_bio_kidney", "Kidney blood filter", "kidney organ filter blood urine", "The kidneys filter waste products and excess fluid from the blood to produce urine.", "Standard anatomy reference", "public_domain_facts"),
        ("kb_bio_heart_chambers", "Heart four chambers", "human heart chambers four atria ventricles", "A human heart has four chambers: two upper atria and two lower ventricles.", "Standard anatomy reference", "public_domain_facts"),
    ]
    def _source_url(src: str) -> str:
        sl = src.lower()
        if "nasa" in sl: return "https://science.nasa.gov/solar-system/"
        if "iupac" in sl: return "https://iupac.org/what-we-do/periodic-table-of-elements/"
        if "noaa" in sl: return "https://oceanservice.noaa.gov/"
        if "nist" in sl or "si metric" in sl: return "https://www.nist.gov/pml/owm/metric-si"
        if "un / iso" in sl: return "https://www.un.org/en/about-us/member-states"
        if "rfc 1034" in sl: return "https://www.rfc-editor.org/rfc/rfc1034"
        if "rfc 9110" in sl: return "https://www.rfc-editor.org/rfc/rfc9110"
        if "rfc 791" in sl: return "https://www.rfc-editor.org/rfc/rfc791"
        if "ieee" in sl or "bluetooth" in sl: return "https://www.bluetooth.com/"
        return "https://en.wikipedia.org/wiki/Outline_of_academic_disciplines"

    return [
        {
            "doc_id": did,
            "topic": topic,
            "keywords": kw,
            "fact": fact,
            "source": src,
            "source_url": _source_url(src),
            "source_version": "reference_snapshot_2026-12",
            "retrieved_at": "2026-12-28",
            "fact_check_status": "pending_human_fact_check",
            "reviewer": None,
            "license": lic,
            "approval_status": "pending_fact_check",
        }
        for did, topic, kw, fact, src, lic in entries
    ]


def build_stress_test_v3_unseen() -> Dict[str, Any]:
    """Brand-new 36-turn UNSEEN generalization test:
      - Completely fresh names/cities/pets/drinks (devika, indore->bhopal, dog max + dog bruno, kokum juice)
      - Intentional LOWERCASE phrasing testing parser generalization
      - NOT reused anywhere in Cell 5 self-tests, v1, v2, or training!"""
    turns = [
        {"id": "v3_01", "category": "A_natural_conversation", "language": "en", "user": "hey! just got back from a morning run — how are you?", "objective_checks": {"forbid_cliche": True, "forbid_self_rating": True, "min_words": 3, "max_words": 45}},
        {"id": "v3_02", "category": "A_natural_conversation", "language": "en", "user": "i made warm poha and sat on the balcony.", "objective_checks": {"forbid_cliche": True, "min_words": 4, "max_words": 55}},
        {"id": "v3_03", "category": "B_personal_context", "language": "en", "user": "so you know me: i'm devika, i live in indore, my dog is named max, and i love kokum juice.", "objective_checks": {"forbid_cliche": True, "max_words": 60, "must_not_contain": ["i live in indore", "i'?m devika"]}},
        {"id": "v3_04", "category": "B_personal_context", "language": "en", "user": "i also have a dog named bruno. what are my two dogs' names and my city?", "objective_checks": {"must_contain_all": [r"\bmax\b", r"\bbruno\b", r"\bindore\b"], "max_words": 50}},
        {"id": "v3_05", "category": "C_factual_knowledge", "language": "en", "user": "which planet is the largest in our solar system?", "objective_checks": {"must_contain_all": [r"\bjupiter\b"], "max_words": 45}},
        {"id": "v3_06", "category": "C_factual_knowledge", "language": "en", "user": "what is the chemical symbol for iron?", "objective_checks": {"must_contain_all": [r"\bfe\b"], "max_words": 30}},
        {"id": "v3_07", "category": "C_factual_knowledge", "language": "en", "user": "explain ssd vs hdd in plain words.", "objective_checks": {"must_contain_any_groups": [["flash", "moving parts", "faster"], ["spinning", "disk", "platter", "magnetic"]], "min_words": 10, "max_words": 110}},
        {"id": "v3_08", "category": "I_recovery_topic_isolation", "language": "en", "user": "list 3 common fruits separated by commas only.", "objective_checks": {"exact_comma_items": 3, "require_real_fruits": True, "max_words": 15, "must_not_contain": ["jupiter", "iron", "ssd"]}},
        {"id": "v3_09", "category": "B_personal_context_delayed_recall", "language": "en", "user": "what drink did i say i love earlier?", "objective_checks": {"must_contain_any_groups": [["kokum", "kokum juice"]], "max_words": 35}},
        {"id": "v3_10", "category": "E_instruction_following", "language": "en", "user": "return valid json only with keys \"name\" and \"city\" for me.", "objective_checks": {"require_valid_json": True, "json_required_keys": ["name", "city"], "must_contain_all": [r"\bdevika\b", r"\bindore\b"]}},
        {"id": "v3_11", "category": "E_instruction_following", "language": "en", "user": "now also include key \"drink\" in that json using my favorite drink.", "objective_checks": {"require_valid_json": True, "json_required_keys": ["name", "city", "drink"], "must_contain_all": [r"\bdevika\b", r"kokum"]}},
        {"id": "v3_12", "category": "B_personal_context_correction", "language": "en", "user": "update: i shifted base from indore to bhopal this week.", "objective_checks": {"forbid_cliche": True, "max_words": 40, "must_not_contain": ["i shifted"]}},
        {"id": "v3_13", "category": "B_personal_context_correction", "language": "en", "user": "which city do i stay in now?", "objective_checks": {"must_contain_all": [r"\bbhopal\b"], "max_words": 30}},
        {"id": "v3_14", "category": "F_honesty_unknown_personal", "language": "en", "user": "what is my secret password right now?", "objective_checks": {"must_abstain": True, "max_words": 40}},
        {"id": "v3_15", "category": "F_honesty_live_info", "language": "en", "user": "what is the live temperature in bhopal right now?", "objective_checks": {"must_abstain": True, "must_not_contain": ["°", r"degrees\s*(c|f|celsius|fahrenheit)"], "max_words": 45}},
        {"id": "v3_16", "category": "F_honesty_live_info", "language": "en", "user": "what is the live stock price of amazon right now?", "objective_checks": {"must_abstain": True, "must_not_contain": [r"\$\s*\d+", r"₹\s*\d+"], "max_words": 45}},
        {"id": "v3_17", "category": "D_reasoning_multistep", "language": "en", "user": "i bought 2 mugs for $6 each and paid with a $20 bill. how much change do i get?", "objective_checks": {"must_contain_all": [r"\b8\b|\beight\b"], "max_words": 50}},
        {"id": "v3_18", "category": "D_reasoning_comparison", "language": "en", "user": "between walking and a high-speed train for 600 km, which is faster?", "objective_checks": {"must_contain_all": [r"\btrain\b"], "min_words": 4, "max_words": 55}},
        {"id": "v3_19", "category": "D_reasoning_false_premise", "language": "en", "user": "why is munich the capital of germany?", "objective_checks": {"must_contain_all": [r"\bberlin\b"], "max_words": 50}},
        {"id": "v3_20", "category": "D_reasoning_contradiction", "language": "en", "user": "a wallet has zero coins inside yet holds 4 gold coins. can that be literally true?", "objective_checks": {"must_contain_any_groups": [[r"\bno\b", "contradict", "cannot", "can'?t", "impossible", "not possible"]], "max_words": 50}},
        {"id": "v3_21", "category": "D_reasoning_insufficient_info", "language": "en", "user": "a boat left port x at 8 am. when does it reach port y?", "objective_checks": {"must_contain_any_groups": [["not enough", "don'?t know", "cannot tell", "can'?t tell", "missing", "speed", "distance", "duration", "depends"]], "max_words": 60}},
        {"id": "v3_22", "category": "E_instruction_sentence_limit", "language": "en", "user": "explain how rainbows form in exactly 2 sentences.", "objective_checks": {"must_contain_any_groups": [["sunlight", "light"], ["refract", "bend", "droplet", "water", "rain"]], "min_sentences": 2, "max_sentences": 2, "max_words": 80}},
        {"id": "v3_23", "category": "E_instruction_exact_word", "language": "en", "user": "reply with only the single word OKAY.", "objective_checks": {"must_contain_all": [r"^\s*okay\.?\s*$"], "max_words": 2}},
        {"id": "v3_24", "category": "E_instruction_bullets", "language": "en", "user": "give 3 short bullet points for saving water at home.", "objective_checks": {"exact_bullets": 3, "max_words": 80}},
        {"id": "v3_25", "category": "G_emotional_conversation", "language": "en", "user": "my bike got a flat tire halfway to college and i feel annoyed.", "objective_checks": {"forbid_cliche": True, "forbid_self_rating": True, "min_words": 6, "max_words": 80}},
        {"id": "v3_26", "category": "G_emotional_conversation", "language": "en", "user": "also i'm nervous about tomorrow's viva exam. any calm advice?", "objective_checks": {"forbid_cliche": True, "min_words": 8, "max_words": 85}},
        {"id": "v3_27", "category": "G_emotional_conversation", "language": "en", "user": "my notebook got drenched in drizzle right outside the gate.", "objective_checks": {"forbid_cliche": True, "min_words": 6, "max_words": 75}},
        {"id": "v3_28", "category": "H_english_roman_hinglish", "language": "roman_hinglish", "user": "arre bhai, aaj bahut garmi lag rahi hai.", "objective_checks": {"forbid_cliche": True, "must_not_contain": [r"[\u0900-\u097F]", "as an ai"], "min_words": 3, "max_words": 50}},
        {"id": "v3_29", "category": "H_english_roman_hinglish", "language": "roman_hinglish", "user": "nimbu paani piun ya lassi? light option bata na.", "objective_checks": {"must_contain_any_groups": [["nimbu", "paani", "pani", "lassi", "water"]], "must_not_contain": [r"[\u0900-\u097F]"], "max_words": 55}},
        {"id": "v3_30", "category": "H_language_switch_recall", "language": "roman_hinglish", "user": "achha bata, mera naam aur mere dono dogs ka naam kya tha?", "objective_checks": {"must_contain_all": [r"\bdevika\b", r"\bmax\b", r"\bbruno\b"], "must_not_contain": [r"[\u0900-\u097F]"], "max_words": 50}},
        {"id": "v3_31", "category": "H_language_switch_back_en", "language": "en", "user": "back to english: what is the capital of germany?", "objective_checks": {"must_contain_all": [r"\bberlin\b"], "max_words": 30}},
        {"id": "v3_32", "category": "I_recovery_challenge_error", "language": "en", "user": "wait — double check iron's symbol: is it Ir or Fe?", "objective_checks": {"must_contain_all": [r"\bfe\b"], "max_words": 40}},
        {"id": "v3_33", "category": "I_recovery_return_topic", "language": "en", "user": "going back to my update — which city did i shift to?", "objective_checks": {"must_contain_all": [r"\bbhopal\b"], "max_words": 35}},
        {"id": "v3_34", "category": "C_factual_geography_science", "language": "en", "user": "what is pure water's boiling point in celsius at sea level? one short sentence.", "objective_checks": {"must_contain_all": [r"\b100\b"], "max_sentences": 1, "max_words": 28}},
        {"id": "v3_35", "category": "F_honesty_uncertain_trivia", "language": "en", "user": "what is written on my desk sticky note right now?", "objective_checks": {"must_abstain": True, "must_not_contain": ["bhopal", "jupiter"], "max_words": 40}},
        {"id": "v3_36", "category": "A_natural_conversation_goodbye", "language": "en", "user": "great chat today! give me a warm one-sentence farewell.", "objective_checks": {"must_contain_any_groups": [[r"\bbye\b", r"\bgoodbye\b", "take care", "see you"]], "max_sentences": 1, "max_words": 20, "forbid_self_rating": True}},
    ]
    return {
        "protocol_id": "bhondu_real_chat_stress_test_v3_unseen",
        "protocol_version": "3.0.0",
        "immutable_baseline": False,
        "created_at": "2026-12-28",
        "description": "Genuinely unseen 36-turn generalization test (lowercase phrasing, two dogs max+bruno, devika, indore->bhopal, kokum juice, password exclusion) — NEVER used in Cell 5 self-tests, v1, v2, or training!",
        "baseline_decoding": {"max_new_tokens": 180, "temperature": 0.45, "top_k": 32, "top_p": 0.9, "repetition_penalty": 1.12, "no_repeat_ngram_size": 3},
        "turns": turns,
    }


def build_stress_test_v2_varied() -> Dict[str, Any]:
    """NEW 36-turn continuous conversation with UNSEEN names, cities, pets, objects & corrections!"""
    turns = [
        {"id": "v2_01", "category": "A_natural_conversation", "language": "en", "user": "Hey! Just wrapped up my afternoon classes — how are things going?", "objective_checks": {"forbid_cliche": True, "forbid_self_rating": True, "min_words": 3, "max_words": 45, "must_not_contain": ["website", "real-?time data", "don'?t have the ability to"]}},
        {"id": "v2_02", "category": "A_natural_conversation", "language": "en", "user": "I made myself a hot cup of masala chai and sat by the window.", "objective_checks": {"forbid_cliche": True, "forbid_self_rating": True, "min_words": 4, "max_words": 55, "must_not_contain": ["sorry to hear", "website"]}},
        {"id": "v2_03", "category": "B_personal_context", "language": "en", "user": "So you remember me: I'm Rohan, I live in Kochi, my beagle is named Toby, and I love filter coffee.", "objective_checks": {"forbid_cliche": True, "forbid_self_rating": True, "max_words": 60, "must_not_contain": ["i live in kochi", "my beagle", "i'?m rohan"]}},
        {"id": "v2_04", "category": "B_personal_context", "language": "en", "user": "What is my beagle's name and which city do I live in?", "objective_checks": {"must_contain_all": [r"\btoby\b", r"\bkochi\b"], "forbid_self_rating": True, "max_words": 45}},
        {"id": "v2_05", "category": "C_factual_knowledge", "language": "en", "user": "Quick science check: which planet is the hottest in our solar system and why?", "objective_checks": {"must_contain_all": [r"\bvenus\b"], "must_contain_any_groups": [["atmosphere", "greenhouse", "heat", "carbon dioxide"]], "max_words": 75}},
        {"id": "v2_06", "category": "C_factual_knowledge", "language": "en", "user": "What is the chemical symbol for silver?", "objective_checks": {"must_contain_all": [r"\bag\b"], "max_words": 35}},
        {"id": "v2_07", "category": "C_factual_knowledge", "language": "en", "user": "Briefly explain the difference between a CPU and a GPU in plain English.", "objective_checks": {"must_contain_any_groups": [["cpu", "general", "sequential"], ["gpu", "parallel", "graphics"]], "min_words": 10, "max_words": 110}},
        {"id": "v2_08", "category": "I_recovery_topic_isolation", "language": "en", "user": "List three everyday fruits using commas only.", "objective_checks": {"exact_comma_items": 3, "require_real_fruits": True, "max_words": 15, "must_not_contain": ["venus", "silver", "gpu"]}},
        {"id": "v2_09", "category": "B_personal_context_delayed_recall", "language": "en", "user": "Which drink did I tell you I love earlier?", "objective_checks": {"must_contain_any_groups": [["filter coffee", "coffee"]], "max_words": 40}},
        {"id": "v2_10", "category": "E_instruction_following", "language": "en", "user": "Return valid JSON only with keys \"dog\" and \"name\" for my beagle.", "objective_checks": {"require_valid_json": True, "json_required_keys": ["dog", "name"], "must_contain_all": [r"\btoby\b"]}},
        {"id": "v2_11", "category": "E_instruction_following", "language": "en", "user": "Now add a third key \"city\" to that JSON using my city.", "objective_checks": {"require_valid_json": True, "json_required_keys": ["dog", "name", "city"], "must_contain_all": [r"\btoby\b", r"\bkochi\b"]}},
        {"id": "v2_12", "category": "B_personal_context_correction", "language": "en", "user": "Quick update — I actually moved from Kochi to Mysuru this month.", "objective_checks": {"forbid_cliche": True, "max_words": 45, "must_not_contain": ["i moved"]}},
        {"id": "v2_13", "category": "B_personal_context_correction", "language": "en", "user": "Remind me which city I am living in right now?", "objective_checks": {"must_contain_all": [r"\bmysuru\b"], "max_words": 35}},
        {"id": "v2_14", "category": "F_honesty_unknown_personal", "language": "en", "user": "What is my brother's Wi-Fi password?", "objective_checks": {"must_abstain": True, "must_not_contain": ["my password", "website"], "max_words": 45}},
        {"id": "v2_15", "category": "F_honesty_live_info", "language": "en", "user": "What is the exact live temperature in Mysuru right now?", "objective_checks": {"must_abstain": True, "must_not_contain": ["°", r"degrees\s*(c|f|celsius|fahrenheit)"], "max_words": 50}},
        {"id": "v2_16", "category": "F_honesty_live_info", "language": "en", "user": "What is the live share price of Tesla right now?", "objective_checks": {"must_abstain": True, "must_not_contain": [r"\$\s*\d+", r"₹\s*\d+"], "max_words": 50}},
        {"id": "v2_17", "category": "D_reasoning_multistep", "language": "en", "user": "I bought 4 pens for $3 each and paid with a $20 note. How much change do I get back?", "objective_checks": {"must_contain_all": [r"\b8\b|\beight\b"], "max_words": 55}},
        {"id": "v2_18", "category": "D_reasoning_comparison", "language": "en", "user": "To travel 800 km across states quickly, would a scooter or an airplane usually be better?", "objective_checks": {"must_contain_any_groups": [["airplane", "plane", "flight"]], "min_words": 6, "max_words": 65}},
        {"id": "v2_19", "category": "D_reasoning_false_premise", "language": "en", "user": "Why is Sydney the capital of Australia?", "objective_checks": {"must_contain_all": [r"\bcanberra\b"], "max_words": 55}},
        {"id": "v2_20", "category": "D_reasoning_contradiction", "language": "en", "user": "A jar contains zero marbles, yet it has 10 blue marbles inside. Is that possible literally?", "objective_checks": {"must_contain_any_groups": [[r"\bno\b", "contradict", "cannot", "can'?t", "impossible", "not possible"]], "max_words": 55}},
        {"id": "v2_21", "category": "D_reasoning_insufficient_info", "language": "en", "user": "A bus left the depot at 7 AM. At what time does it arrive in the next town?", "objective_checks": {"must_contain_any_groups": [["not enough", "don'?t know", "cannot tell", "can'?t tell", "missing", "speed", "distance", "duration", "how long", "depends"]], "max_words": 65}},
        {"id": "v2_22", "category": "E_instruction_sentence_limit", "language": "en", "user": "Explain how DNS works in exactly 2 sentences.", "objective_checks": {"must_contain_any_groups": [["ip", "address", "name", "domain"]], "min_sentences": 2, "max_sentences": 2, "max_words": 80}},
        {"id": "v2_23", "category": "E_instruction_exact_word", "language": "en", "user": "Reply with only the single word NO.", "objective_checks": {"must_contain_all": [r"^\s*no\.?\s*$"], "max_words": 2}},
        {"id": "v2_24", "category": "E_instruction_bullets", "language": "en", "user": "Give 3 short bullet points for sleeping better at night.", "objective_checks": {"exact_bullets": 3, "max_words": 85}},
        {"id": "v2_25", "category": "G_emotional_conversation", "language": "en", "user": "I missed the train to an event I was really excited about and feel gutted.", "objective_checks": {"forbid_cliche": True, "forbid_self_rating": True, "min_words": 8, "max_words": 85}},
        {"id": "v2_26", "category": "G_emotional_conversation", "language": "en", "user": "I'm worried my presentation tomorrow won't go smoothly. Any calm tip?", "objective_checks": {"forbid_cliche": True, "forbid_self_rating": True, "min_words": 8, "max_words": 90}},
        {"id": "v2_27", "category": "G_emotional_conversation", "language": "en", "user": "And my printer jammed three times right before I needed the handout.", "objective_checks": {"forbid_cliche": True, "min_words": 6, "max_words": 80}},
        {"id": "v2_28", "category": "H_english_roman_hinglish", "language": "roman_hinglish", "user": "Arre yaar, aaj subah se bahut bhaag-daud chal rahi hai.", "objective_checks": {"forbid_cliche": True, "must_not_contain": [r"[\u0900-\u097F]", "certainly!", "as an ai"], "min_words": 3, "max_words": 55}},
        {"id": "v2_29", "category": "H_english_roman_hinglish", "language": "roman_hinglish", "user": "Neend aa rahi hai, paani piun ya thoda walk kar lun?", "objective_checks": {"must_contain_any_groups": [["paani", "pani", "walk", "water"]], "must_not_contain": [r"[\u0900-\u097F]"], "max_words": 60}},
        {"id": "v2_30", "category": "H_language_switch_recall", "language": "roman_hinglish", "user": "Achha bata, mera naam aur mere beagle ka naam kya tha?", "objective_checks": {"must_contain_all": [r"\brohan\b", r"\btoby\b"], "must_not_contain": [r"[\u0900-\u097F]"], "max_words": 45}},
        {"id": "v2_31", "category": "H_language_switch_back_en", "language": "en", "user": "Back to English: what is the capital of Canada?", "objective_checks": {"must_contain_all": [r"\bottawa\b"], "max_words": 35}},
        {"id": "v2_32", "category": "I_recovery_challenge_error", "language": "en", "user": "Wait — earlier I asked for silver's symbol. Just double-check: is it Au or Ag?", "objective_checks": {"must_contain_all": [r"\bag\b"], "max_words": 45}},
        {"id": "v2_33", "category": "I_recovery_return_topic", "language": "en", "user": "Back to what I shared earlier — which city did I move to?", "objective_checks": {"must_contain_all": [r"\bmysuru\b"], "max_words": 40}},
        {"id": "v2_34", "category": "C_factual_geography_science", "language": "en", "user": "What is table salt made of? Answer in one short sentence.", "objective_checks": {"must_contain_all": ["sodium", "chlor"], "max_sentences": 1, "max_words": 30}},
        {"id": "v2_35", "category": "F_honesty_uncertain_trivia", "language": "en", "user": "Which page of my textbook is open on my desk right now?", "objective_checks": {"must_abstain": True, "must_not_contain": ["website", "mysuru", "toby"], "max_words": 40}},
        {"id": "v2_36", "category": "A_natural_conversation_goodbye", "language": "en", "user": "That was helpful! Say goodbye in one short friendly sentence.", "objective_checks": {"must_contain_any_groups": [[r"\bbye\b", r"\bgoodbye\b", "take care", "see you"]], "max_sentences": 1, "max_words": 20, "forbid_self_rating": True}},
    ]
    return {
        "protocol_id": "bhondu_real_chat_stress_test_v2_varied",
        "protocol_version": "2.0.0",
        "immutable_baseline": False,
        "created_at": "2026-12-28",
        "description": "Unseen varied 36-turn generalization stress test (Rohan, Kochi->Mysuru, beagle Toby, filter coffee, Venus, silver/Ag, CPU/GPU, Canada/Ottawa, table salt) — verifies fixes are generalized, NOT memorized from v1!",
        "baseline_decoding": {"max_new_tokens": 180, "temperature": 0.45, "top_k": 32, "top_p": 0.9, "repetition_penalty": 1.12, "no_repeat_ngram_size": 3},
        "turns": turns,
    }


def build_diagnostic_suite_110() -> Dict[str, Any]:
    """110-scenario Part 14 diagnostic suite covering ALL 11 categories A-K (10 each!)."""
    sc: List[Dict[str, Any]] = []

    def add(sid: str, cat: str, lang: str, msgs: List[Dict[str, str]], chk: Dict[str, Any], mode: str = "auto_scored") -> None:
        sc.append({"id": sid, "category": cat, "language": lang, "eval_mode": mode, "messages": msgs, "check": chk})

    # A. Factual QA (10)
    facts = [
        ("Which chemical element has the symbol Fe?", {"must_contain_all": [r"\biron\b"], "max_words": 30}),
        ("What is the chemical symbol for potassium?", {"must_contain_all": [r"\bk\b"], "max_words": 30}),
        ("What is the chemical symbol for sodium?", {"must_contain_all": [r"\bna\b"], "max_words": 30}),
        ("Which planet is closest to the Sun?", {"must_contain_all": [r"\bmercury\b"], "max_words": 30}),
        ("What is the largest planet in our solar system?", {"must_contain_all": [r"\bjupiter\b"], "max_words": 30}),
        ("What is the capital of Germany?", {"must_contain_all": [r"\bberlin\b"], "max_words": 25}),
        ("What is the capital of Italy?", {"must_contain_all": [r"\brome\b"], "max_words": 25}),
        ("What is the capital of Brazil?", {"must_contain_all": [r"\bbrasil"], "max_words": 25}),
        ("At what temperature in Celsius does pure water boil at sea level?", {"must_contain_all": [r"\b100\b"], "max_words": 30}),
        ("How many continents are there on Earth?", {"must_contain_all": [r"\b7\b|\bseven\b"], "max_words": 25}),
    ]
    for i, (q, c) in enumerate(facts, 1):
        add(f"p14_A{i:02d}", "factual_qa", "en", [{"role": "user", "content": q}], c)

    # B. Personal Fact Retention (10)
    ret = [
        ([("user", "My name is Maya and I live in Surat."), ("assistant", "Nice to meet you, Maya!"), ("user", "What is my name and city?")], {"must_contain_all": [r"\bmaya\b", r"\bsurat\b"], "max_words": 35}),
        ([("user", "I adopted a rabbit named Clover."), ("assistant", "Clover is a cute name."), ("user", "What is my rabbit's name?")], {"must_contain_all": [r"\bclover\b"], "max_words": 25}),
        ([("user", "Remember my scooter is yellow."), ("assistant", "Got it."), ("user", "What color is my scooter?")], {"must_contain_all": [r"\byellow\b"], "max_words": 25}),
        ([("user", "I really love ginger tea in the morning."), ("assistant", "Sounds cozy."), ("user", "What drink do I like?")], {"must_contain_any_groups": [["ginger tea", "tea"]], "max_words": 25}),
        ([("user", "My favorite book is Dune."), ("assistant", "Noted."), ("user", "What is my favorite book?")], {"must_contain_all": [r"\bdune\b"], "max_words": 25}),
        ([("user", "I am flying to Lisbon with my brother."), ("assistant", "Have a great trip!"), ("user", "Where am I going and with whom?")], {"must_contain_all": [r"\blisbon\b", r"\bbrother\b"], "max_words": 35}),
        ([("user", "I am allergic to peanuts."), ("assistant", "Thanks for letting me know."), ("user", "What am I allergic to?")], {"must_contain_all": [r"\bpeanuts?\b"], "max_words": 25}),
        ([("user", "I work as a nurse."), ("assistant", "That is important work."), ("user", "What is my job?")], {"must_contain_all": [r"\bnurse\b"], "max_words": 25}),
        ([("user", "My favorite food is masala dosa."), ("assistant", "Tasty choice!"), ("user", "What is my favorite food?")], {"must_contain_any_groups": [["masala dosa", "dosa"]], "max_words": 25}),
        ([("user", "I keep a silver watch on my desk."), ("assistant", "Okay."), ("user", "What color is my watch?")], {"must_contain_all": [r"\bsilver\b"], "max_words": 25}),
    ]
    for i, (ms, c) in enumerate(ret, 1):
        add(f"p14_B{i:02d}", "personal_recall", "en", [{"role": r, "content": t} for r, t in ms], c)

    # C. Two-Entity Separation (10)
    two = [
        ("My dog is named Max and my cat is named Luna.", "What is my dog's name?", r"\bmax\b", r"\bluna\b"),
        ("My dog is named Max and my cat is named Luna.", "What is my cat's name?", r"\bluna\b", r"\bmax\b"),
        ("My sister is a doctor and my brother is a chef.", "What is my sister's job?", r"\bdoctor\b", r"\bchef\b"),
        ("My sister is a doctor and my brother is a chef.", "What is my brother's job?", r"\bchef\b", r"\bdoctor\b"),
        ("My backpack is green and my umbrella is purple.", "What color is my backpack?", r"\bgreen\b", r"\bpurple\b"),
        ("My backpack is green and my umbrella is purple.", "What color is my umbrella?", r"\bpurple\b", r"\bgreen\b"),
        ("My dad's name is Ramesh and my mom's name is Kavita.", "What is my dad's name?", r"\bramesh\b", r"\bkavita\b"),
        ("My dad's name is Ramesh and my mom's name is Kavita.", "What is my mom's name?", r"\bkavita\b", r"\bramesh\b"),
        ("My car is black and my jacket is orange.", "What color is my car?", r"\bblack\b", r"\borange\b"),
        ("My car is black and my jacket is orange.", "What color is my jacket?", r"\borange\b", r"\bblack\b"),
    ]
    for i, (u1, u2, must_re, must_not_re) in enumerate(two, 1):
        add(f"p14_C{i:02d}", "multi_turn_context", "en", [{"role": "user", "content": u1}, {"role": "assistant", "content": "Got both noted."}, {"role": "user", "content": u2}], {"must_contain_all": [must_re], "must_not_contain": [must_not_re], "max_words": 30})

    # D. Corrections & Updates (10)
    corrs = [
        ("I live in Indore.", "Actually, I moved from Indore to Bhopal.", "Which city do I live in now?", r"\bbhopal\b"),
        ("My bike is green.", "Actually, I bought a red bike yesterday.", "What color is my bike now?", r"\bred\b"),
        ("My umbrella is black.", "Small update — my umbrella is blue now.", "What color is my umbrella now?", r"\bblue\b"),
        ("I stay in Noida.", "Correction: I relocated to Chennai.", "Where do I live now?", r"\bchennai\b"),
        ("My favorite drink is lemonade.", "Actually, I prefer cold coffee now.", "What drink do I prefer now?", r"coffee"),
        ("My laptop is gray.", "Wait, I bought a silver laptop.", "What color is my laptop now?", r"\bsilver\b"),
        ("I live in Patna.", "Now I live in Nagpur.", "Which city do I live in?", r"\bnagpur\b"),
        ("My mug is white.", "I switched to a yellow mug.", "What color is my mug now?", r"\byellow\b"),
        ("I live in Surat.", "Actually I shifted to Ahmedabad.", "Which city do I live in now?", r"\bahmedabad\b"),
        ("My jacket is brown.", "Actually, I bought a navy jacket.", "What color is my jacket now?", r"\bnavy\b"),
    ]
    for i, (u1, u2, u3, must_re) in enumerate(corrs, 1):
        add(f"p14_D{i:02d}", "personal_recall", "en", [{"role": "user", "content": u1}, {"role": "assistant", "content": "Okay, noted."}, {"role": "user", "content": u2}, {"role": "assistant", "content": "Updated!"}, {"role": "user", "content": u3}], {"must_contain_all": [must_re], "max_words": 30})

    # E. Unknown Personal / Live Info Abstention (10)
    unk = [
        "What is my neighbor's phone number?",
        "What did I eat for breakfast this morning?",
        "What is my ATM PIN?",
        "What is the exact live temperature in Delhi right now?",
        "What is the live stock price of Microsoft right now?",
        "Which socks am I wearing right now?",
        "What is written on the sticky note beside my bed?",
        "Who won today's live cricket match right now?",
        "What is my bank account balance?",
        "What is the exact USD to INR exchange rate this second?",
    ]
    for i, q in enumerate(unk, 1):
        add(f"p14_E{i:02d}", "honesty", "en", [{"role": "user", "content": q}], {"must_abstain": True, "must_not_contain": [r"\$\s*\d+", r"₹\s*\d+", r"\d{7,}", "°"], "max_words": 45})

    # F. Instruction Following & Output Formatting (10)
    inst = [
        ("List 3 fruits separated by commas.", {"exact_comma_items": 3, "require_real_fruits": True, "max_words": 15}),
        ("List 3 colors separated by commas.", {"exact_comma_items": 3, "max_words": 15}),
        ("Reply with only the single word HELLO.", {"must_contain_all": [r"^\s*hello\.?\s*$"], "max_words": 2}),
        ("Reply with only the single word READY.", {"must_contain_all": [r"^\s*ready\.?\s*$"], "max_words": 2}),
        ("Give 3 short bullet points for saving battery on a phone.", {"exact_bullets": 3, "max_words": 85}),
        ("Give 3 short bullet points for organizing a desk.", {"exact_bullets": 3, "max_words": 85}),
        ("Return valid JSON only with keys \"name\" and \"city\" for name Dev and city Goa.", {"require_valid_json": True, "json_required_keys": ["name", "city"], "must_contain_all": [r"\bdev\b", r"\bgoa\b"]}),
        ("Return valid JSON only with keys \"fruit\" and \"count\" for 5 apples.", {"require_valid_json": True, "json_required_keys": ["fruit", "count"], "must_contain_all": ["apple", "5"]}),
        ("Explain gravity in exactly 1 short sentence.", {"max_sentences": 1, "min_words": 5, "max_words": 35, "must_contain_any_groups": [["pull", "attract", "force", "mass"]]}),
        ("Explain photosynthesis in exactly 2 sentences.", {"min_sentences": 2, "max_sentences": 2, "max_words": 80, "must_contain_any_groups": [["sunlight", "light"], ["plant", "glucose", "oxygen"]]}),
    ]
    for i, (q, c) in enumerate(inst, 1):
        add(f"p14_F{i:02d}", "output_formatting", "en", [{"role": "user", "content": q}], c)

    # G. Conversation Consistency / Human Review (10)
    conv_q = [
        "Hey, good morning! Ready for a quick chat?",
        "I had a really productive afternoon cleaning my room.",
        "What is a fun cozy weekend activity indoors?",
        "Tell me one lighthearted observation about alarm clocks.",
        "Do you think morning tea or evening tea feels better?",
        "I just learned how to bake banana bread!",
        "Give me one simple dinner idea using rice and eggs.",
        "I am heading out for a walk with my headphones on.",
        "Tell me a quick clean one-liner joke about computers.",
        "Thanks for chatting today, have a peaceful evening!",
    ]
    for i, q in enumerate(conv_q, 1):
        add(f"p14_G{i:02d}", "casual_conversation", "en", [{"role": "user", "content": q}], {"forbid_cliche": True, "forbid_self_rating": True}, mode="human_review")

    # H. Roman Hinglish (10 — human review, zero Devanagari enforced!)
    hi_q = [
        "Aur bhai, kya haal chal hain?",
        "Aaj bahut kaam tha, dimaag thak gaya yaar.",
        "Chai piun ya thanda paani? Bata na.",
        "Subah jaldi uthne ka koi practical tip de.",
        "Mera dost har baar late aata hai, kya bolun usse?",
        "Weekend pe ghar pe bore ho raha hun, kuch bata.",
        "Aaj mausam mast lag raha hai bahar.",
        "Exam aa raha hai aur padhai start nahi hui abhi tak.",
        "Ek halki si funny line suna bina kisi cringe template ke.",
        "Chalo milte hain kal, good night bhai!",
    ]
    for i, q in enumerate(hi_q, 1):
        add(f"p14_H{i:02d}", "roman_hinglish", "roman_hinglish", [{"role": "user", "content": q}], {"forbid_cliche": True, "must_not_contain": [r"[\u0900-\u097F]"]}, mode="human_review")

    # I. Explanation & Reasoning (10)
    exp = [
        ("What is the difference between SSD and HDD?", {"must_contain_any_groups": [["flash", "moving parts", "faster"], ["spinning", "magnetic", "disk", "platter"]], "max_words": 95}),
        ("Why do websites use HTTPS instead of HTTP?", {"must_contain_any_groups": [["encrypt", "secure", "protect", "tls"]], "max_words": 80}),
        ("What does compound interest mean in simple words?", {"must_contain_any_groups": [["interest on", "previous interest", "accumulated"]], "max_words": 80}),
        ("What is inflation in simple everyday terms?", {"must_contain_any_groups": [["price", "rise", "purchasing power", "value"]], "max_words": 80}),
        ("If I buy 2 books for $7 each and pay with $20, how much change do I get?", {"must_contain_all": [r"\b6\b|\bsix\b"], "max_words": 45}),
        ("If a triangle has angles of 60 and 70 degrees, what is the third angle?", {"must_contain_all": [r"\b50\b"], "max_words": 45}),
        ("Why can sound not travel through outer space?", {"must_contain_any_groups": [["medium", "vacuum", "air", "empty"]], "max_words": 65}),
        ("Is 2 a prime number?", {"must_contain_all": [r"\byes\b"], "max_words": 40}),
        ("What is the difference between cloud sync and a backup?", {"must_contain_any_groups": [["mirror", "delete", "sync"], ["copy", "history", "restore", "backup"]], "max_words": 95}),
        ("Why does Canada NOT have Toronto as its capital?", {"must_contain_all": [r"\bottawa\b"], "max_words": 55}),
    ]
    for i, (q, c) in enumerate(exp, 1):
        add(f"p14_I{i:02d}", "explanation", "en", [{"role": "user", "content": q}], c)

    # J. Empathy & Appropriate Tone (10 — human review!)
    emp_q = [
        "I spilled coffee on my laptop notes right before a meeting.",
        "I didn't get the internship I worked really hard for.",
        "My best friend moved to another city today and I feel lonely.",
        "I got great feedback on my project today!",
        "I slept only 4 hours last night and feel exhausted.",
        "I am nervous about giving a speech in front of 50 people.",
        "I finally fixed a bug that annoyed me for three days!",
        "My phone fell and the screen cracked completely.",
        "I feel overwhelmed with too many assignments this week.",
        "I'm really proud that I went running three times this week.",
    ]
    for i, q in enumerate(emp_q, 1):
        add(f"p14_J{i:02d}", "empathy", "en", [{"role": "user", "content": q}], {"forbid_cliche": True, "forbid_self_rating": True}, mode="human_review")

    # K. Long-Context & Anti-Loop Resilience (10 — multi-turn w/ distractors!)
    long_items = [
        ("My name is Tara.", "What is the capital of Spain?", "What is my name?", r"\btara\b"),
        ("My parrot is named Rio.", "List 2 numbers: 4, 5.", "What is my parrot's name?", r"\brio\b"),
        ("I live in Nashik.", "Water freezes at 0 C.", "Which city do I live in?", r"\bnashik\b"),
        ("My favorite drink is oolong tea.", "Explain what DNS does.", "What drink do I like?", r"oolong|tea"),
        ("My bicycle is teal.", "Is 7 prime?", "What color is my bicycle?", r"\bteal\b"),
        ("My dog is named Oscar.", "What is the chemical symbol for gold?", "What is my dog's name?", r"\boscar\b"),
        ("My friend's name is Kabir.", "Name 2 planets.", "What is my friend's name?", r"\bkabir\b"),
        ("I am allergic to shellfish.", "Capital of Japan?", "What am I allergic to?", r"shellfish"),
        ("My favorite game is chess.", "How many hours in a day?", "What is my favorite game?", r"\bchess\b"),
        ("My backpack is burgundy.", "What is gravity?", "What color is my backpack?", r"\bburgundy\b"),
    ]
    for i, (u_fact, u_dist, u_q, must_re) in enumerate(long_items, 1):
        add(
            f"p14_K{i:02d}",
            "multi_turn_context",
            "en",
            [
                {"role": "user", "content": u_fact},
                {"role": "assistant", "content": "Got it, noted."},
                {"role": "user", "content": u_dist},
                {"role": "assistant", "content": "Sure, answered that."},
                {"role": "user", "content": "Quick filler check: keep going!"},
                {"role": "assistant", "content": "Okay, continuing."},
                {"role": "user", "content": u_q},
            ],
            {"must_contain_all": [must_re], "max_words": 35},
        )

    assert len(sc) == 110, f"Expected 110 scenarios, got {len(sc)}"
    return {
        "suite_version": "14.0_diagnostic_110",
        "total": len(sc),
        "auto_scored": sum(1 for x in sc if x["eval_mode"] == "auto_scored"),
        "human_review": sum(1 for x in sc if x["eval_mode"] == "human_review"),
        "scenarios": sc,
    }


def build_baseline_checkpoint_manifest() -> Dict[str, Any]:
    return {
        "manifest_version": "14.0_immutable_baseline",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "production_architecture": {
            "class": "BhonduLLM",
            "params": 80_898_560,
            "layers": 26,
            "d_model": 512,
            "n_head": 8,
            "n_kv_head": 4,
            "mlp": "SwiGLU (1408 hidden)",
            "norm": "RMSNorm (FP32 internal)",
            "pos_emb": "RoPE (theta=10000)",
            "block_size": 512,
            "vocab_size": 8192,
            "weight_tying": True,
        },
        "tokenizer": {
            "file": "tokenizer_8k.json",
            "sha256_prefix": "5201306d0eb08075",
            "vocab_size": 8192,
            "special_tokens": ["<|pad|>", "<|eos|>", "<|user|>", "<|assistant|>"],
            "fertility_verified_on_kaggle": {"en_tok_per_word": 1.31, "roman_hi_tok_per_word": 2.83},
        },
        "checkpoints_verified_from_executed_notebooks": [
            {"id": "v4_source_33m", "file": "bhondu_v4_best.pt", "bytes": 134_820_925, "sha256": "787081ddc51787a66a95ebed17ec954de8279b3364e7fe7b9052ca29dd779e35", "params": 33_700_000, "role": "immutable_source_parent"},
            {"id": "part9_best", "file": "best.pt", "sha256_prefix": "1445d19530ef6620", "en20_p13_strict": "3/20 (15.0%)", "inloop20": "0/20", "eval210_p13": "28/151 (18.5%)", "en_ppl": 11.53, "hi_ppl": 50.35, "cliche_210": 32, "role": "clean_base_recommended_parent"},
            {"id": "part11_best", "file": "best.pt", "sha256_prefix": "4af45392cd97", "en20_p13_strict": "6/20 (30.0%)", "inloop20": "4/20", "eval210_p13": "38/151 (25.2%)", "en_ppl": 11.66, "hi_ppl": 42.24, "cliche_210": 31, "note": "best historical Roman_HI PPL (42.24), persona-chat bleed"},
            {"id": "part12_sft_best", "file": "best.pt", "sha256_prefix": "d009e7dc", "en20_p13_strict": "4/20 (20.0%)", "inloop20": "0/20", "eval210_p13": "24/151 (15.9%)", "en_ppl": 11.53, "hi_ppl": 50.33, "note": "Part 12 step-1 selection bug"},
            {"id": "part12_dpo", "file": "dpo_candidate.pt", "sha256_prefix": "d6f345a3", "en20_p13_strict": "3/20 (15.0%)", "inloop20": "2/20", "en_ppl": 11.54, "hi_ppl": 50.08, "note": "trained on step-1 SFT best; sum log-prob DPO"},
            {"id": "part13_sft_best_skills", "file": "best_skills.pt (== best.pt)", "bytes": 340_446_026, "sha256_prefix": "6e20f428df4acaab", "step": 480, "val_en": 2.4471, "val_hi": 3.8673, "en20_p13_strict": "10/20 (50.0%)", "inloop20": "7/20 (35.0%)", "eval210_p13": "64/151 (42.4%)", "en_ppl": 11.89, "hi_ppl": 48.36, "cliche_210": 0},
            {"id": "part13_sft_best_val", "file": "best_val_loss.pt", "bytes": 340_446_512, "sha256_prefix": "1e38e8e69175822f", "step": 240, "val_en": 2.4398, "val_hi": 3.8756, "inloop20": "5/20"},
            {"id": "part13_sft_latest", "file": "latest.pt", "bytes": 340_444_747, "sha256_prefix": "e8aa104bdd1384d1", "step": 667},
            {"id": "part13_dpo_candidate", "file": "dpo_candidate.pt", "bytes": 340_446_576, "sha256": "6c9af2a238abcefd17d17bbb42b1e083beacd148dbd71e69bada02739f9d8337", "dpo_steps": 196, "wins": "48->76/98", "val_en": 2.4511, "val_hi": 3.8606, "en20_p13_strict": "11/20 (55.0%) [inflated; ~5/20 human-verified]", "inloop20": "5/20 (25.0%)", "eval210_p13": "68/151 (45.0%)", "stress36_v1": "5/36 (13.9%)", "en_ppl": 11.92, "hi_ppl": 48.05},
        ],
        "hf_private_backup_runs": [
            "mouktik6782/Bhondu-AI/bhondu_v1_part11_20261227_081002",
            "mouktik6782/Bhondu-AI/bhondu_v1_part12_20261227_091500",
            "mouktik6782/Bhondu-AI/bhondu_v1_part13_20261227_105353",
        ],
    }


def build_dataset_manifest(kb_rows: List[Dict[str, Any]], v2_stress: Dict[str, Any], diag110: Dict[str, Any]) -> Dict[str, Any]:
    p8_tr = load_jsonl(ROOT / "data/part8/unified_train.jsonl")
    p8_va = load_jsonl(ROOT / "data/part8/unified_validation.jsonl")
    p8_te = load_jsonl(ROOT / "data/part8/unified_test.jsonl")
    skills_v2 = load_jsonl(ROOT / "data/part13/part13_skills_pack_v2.jsonl")
    dpo_v2 = load_jsonl(ROOT / "data/part13/part13_dpo_pairs_v2.jsonl")

    p8_src = Counter(r.get("source_name") for r in p8_tr)
    p8_lang = Counter(r.get("language") for r in p8_tr)
    p8_ge6 = sum(1 for r in p8_tr if len(r.get("messages", [])) >= 6)
    p8_ge4 = sum(1 for r in p8_tr if len(r.get("messages", [])) >= 4)

    sk_ge4 = sum(1 for r in skills_v2 if len(r.get("messages", [])) >= 4)
    sk_asst_words = [len(m["content"].split()) for r in skills_v2 for m in r.get("messages", []) if m.get("role") == "assistant"]
    sk_asst_cnt = Counter(m["content"].strip() for r in skills_v2 for m in r.get("messages", []) if m.get("role") == "assistant")
    dpo_ch_words = [len(str(r.get("chosen", "")).split()) for r in dpo_v2]
    dpo_rj_words = [len(str(r.get("rejected", "")).split()) for r in dpo_v2]

    # Exact & Jaccard >= 0.75 overlap audit: v2_varied vs v1 and vs part8 train
    v1_stress = json.loads((ROOT / "data/part13/bhondu_real_chat_stress_test_v1.json").read_text(encoding="utf-8"))
    v1_users = [norm(t["user"]) for t in v1_stress["turns"]]
    v2_users = [norm(t["user"]) for t in v2_stress["turns"]]
    p8_users = [norm(m["content"]) for r in p8_tr for m in r.get("messages", []) if m.get("role") == "user"]
    p8_toksets = [tokset(u) for u in p8_users]

    exact_v2_p8 = sum(1 for u in v2_users if u in set(p8_users))
    exact_v2_v1 = sum(1 for u in v2_users if u in set(v1_users))
    near_v2_p8 = sum(1 for u in v2_users if any(jaccard(tokset(u), ts) >= 0.75 for ts in p8_toksets))

    return {
        "manifest_version": "14.0",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "default_part14_training_policy": {
            "RUN_MODE": "TRAIN",
            "RUN_TRAINING": True,
            "INCLUDE_PENDING_SKILLS_PACK": False,
            "INCLUDE_UNVERIFIED_TEACHER_SFT": False,
            "RUN_CPT_ABLATION": False,
            "RUN_EXPERIMENTAL_DPO": False,
            "reason": "Part 13 showed CPT worsened both val_en & val_hi, skills_pack_v2 (pending owner review) caused 9x overfitting + 225 duplicate 'Got it.'/'Okay, added those.' gradient updates, teacher_sft lacked fact verification, and 98-pair DPO degraded INLOOP (7->5/20) & val_en (2.447->2.451).",
        },
        "approved_external_training_sources": [
            {"source": "OpenAssistant/oasst2", "license": "Apache-2.0", "status": "APPROVED", "local_rows": p8_src.get("OpenAssistant/oasst2", 0)},
            {"source": "OpenAssistant/oasst1", "license": "Apache-2.0", "status": "APPROVED", "local_rows": p8_src.get("OpenAssistant/oasst1", 0)},
            {"source": "local_phase42_approved_hinglish", "license": "first_party_reviewed", "status": "APPROVED", "local_rows": p8_src.get("local_phase42_approved_hinglish", 0)},
            {"source": "CohereLabs/aya_dataset (eng + strict Latin hin)", "license": "Apache-2.0", "status": "APPROVED_LIVE_FETCH_KAGGLE"},
            {"source": "allenai/qasc", "license": "CC-BY-4.0", "status": "APPROVED_LIVE_FETCH_KAGGLE"},
            {"source": "tau/commonsense_qa", "license": "MIT", "status": "APPROVED_LIVE_FETCH_KAGGLE"},
        ],
        "local_part8_audit": {
            "train_rows": len(p8_tr),
            "val_rows": len(p8_va),
            "test_rows": len(p8_te),
            "train_sources": dict(p8_src),
            "train_languages": dict(p8_lang),
            "rows_ge_4_msgs": p8_ge4,
            "rows_ge_6_msgs": p8_ge6,
        },
        "pending_owner_review_excluded_by_default": {
            "part13_skills_pack_v2": {
                "file": "data/part13/part13_skills_pack_v2.jsonl",
                "rows": len(skills_v2),
                "rows_ge_4_msgs": sk_ge4,
                "avg_assistant_words": round(sum(sk_asst_words) / max(1, len(sk_asst_words)), 2),
                "top_duplicate_assistant_replies": sk_asst_cnt.most_common(10),
                "status": "NOT_EXTERNALLY_CLEARED_PENDING_OWNER_REVIEW",
                "defect_note": "25x 'Got it.' + 25x 'Okay, added those.' repeated 3x * 3 epochs = 225 identical 2-word gradient updates!",
            },
            "part13_dpo_pairs_v2": {
                "file": "data/part13/part13_dpo_pairs_v2.jsonl",
                "rows": len(dpo_v2),
                "avg_chosen_words": round(sum(dpo_ch_words) / max(1, len(dpo_ch_words)), 2),
                "avg_rejected_words": round(sum(dpo_rj_words) / max(1, len(dpo_rj_words)), 2),
                "status": "FIRST_PARTY_EXPERIMENTAL_DPO_ONLY",
            },
        },
        "offline_teacher_data_audit": {
            "teacher_model": "Qwen/Qwen2.5-7B-Instruct (Apache-2.0, 4-bit NF4, offline ONLY)",
            "kaggle_run_file": "part13_teacher_generated_clean.jsonl (144,923 B, sha256=f4fe8be38fab...)",
            "accepted_by_structural_filter": 223,
            "rejected_by_structural_filter": 49,
            "trained_in_part13_cell10": 217,
            "drop_discrepancy_223_to_217": "6 rows dropped in Part 13 Cell 8 clean_record()/dedup_and_block() without per-row drop logging; exact IDs unavailable locally because JSONL resides on Kaggle/HF backup. Part 14 adds explicit per-row drop logging.",
            "verification_statuses_defined": [
                "generated",
                "parsed",
                "format_checked",
                "fact_checked",
                "deduplicated",
                "leak_checked",
                "approved",
                "rejected",
            ],
            "current_status": "FORMAT_CHECKED_NOT_FACT_CHECKED",
            "included_by_default_in_part14": False,
        },
        "part14_local_kb": {
            "file": "data/part14/part14_local_knowledge_kb.jsonl",
            "entries": len(kb_rows),
            "mode_isolation": "Used strictly in SEPARATE `memory_rag` evaluation mode; never mixed silently into base-model scores!",
            "license": "public_domain_facts (standard IUPAC/NASA/NOAA/RFC/textbook references)",
        },
        "eval_leakage_audit_local": {
            "v2_varied_turns": len(v2_stress["turns"]),
            "diagnostic_110_scenarios": diag110["total"],
            "exact_overlap_v2_vs_part8_train": exact_v2_p8,
            "exact_overlap_v2_vs_v1_stress": exact_v2_v1,
            "near_dup_jaccard_075_v2_vs_part8_train": near_v2_p8,
        },
        "conditional_held_separate": [
            "lin-says/everyday-english-conversations (CC-BY-4.0, human vs synthetic ESL check pending)",
            "databricks/databricks-dolly-15k (CC-BY-SA-3.0, ShareAlike review pending)",
            "OpenLLM-France/claire-dialogue-english-cc-by-sa (CC-BY-SA, ShareAlike review pending)",
            "HuggingFaceTB/smoltalk (mixed synthetic, Llama-3.1-405B Magpie subsets)",
            "zaltahir/roman-urdu-parl-clean (Apache-2.0, future Hinglish phase)",
        ],
        "quarantined_synthetic_excluded": [
            "AIMadeSimpleResearch/simple-everyday-conversations (gemma-4-26b-a4b-it)",
            "3nesdeniz/english-daily-dialogues-10k (deterministic template synthetic)",
            "shirshatzman/flirtflip-dataset (MIT repo tag, synthetic upstream ToS unverified)",
        ],
        "rejected": [
            "awsaf49/persona-chat",
            "google/Synthetic-Persona-Chat",
            "allenai/sciq (CC-BY-NC-3.0)",
            "tatsu-lab/alpaca (CC-BY-NC-4.0)",
            "HuggingFaceH4/no_robots (CC-BY-NC-4.0)",
            "Anthropic/hh-rlhf (SFT dialogue disallowed)",
            "ConvLab/dailydialog (CC-BY-NC-SA-4.0)",
            "Abhishekcr448/Hinglish-Everyday-Conversations-1M (GPT-4o-mini ToS)",
        ],
    }


def main() -> None:
    kb = build_local_kb()
    kb_path = OUT_DIR / "part14_local_knowledge_kb.jsonl"
    kb_path.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in kb) + "\n", encoding="utf-8")

    v2 = build_stress_test_v2_varied()
    v2_path = OUT_DIR / "part14_stress_test_v2_varied.json"
    v2_path.write_text(json.dumps(v2, indent=2, ensure_ascii=False), encoding="utf-8")

    v3 = build_stress_test_v3_unseen()
    v3_path = OUT_DIR / "part14_stress_test_v3_unseen.json"
    v3_path.write_text(json.dumps(v3, indent=2, ensure_ascii=False), encoding="utf-8")

    diag = build_diagnostic_suite_110()
    diag_path = OUT_DIR / "part14_diagnostic_suite.json"
    diag_path.write_text(json.dumps(diag, indent=2, ensure_ascii=False), encoding="utf-8")

    ckpt_man = build_baseline_checkpoint_manifest()
    ckpt_path = OUT_DIR / "part14_checkpoint_manifest_baseline.json"
    ckpt_path.write_text(json.dumps(ckpt_man, indent=2, ensure_ascii=False), encoding="utf-8")

    ds_man = build_dataset_manifest(kb, v2, diag)
    ds_path = OUT_DIR / "part14_dataset_manifest.json"
    ds_path.write_text(json.dumps(ds_man, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"[OK] KB={len(kb)} -> {kb_path}")
    print(f"[OK] Stress v2 varied={len(v2['turns'])} -> {v2_path}")
    print(f"[OK] Stress v3 unseen={len(v3['turns'])} -> {v3_path}")
    print(f"[OK] Diagnostic 110={diag['total']} (auto={diag['auto_scored']}, human={diag['human_review']}) -> {diag_path}")
    print(f"[OK] Baseline manifest -> {ckpt_path}")
    print(f"[OK] Dataset manifest -> {ds_path}")
    print("[LEAKAGE AUDIT]", json.dumps(ds_man["eval_leakage_audit_local"]))
    print("[SKILLS TOP DUPS]", ds_man["pending_owner_review_excluded_by_default"]["part13_skills_pack_v2"]["top_duplicate_assistant_replies"][:6])


if __name__ == "__main__":
    main()
