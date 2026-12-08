"""The fictional Voltzeno catalog: the single source for import_products.py and the chatbot's fallback catalog.

Every product, spec, FAQ answer and review here is invented for the demo.
"""

NEW_IPHONE, OLD_IPHONE, ANDROID, MAC, WINDOWS, TABLET, WATCH, BUDS = DEVICES = [
    "iPhone 15 or newer", "iPhone 12-14", "Android phone (USB-C)", "MacBook", "Windows laptop (USB-C)",
    "iPad or tablet (USB-C)", "Apple Watch", "Wireless earbuds (USB-C or Qi)",
]
PHONES = [NEW_IPHONE, ANDROID]
LAPTOPS = [MAC, WINDOWS]
USB_C = [NEW_IPHONE, ANDROID, MAC, WINDOWS, TABLET, BUDS]
MAGNETIC = [NEW_IPHONE, OLD_IPHONE]
ALL_PHONES = [NEW_IPHONE, OLD_IPHONE, ANDROID]

TYPES = {
    # product type: (collection handle, collection title)
    "Charger": ("chargers", "Chargers"),
    "Cable": ("cables", "Cables"),
    "Power bank": ("power-banks", "Power banks"),
    "Hub": ("hubs", "Hubs"),
    "Mount": ("mounts-cases", "Mounts & cases"),
    "Case": ("mounts-cases", "Mounts & cases"),
}

PRODUCTS = []

def p(handle, title, ptype, price, text, specs, works, features, box, *, compare=None, colours=None, sold_out=False, views="main"):
    PRODUCTS.append({
        "handle": handle, "title": title, "type": ptype, "price": price, "compare_at": compare, "colours": colours,
        "sold_out": sold_out, "views": views.split(","), "description": text, "specs": specs, "works_with": works,
        "features": features, "in_box": box,
    })

TWO = ["Graphite", "Cloud"]

# ---- Chargers
p("volt-cube-65w", "Volt Cube 65W", "Charger", 44, "A pocket-size 65W GaN charger with two USB-C ports and one USB-A port. Powers a USB-C laptop, a phone and earbuds at the same time. US prongs.",
  {"Max output": "65 W", "Ports": "2x USB-C, 1x USB-A", "Weight": "112 g", "Plug": "US, fixed"}, USB_C,
  ["65 W from a single USB-C port", "Splits power across three devices", "GaN keeps it small and cool"], ["Charger", "Quick start card"], colours=TWO, views="main,side,detail,cloud")
p("flux-pad-3-in-1", "Flux Pad 3-in-1", "Charger", 59, "Magnetic wireless charging stand for a phone, a watch and earbuds. Weighted base keeps it steady on a desk or nightstand.",
  {"Max output": "15 W", "Ports": "1x USB-C input", "Weight": "290 g", "Type": "Magnetic wireless"}, MAGNETIC + [WATCH, BUDS],
  ["Charges phone, watch and earbuds together", "Magnets hold the phone upright", "Weighted base does not slide"], ["Charging stand", "USB-C cable 1 m", "Quick start card"], colours=TWO, views="main,side,detail,cloud")
p("volt-mini-30w", "Volt Mini 30W", "Charger", 24, "A single-port 30W USB-C charger small enough for a coin pocket. US prongs.",
  {"Max output": "30 W", "Ports": "1x USB-C", "Weight": "48 g", "Plug": "US, folding"}, [NEW_IPHONE, ANDROID, MAC, TABLET, BUDS],
  ["Fast-charges a phone", "Folding prongs", "48 g"], ["Charger"], colours=TWO)
p("volt-duo-45w", "Volt Duo 45W", "Charger", 34, "Two USB-C ports and 45W total power for a phone and a tablet at once.",
  {"Max output": "45 W", "Ports": "2x USB-C", "Weight": "76 g", "Plug": "US, folding"}, USB_C,
  ["45 W single or 25 W + 20 W", "Folding prongs", "GaN"], ["Charger", "Quick start card"])
p("volt-tower-100w", "Volt Tower 100W", "Charger", 69, "A four-port 100W desk charger with a detachable power cord.",
  {"Max output": "100 W", "Ports": "3x USB-C, 1x USB-A", "Weight": "310 g", "Plug": "US cord, 1.5 m"}, USB_C,
  ["100 W for a demanding laptop", "Four devices at once", "Detachable cord keeps the desk tidy"], ["Charger", "Power cord 1.5 m", "Quick start card"])
p("volt-flat-35w", "Volt Flat 35W", "Charger", 29, "A slim 35W charger that fits behind furniture, with one USB-C and one USB-A port.",
  {"Max output": "35 W", "Ports": "1x USB-C, 1x USB-A", "Weight": "88 g", "Plug": "US, flat"}, [NEW_IPHONE, OLD_IPHONE, ANDROID, TABLET, BUDS],
  ["22 mm thin", "USB-A for older cables", "Charges two devices"], ["Charger"])
p("halo-puck-15w", "Halo Puck 15W", "Charger", 22, "A magnetic wireless charging puck with a 1.5 m built-in cable.",
  {"Max output": "15 W", "Ports": "Built-in USB-C cable", "Length": "1.5 m", "Type": "Magnetic wireless"}, MAGNETIC + [BUDS],
  ["Snaps into place", "Built-in braided cable", "Flat enough for a bag"], ["Magnetic puck"])
p("duo-pad-wireless", "Duo Pad Wireless", "Charger", 39, "A flat two-spot wireless pad for a phone and earbuds.",
  {"Max output": "15 W", "Ports": "1x USB-C input", "Weight": "180 g", "Type": "Wireless (Qi)"}, ALL_PHONES + [BUDS],
  ["Two devices side by side", "No magnets needed", "Soft non-slip top"], ["Charging pad", "USB-C cable 1 m"])
p("road-volt-car-48w", "Road Volt Car 48W", "Charger", 21, "A car charger with one USB-C and one USB-A port for the 12V socket.",
  {"Max output": "48 W", "Ports": "1x USB-C, 1x USB-A", "Weight": "34 g", "Plug": "Car 12-24 V"}, [NEW_IPHONE, OLD_IPHONE, ANDROID, TABLET, BUDS],
  ["30 W USB-C for phones", "Sits almost flush", "Soft blue status light"], ["Car charger"])
p("nomad-travel-65w", "Nomad Travel 65W", "Charger", 54, "A 65W travel charger with swappable US, EU and UK plugs.",
  {"Max output": "65 W", "Ports": "2x USB-C, 1x USB-A", "Weight": "158 g", "Plug": "US, EU, UK"}, USB_C,
  ["Three plug heads in the box", "65 W for a laptop", "One charger for a trip"], ["Charger", "US, EU and UK plug heads", "Travel pouch"], compare=64)

# ---- Cables
p("loop-240w-cable", "Loop 240W Cable", "Cable", 18, "Braided USB-C to USB-C cable, 2 m, rated for up to 240W charging.",
  {"Max output": "240 W", "Ends": "USB-C to USB-C", "Length": "2 m", "Data": "480 Mbps"}, [NEW_IPHONE, ANDROID, MAC, WINDOWS, TABLET],
  ["240 W rating", "Braided jacket", "2 m reach"], ["Cable", "Cable strap"], views="main,top,detail")
p("loop-short-cable", "Loop Short 0.3 m", "Cable", 11, "A 30 cm braided USB-C cable for power banks.",
  {"Max output": "60 W", "Ends": "USB-C to USB-C", "Length": "0.3 m", "Data": "480 Mbps"}, [NEW_IPHONE, ANDROID, TABLET, BUDS],
  ["No loose loops in a bag", "60 W rating", "Braided"], ["Cable"])
p("loop-1m-100w", "Loop 100W 1 m", "Cable", 14, "Everyday 1 m braided USB-C cable rated for 100W.",
  {"Max output": "100 W", "Ends": "USB-C to USB-C", "Length": "1 m", "Data": "480 Mbps"}, USB_C,
  ["100 W rating", "1 m desk length", "Braided"], ["Cable", "Cable strap"])
p("loop-3m-100w", "Loop 100W 3 m", "Cable", 22, "A 3 m braided USB-C cable that reaches the sofa.",
  {"Max output": "100 W", "Ends": "USB-C to USB-C", "Length": "3 m", "Data": "480 Mbps"}, USB_C,
  ["3 m reach", "100 W rating", "Braided"], ["Cable", "Cable strap"])
p("bolt-lightning-cable", "Bolt Lightning 1 m", "Cable", 17, "USB-C to Lightning cable for older iPhones.",
  {"Max output": "27 W", "Ends": "USB-C to Lightning", "Length": "1 m", "Data": "480 Mbps"}, [OLD_IPHONE],
  ["Fast-charges older iPhones", "Braided", "1 m"], ["Cable"])
p("arc-usb-a-cable", "Arc USB-A to C 1 m", "Cable", 10, "A braided USB-A to USB-C cable for car ports and older chargers.",
  {"Max output": "18 W", "Ends": "USB-A to USB-C", "Length": "1 m", "Data": "480 Mbps"}, [NEW_IPHONE, ANDROID, BUDS],
  ["Works with USB-A ports", "Braided", "1 m"], ["Cable"])
p("loop-data-40g", "Loop Data 40G", "Cable", 36, "A short USB4 cable for fast drives and external displays.",
  {"Max output": "240 W", "Ends": "USB-C to USB-C", "Length": "0.8 m", "Data": "40 Gbps"}, [NEW_IPHONE, ANDROID, MAC, WINDOWS, TABLET],
  ["40 Gbps data", "Drives a 4K display", "240 W rating"], ["Cable"])
p("tri-tip-cable", "Tri Tip 3-in-1", "Cable", 19, "One USB-C input, three tips: USB-C, Lightning and Micro-USB.",
  {"Max output": "60 W (USB-C tip)", "Ends": "USB-C to USB-C, Lightning, Micro-USB", "Length": "1.2 m", "Data": "Charge only"}, [NEW_IPHONE, OLD_IPHONE, ANDROID, BUDS],
  ["Three tips on one cable", "Handy in a shared car", "Charge only"], ["Cable"])
p("coil-car-cable", "Coil Car Cable", "Cable", 16, "A coiled USB-C cable that stretches to 1.5 m and snaps back.",
  {"Max output": "60 W", "Ends": "USB-C to USB-C", "Length": "0.4-1.5 m coiled", "Data": "480 Mbps"}, [NEW_IPHONE, ANDROID, TABLET],
  ["Stays off the gear lever", "60 W rating", "Springs back"], ["Cable"])
p("watch-snap-cable", "Watch Snap Cable", "Cable", 20, "A magnetic USB-C charging cable for Apple Watch.",
  {"Max output": "5 W", "Ends": "USB-C to magnetic watch puck", "Length": "1 m", "Data": "Charge only"}, [WATCH],
  ["Snaps to the watch", "USB-C input", "1 m"], ["Watch cable"], sold_out=True)

# ---- Power banks
p("stratum-10k", "Stratum 10K", "Power bank", 39, "Slim 10000 mAh power bank with 30W output, one USB-C and one USB-A port and a four-dot charge indicator.",
  {"Capacity": "10,000 mAh", "Max output": "30 W", "Ports": "1x USB-C, 1x USB-A", "Weight": "198 g"}, [NEW_IPHONE, OLD_IPHONE, ANDROID, TABLET, BUDS],
  ["About two phone charges", "30 W fast charging", "Four-dot charge indicator"], ["Power bank", "USB-C cable 0.3 m"], compare=54, colours=TWO, views="main,side,detail,cloud")
p("stratum-5k-mini", "Stratum 5K Mini", "Power bank", 27, "A 5000 mAh lipstick-size power bank with a folding USB-C plug.",
  {"Capacity": "5,000 mAh", "Max output": "20 W", "Ports": "Built-in USB-C plug, 1x USB-C", "Weight": "104 g"}, [NEW_IPHONE, ANDROID, BUDS],
  ["Plugs straight into the phone", "About one phone charge", "104 g"], ["Power bank"], colours=TWO)
p("stratum-20k", "Stratum 20K", "Power bank", 59, "A 20000 mAh power bank with 65W output that can charge a thin laptop.",
  {"Capacity": "20,000 mAh", "Max output": "65 W", "Ports": "2x USB-C, 1x USB-A", "Weight": "352 g"}, USB_C,
  ["Charges a thin laptop", "About four phone charges", "Three ports"], ["Power bank", "USB-C cable 1 m", "Pouch"])
p("mag-slab-5k", "Mag Slab 5K", "Power bank", 36, "A 5000 mAh magnetic battery that snaps to the back of a phone.",
  {"Capacity": "5,000 mAh", "Max output": "15 W wireless, 20 W USB-C", "Ports": "1x USB-C", "Weight": "128 g"}, MAGNETIC + [BUDS],
  ["No cable needed", "Stays on in a pocket", "Charges while charging"], ["Magnetic battery", "USB-C cable 0.3 m"])
p("mag-slab-10k", "Mag Slab 10K Stand", "Power bank", 49, "A magnetic 10000 mAh battery with a fold-out kickstand.",
  {"Capacity": "10,000 mAh", "Max output": "15 W wireless, 30 W USB-C", "Ports": "1x USB-C", "Weight": "215 g"}, MAGNETIC + [ANDROID, BUDS],
  ["Kickstand for video calls", "Magnetic snap", "30 W over cable"], ["Magnetic battery", "USB-C cable 0.3 m"])
p("camp-30k", "Camp 30K", "Power bank", 79, "A 30000 mAh rugged power bank with a lanyard hole and lamp.",
  {"Capacity": "30,000 mAh", "Max output": "100 W", "Ports": "2x USB-C, 2x USB-A", "Weight": "540 g"}, USB_C,
  ["Days away from a socket", "100 W for laptops", "Built-in lamp"], ["Power bank", "USB-C cable 1 m"])
p("pocket-link-10k", "Pocket Link 10K", "Power bank", 44, "A 10000 mAh power bank with its own built-in USB-C cable.",
  {"Capacity": "10,000 mAh", "Max output": "30 W", "Ports": "Built-in USB-C cable, 1x USB-C", "Weight": "212 g"}, [NEW_IPHONE, ANDROID, TABLET, BUDS],
  ["Never forget the cable", "30 W", "Charge level display"], ["Power bank"])
p("watch-cell-3k", "Watch Cell 3K", "Power bank", 31, "A keychain battery that charges a watch magnetically.",
  {"Capacity": "3,000 mAh", "Max output": "5 W", "Ports": "1x USB-C input", "Weight": "70 g"}, [WATCH],
  ["Hangs on keys", "Several watch charges", "70 g"], ["Watch battery", "Key loop"])

# ---- Hubs
p("port-eight-hub", "Port Eight Hub", "Hub", 69, "8-in-1 USB-C hub with HDMI, two USB-A, USB-C, SD, microSD and ethernet ports.",
  {"Ports": "8: HDMI, 2x USB-A, USB-C, SD, microSD, ethernet", "Video": "4K 60 Hz", "Pass-through": "100 W", "Weight": "120 g"}, [MAC, WINDOWS, TABLET],
  ["One cable to a whole desk", "4K 60 Hz HDMI", "Wired ethernet"], ["Hub", "Pouch"], views="main,side,detail")
p("port-four-hub", "Port Four Hub", "Hub", 29, "A light 4-port hub that adds USB-A and USB-C to a thin laptop.",
  {"Ports": "4: 3x USB-A, 1x USB-C", "Video": "None", "Pass-through": "None", "Weight": "46 g"}, [MAC, WINDOWS, TABLET],
  ["Three classic USB ports", "46 g", "No drivers"], ["Hub"])
p("port-six-hub", "Port Six Hub", "Hub", 45, "6-in-1 hub with HDMI, card readers and 100W pass-through.",
  {"Ports": "6: HDMI, 2x USB-A, USB-C, SD, microSD", "Video": "4K 30 Hz", "Pass-through": "100 W", "Weight": "82 g"}, [MAC, WINDOWS, TABLET],
  ["Card readers for photos", "Charge while connected", "4K 30 Hz HDMI"], ["Hub"], compare=55)
p("dock-twelve", "Dock Twelve", "Hub", 139, "A 12-port desktop dock with two HDMI outputs and a power supply.",
  {"Ports": "12: 2x HDMI, 3x USB-A, 2x USB-C, SD, microSD, ethernet, audio, power", "Video": "Dual 4K 60 Hz (macOS shows one extra screen)", "Pass-through": "96 W", "Weight": "410 g"}, LAPTOPS,
  ["Two external screens on Windows", "Powers the laptop", "Front audio jack"], ["Dock", "Power supply", "USB-C cable 1 m"])
p("clip-hub-monitor", "Clip Hub", "Hub", 52, "A hub that clamps to a monitor or desk edge and brings ports forward.",
  {"Ports": "7: 3x USB-A, 2x USB-C, SD, audio", "Video": "None", "Pass-through": "60 W", "Weight": "175 g"}, [MAC, WINDOWS],
  ["Ports where you can reach them", "Clamps up to 30 mm", "Front card slot"], ["Hub", "USB-C cable 1 m"])
p("phone-hub-nano", "Nano Hub for Phone", "Hub", 26, "A tiny USB-C adapter with a card reader and 3.5 mm audio.",
  {"Ports": "3: SD, microSD, audio", "Video": "None", "Pass-through": "None", "Weight": "18 g"}, [NEW_IPHONE, ANDROID, TABLET],
  ["Move camera photos to a phone", "Wired headphones again", "18 g"], ["Adapter"])

# ---- Mounts and cases
p("grip-mag-mount", "Grip Mag Mount", "Mount", 29, "Magnetic car phone mount with a ball joint and an air-vent clip.",
  {"Mounting": "Air vent clip", "Hold": "Magnetic", "Weight": "62 g"}, MAGNETIC,
  ["One-hand placement", "Turns to portrait or landscape", "Metal ring included for other phones"], ["Mount", "Metal ring"], views="main,side,detail")
p("shell-buds-case", "Shell Buds Case", "Case", 16, "Protective silicone case for earbuds with a lanyard loop.",
  {"Material": "Silicone", "Extras": "Lanyard loop", "Weight": "24 g"}, [BUDS],
  ["Soft drop protection", "Lanyard loop", "Charging port stays open"], ["Case", "Wrist strap"], sold_out=True)
p("rise-stand", "Rise Stand", "Mount", 34, "Foldable aluminium stand for a phone or tablet.",
  {"Mounting": "Desk", "Hold": "Silicone lip", "Weight": "190 g"}, ALL_PHONES + [TABLET],
  ["Folds flat", "Holds a tablet", "Aluminium"], ["Stand"])
p("dash-grip-mount", "Dash Grip Mount", "Mount", 27, "A suction dashboard mount with spring arms for any phone.",
  {"Mounting": "Dashboard or windshield", "Hold": "Spring arms", "Weight": "148 g"}, ALL_PHONES,
  ["Fits phones with or without magnets", "Strong suction base", "Adjustable arm"], ["Mount", "Dashboard disc"])
p("bike-lock-mount", "Handlebar Lock Mount", "Mount", 32, "A locking phone mount for bicycle handlebars.",
  {"Mounting": "Handlebar 22-32 mm", "Hold": "Corner lock", "Weight": "96 g"}, ALL_PHONES,
  ["Four-corner lock", "Tool-free fit", "Vibration pads"], ["Mount", "Spacers", "Safety band"])
p("laptop-lift-stand", "Laptop Lift Stand", "Mount", 42, "A folding aluminium laptop stand with six heights.",
  {"Mounting": "Desk", "Hold": "Silicone pads", "Weight": "265 g"}, LAPTOPS + [TABLET],
  ["Screen closer to eye level", "Six height steps", "Folds to a flat bar"], ["Stand", "Pouch"])
p("clear-snap-case", "Clear Snap Case", "Case", 19, "A clear magnetic case for iPhone 15 and newer.",
  {"Material": "Polycarbonate and TPU", "Extras": "Magnetic ring", "Weight": "32 g"}, [NEW_IPHONE],
  ["Keeps the phone colour visible", "Works with magnetic chargers", "Raised camera lip"], ["Case"])
p("tech-pouch", "Tech Pouch", "Case", 28, "A zip organiser for chargers, cables and a power bank.",
  {"Material": "Recycled nylon", "Extras": "Elastic loops, mesh pocket", "Weight": "135 g"}, [],
  ["Holds a full charging kit", "Water-resistant fabric", "Opens flat"], ["Pouch"])
p("cable-dock-weights", "Cable Anchor Set", "Case", 12, "Three weighted anchors that stop cables sliding off the desk.",
  {"Material": "Steel and silicone", "Extras": "Set of 3", "Weight": "3x 40 g"}, [],
  ["Cables stay on the desk", "No glue", "Set of three"], ["3 anchors"])

COLLECTIONS = {}
for item in PRODUCTS:
    COLLECTIONS.setdefault(TYPES[item["type"]], []).append(item["handle"])

BY_HANDLE = {item["handle"]: item for item in PRODUCTS}

# What to offer next to a product, by type. Sold-out items are skipped.
PAIRS = {
    "Charger": ["loop-240w-cable", "loop-1m-100w", "stratum-10k"],
    "Cable": ["volt-cube-65w", "volt-duo-45w", "tech-pouch"],
    "Power bank": ["loop-short-cable", "volt-mini-30w", "tech-pouch"],
    "Hub": ["loop-data-40g", "volt-tower-100w", "laptop-lift-stand"],
    "Mount": ["road-volt-car-48w", "coil-car-cable", "halo-puck-15w"],
    "Case": ["volt-mini-30w", "loop-short-cable", "halo-puck-15w"],
}
SPECIAL_PAIRS = {
    "flux-pad-3-in-1": ["volt-duo-45w", "watch-cell-3k", "clear-snap-case"],
    "rise-stand": ["loop-1m-100w", "volt-duo-45w", "cable-dock-weights"],
    "laptop-lift-stand": ["port-eight-hub", "volt-tower-100w", "cable-dock-weights"],
    "bolt-lightning-cable": ["volt-mini-30w", "road-volt-car-48w", "halo-puck-15w"],
}

def cross_sell(handle):
    pairs = SPECIAL_PAIRS.get(handle, PAIRS[BY_HANDLE[handle]["type"]])
    return [h for h in pairs if h != handle and not BY_HANDLE[h]["sold_out"]]

ICONS = {"Charger": ["bolt", "shield", "pocket"], "Cable": ["cable", "bolt", "shield"], "Power bank": ["battery", "bolt", "pocket"],
         "Hub": ["ports", "screen", "pocket"], "Mount": ["hold", "shield", "pocket"], "Case": ["shield", "pocket", "hold"]}

def benefits(item):
    """Three short benefit lines, each with an icon key the theme draws."""
    return [f"{icon}|{text}" for icon, text in zip(ICONS[item["type"]], item["features"])]

FAQ = {
    "Charger": [("Is a cable included?", None), ("Will it charge too fast and harm my phone?", "No. The device asks for the power it can take over USB Power Delivery and the charger supplies only that.")],
    "Cable": [("Does the cable decide the charging speed?", "It sets the upper limit. Your charger and device must support the same wattage."), ("Can I use it for data?", "See the Data line in the specifications.")],
    "Power bank": [("Can I take it on a plane?", "Banks under 27,000 mAh are normally allowed in carry-on luggage. Larger ones need airline approval. Check with your airline."), ("Is a cable included?", None)],
    "Hub": [("Do I need drivers?", "No, it works as a standard USB device."), ("Does my laptop support video over USB-C?", "Video output needs a USB-C port with DisplayPort Alt Mode or Thunderbolt.")],
    "Mount": [("Will it fit my phone?", "See the compatibility checker on this page."), ("Does it damage the car or desk?", "No glue is used; contact points are padded.")],
    "Case": [("How do I clean it?", "A damp cloth and mild soap are enough."), ("What is in the box?", None)],
}

def faq(item):
    box = ", ".join(item["in_box"]).lower()
    out = []
    for question, answer in FAQ[item["type"]]:
        if answer is None:
            has_cable = any("cable" in part.lower() for part in item["in_box"])
            answer = (f"The box contains: {box}." if question == "What is in the box?" or has_cable
                      else f"No cable is included. The box contains: {box}.")
        out.append({"q": question, "a": answer})
    return out

REVIEWS = [
    (5, "Does what it says", "Used it daily for two weeks. No problems."),
    (4, "Good, with one note", "Solid build. I would like one more colour."),
    (5, "Packed for every trip", "Lives in my bag now."),
    (4, "Neat design", "Looks tidy on the desk and works as described."),
    (3, "Fine for the price", "Works, but check the specifications match your device first."),
    (5, "Easy choice", "Setup took no effort at all."),
]
NAMES = ["Sample buyer A", "Sample buyer B", "Sample buyer C"]

def reviews(item):
    """Invented sample reviews. The theme labels each one and puts no rating in structured data."""
    start = sum(map(ord, item["handle"]))
    return [{"rating": REVIEWS[(start + i) % len(REVIEWS)][0], "title": REVIEWS[(start + i) % len(REVIEWS)][1],
             "body": REVIEWS[(start + i) % len(REVIEWS)][2], "name": NAMES[i]} for i in range(2 + start % 2)]

def check():
    handles = [item["handle"] for item in PRODUCTS]
    assert len(PRODUCTS) >= 40 and len(set(handles)) == len(handles)
    assert len(set(item["title"] for item in PRODUCTS)) == len(PRODUCTS)
    for item in PRODUCTS:
        assert item["price"] > 0 and (item["compare_at"] is None or item["compare_at"] > item["price"]), item["handle"]
        assert set(item["works_with"]) <= set(DEVICES), item["handle"]
        assert len(item["features"]) == 3 and item["in_box"] and item["specs"], item["handle"]
        assert len(cross_sell(item["handle"])) >= 2, item["handle"]
        assert faq(item) and all(q["a"] for q in faq(item))
    return f"{len(PRODUCTS)} products, {len(COLLECTIONS)} collections"

if __name__ == "__main__":
    print("PASSED:", check())
