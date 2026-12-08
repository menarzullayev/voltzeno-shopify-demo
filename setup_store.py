"""Store objects the theme features need: two pages, menu links, the kit discount. Safe to re-run."""
import datetime

from import_products import gql

PAGES = [  # handle, title, template suffix
    ("bundle", "Build a kit", "bundle"),
    ("compare", "Compare", "compare"),
]
# menu handle -> [(title, url)] that must exist; existing items are kept.
LINKS = {
    "main-menu": [("Build a kit", "/pages/bundle")],
    "footer": [("Build a kit", "/pages/bundle"), ("Compare", "/pages/compare")],
}
KIT_TITLE = "Kit of 3: 10% off"
KIT_COLLECTIONS = ["chargers", "cables", "power-banks"]

def pages():
    have = {p["handle"] for p in gql("{pages(first:50){nodes{handle}}}")["pages"]["nodes"]}
    for handle, title, suffix in PAGES:
        if handle not in have:
            gql("mutation($p:PageCreateInput!){pageCreate(page:$p){page{id} userErrors{field message}}}",
                {"p": {"handle": handle, "title": title, "templateSuffix": suffix, "isPublished": True}})
        print("page", handle, "kept" if handle in have else "created")

def menus():
    nodes = gql("{menus(first:10){nodes{id handle title items{id title type url resourceId}}}}")["menus"]["nodes"]
    for menu in nodes:
        wanted = LINKS.get(menu["handle"])
        if not wanted:
            continue
        items = [{k: v for k, v in item.items() if v is not None} for item in menu["items"]]
        changed = False
        for item in items:
            if item["title"] == "Contact" and item["url"] != "/pages/contact":
                item.update(url="/pages/contact", type="HTTP")
                changed = True
            # Shopify derives the url of typed links itself.
            if item["type"] != "HTTP":
                item.pop("url", None)
        titles = {item["title"] for item in items}
        for title, url in wanted:
            if title not in titles:
                items.append({"title": title, "type": "HTTP", "url": url})
                changed = True
        if changed:
            gql("mutation($id:ID!,$title:String!,$items:[MenuItemUpdateInput!]!){menuUpdate(id:$id,title:$title,items:$items){userErrors{field message}}}",
                {"id": menu["id"], "title": menu["title"], "items": items})
        print("menu", menu["handle"], "updated" if changed else "kept")

def discount():
    existing = gql("{automaticDiscountNodes(first:50){nodes{automaticDiscount{... on DiscountAutomaticBasic{title}}}}}")
    if any(n["automaticDiscount"].get("title") == KIT_TITLE for n in existing["automaticDiscountNodes"]["nodes"]):
        print("discount kept")
        return
    ids = [gql("query($h:String!){collectionByIdentifier(identifier:{handle:$h}){id}}", {"h": h})["collectionByIdentifier"]["id"]
           for h in KIT_COLLECTIONS]
    gql("mutation($d:DiscountAutomaticBasicInput!){discountAutomaticBasicCreate(automaticBasicDiscount:$d){userErrors{field message}}}",
        {"d": {"title": KIT_TITLE, "startsAt": datetime.datetime.now(datetime.timezone.utc).isoformat(),
               "minimumRequirement": {"quantity": {"greaterThanOrEqualToQuantity": "3"}},
               "customerGets": {"value": {"percentage": 0.1}, "items": {"collections": {"add": ids}}}}})
    print("discount created")

COLLECTION_TEXT = {
    "chargers": "Wall, desk, car and wireless chargers, from 15 W to 100 W.",
    "cables": "Braided cables for charging and data, 0.3 m to 3 m.",
    "power-banks": "Pocket batteries to laptop-size packs, 3,000 to 30,000 mAh.",
    "hubs": "Add the ports a thin laptop or phone is missing.",
    "mounts-cases": "Mounts, stands, cases and desk accessories.",
}
CONTACT_TEXT = ("<p>Voltzeno is a demo store: products are fictional and no orders are fulfilled. "
                "Questions about this portfolio project can be sent with the form below.</p>")

def texts():
    for handle, text in COLLECTION_TEXT.items():
        c = gql("query($h:String!){collectionByIdentifier(identifier:{handle:$h}){id descriptionHtml}}", {"h": handle})["collectionByIdentifier"]
        if not c["descriptionHtml"]:
            gql("mutation($input:CollectionInput!){collectionUpdate(input:$input){userErrors{field message}}}",
                {"input": {"id": c["id"], "descriptionHtml": f"<p>{text}</p>"}})
        print("collection text", handle, "kept" if c["descriptionHtml"] else "set")
    contact = next(p for p in gql("{pages(first:50){nodes{id handle body}}}")["pages"]["nodes"] if p["handle"] == "contact")
    if not contact["body"]:
        gql("mutation($id:ID!,$p:PageUpdateInput!){pageUpdate(id:$id,page:$p){userErrors{field message}}}",
            {"id": contact["id"], "p": {"body": CONTACT_TEXT}})
    print("contact text", "kept" if contact["body"] else "set")

if __name__ == "__main__":
    pages()
    menus()
    discount()
    texts()

def collection_images():
    """Cover each collection with its first product photo, and hide the empty-theme 'Home page' collection."""
    for c in gql("{collections(first:20){nodes{id handle image{url} products(first:20){nodes{featuredMedia{preview{image{url}}}}}}}}")["collections"]["nodes"]:
        if c["handle"] == "frontpage":
            online = next(p["id"] for p in gql("{publications(first:10){nodes{id name}}}")["publications"]["nodes"] if p["name"] == "Online Store")
            gql("mutation($id:ID!,$input:[PublicationInput!]!){publishableUnpublish(id:$id,input:$input){userErrors{field message}}}",
                {"id": c["id"], "input": [{"publicationId": online}]})
            print("frontpage collection hidden from the online store")
        elif c["handle"] in COLLECTION_TEXT and not c["image"]:
            url = next((p["featuredMedia"]["preview"]["image"]["url"] for p in c["products"]["nodes"] if p["featuredMedia"]), None)
            if url:
                gql("mutation($input:CollectionInput!){collectionUpdate(input:$input){userErrors{field message}}}",
                    {"input": {"id": c["id"], "image": {"src": url}}})
                print("collection image set", c["handle"])

if __name__ == "__main__":
    collection_images()
