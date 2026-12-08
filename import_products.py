"""Put catalog.py into the dev store: products, images, metafields, collections. Safe to re-run.

Run: python import_products.py            (create and update)
     python import_products.py --check    (local data check only, no network)
Writes worker/catalog.json from the same data at the end.
"""
import json, pathlib, shutil, subprocess, sys, tempfile, time, urllib.request, uuid

import catalog

STORE = "voltzeno-demo.myshopify.com"
HERE = pathlib.Path(__file__).parent
IMAGES = HERE / "images"
SHOPIFY = shutil.which("shopify.cmd") or shutil.which("shopify")
# The first eight products have older image file names.
SLUGS = {"volt-cube-65w": "charger", "flux-pad-3-in-1": "pad", "loop-240w-cable": "cable", "stratum-10k": "bank",
         "port-eight-hub": "hub", "grip-mag-mount": "mount", "shell-buds-case": "case", "rise-stand": "stand"}

# key: (name, Shopify type)
METAFIELDS = {
    "features": ("Key features", "list.single_line_text_field"),
    "benefits": ("Benefit icons (icon|text)", "list.single_line_text_field"),
    "in_box": ("What is in the box", "list.single_line_text_field"),
    "works_with": ("Works with", "list.single_line_text_field"),
    "specs": ("Specifications", "json"),
    "faq": ("Product FAQ", "json"),
    "sample_reviews": ("Sample reviews (invented, demo)", "json"),
    "cross_sell": ("Goes well with", "list.product_reference"),
}

def image_files(handle):
    slug = SLUGS.get(handle, handle)
    views = catalog.BY_HANDLE[handle]["views"] + ["main", "side", "detail", "top", "cloud", "volt"]
    files = [IMAGES / f"voltzeno-{slug}-{view}.png" for view in dict.fromkeys(views)]
    return [f for f in files if f.is_file()]

def description_html(item):
    return f"<p>{item['description']}</p><p>Fictional demo product. No real orders are fulfilled.</p>"

def metafield_values(item, ids):
    values = {
        "features": item["features"], "benefits": catalog.benefits(item), "in_box": item["in_box"],
        "works_with": item["works_with"], "specs": item["specs"], "faq": catalog.faq(item),
        "sample_reviews": catalog.reviews(item), "cross_sell": [ids[h] for h in catalog.cross_sell(item["handle"])],
    }
    # Shopify rejects an empty list, so an empty value is simply not set.
    return [{"ownerId": ids[item["handle"]], "namespace": "voltzeno", "key": key, "type": METAFIELDS[key][1], "value": json.dumps(value)}
            for key, value in values.items() if value]

def worker_catalog():
    return [{"handle": i["handle"], "title": i["title"], "type": i["type"], "price": float(i["price"]),
             "available": not i["sold_out"], "description": i["description"], "worksWith": i["works_with"],
             "specs": i["specs"], "inBox": i["in_box"]} for i in catalog.PRODUCTS]

def gql(query, variables=None):
    with tempfile.TemporaryDirectory() as tmp:
        q, v, o = (pathlib.Path(tmp) / n for n in ("q.graphql", "v.json", "o.json"))
        q.write_text(query, encoding="utf-8")
        v.write_text(json.dumps(variables or {}), encoding="utf-8")
        cmd = [SHOPIFY, "store", "execute", "--store", STORE, "--query-file", str(q), "--variable-file", str(v),
               "--output-file", str(o), "--no-color"]
        if query.lstrip().startswith("mutation"):
            cmd.append("--allow-mutations")
        run = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180)
        if run.returncode or not o.exists():
            raise RuntimeError((run.stdout + run.stderr)[-1500:])
        data = json.loads(o.read_text(encoding="utf-8"))
    data = data.get("data", data)
    for value in data.values():
        if isinstance(value, dict) and value.get("userErrors"):
            raise RuntimeError(json.dumps(value["userErrors"]))
    return data

def upload(files):
    inputs = [{"filename": f.name, "mimeType": "image/png", "resource": "IMAGE", "httpMethod": "POST"} for f in files]
    targets = gql("mutation($input:[StagedUploadInput!]!){stagedUploadsCreate(input:$input){stagedTargets{url resourceUrl parameters{name value}} userErrors{field message}}}",
                  {"input": inputs})["stagedUploadsCreate"]["stagedTargets"]
    for f, target in zip(files, targets):
        boundary = uuid.uuid4().hex
        body = b"".join(f'--{boundary}\r\nContent-Disposition: form-data; name="{p["name"]}"\r\n\r\n{p["value"]}\r\n'.encode()
                        for p in target["parameters"])
        body += (f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{f.name}"\r\n'
                 "Content-Type: image/png\r\n\r\n").encode() + f.read_bytes() + f"\r\n--{boundary}--\r\n".encode()
        req = urllib.request.Request(target["url"], data=body, method="POST",
                                     headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
        urllib.request.urlopen(req, timeout=120).read()
    return [t["resourceUrl"] for t in targets]

def media_input(item, files):
    urls = upload(files)
    return [{"originalSource": u, "alt": f"{item['title']}, {f.stem.rsplit('-', 1)[1]} view"} for u, f in zip(urls, files)]

def create(item):
    colours = item["colours"]
    option = "Color" if colours else "Title"
    values = colours or ["Default Title"]
    variant = {"price": str(item["price"]), "inventoryPolicy": "DENY", "inventoryItem": {"tracked": item["sold_out"]}}
    if item["compare_at"]:
        variant["compareAtPrice"] = str(item["compare_at"])
    product = {
        "handle": item["handle"], "title": item["title"], "productType": item["type"], "vendor": "Voltzeno", "status": "ACTIVE",
        "descriptionHtml": description_html(item),
        "productOptions": [{"name": option, "values": [{"name": v} for v in values]}],
        "variants": [{**variant, "optionValues": [{"optionName": option, "name": v}]} for v in values],
    }
    return gql("mutation($input:ProductSetInput!){productSet(synchronous:true,input:$input){product{id} userErrors{field message}}}",
               {"input": product})["productSet"]["product"]["id"]

def progress(label, n, total, start, current):
    spent = time.monotonic() - start
    print(f"Progress: {label} {n}/{total} ({n / total:.0%}) {current}; elapsed {spent:.0f}s, ETA {spent / n * (total - n):.0f}s", flush=True)

def check():
    summary = catalog.check()
    assert set(SLUGS) <= set(catalog.BY_HANDLE)
    fake_ids = {h: f"gid://shopify/Product/{n}" for n, h in enumerate(catalog.BY_HANDLE)}
    for item in catalog.PRODUCTS:
        assert all(m["value"] not in ("[]", "{}") for m in metafield_values(item, fake_ids))
    with_images = sum(1 for h in catalog.BY_HANDLE if image_files(h))
    print(f"PASSED: {summary}; {with_images} products have local images")

def main():
    check()
    publications = gql("{publications(first:10){nodes{id name}}}")["publications"]["nodes"]
    online = next(p["id"] for p in publications if p["name"] == "Online Store")
    publish = lambda gid: gql("mutation($id:ID!,$input:[PublicationInput!]!){publishablePublish(id:$id,input:$input){userErrors{field message}}}",
                              {"id": gid, "input": [{"publicationId": online}]})

    defined = {d["key"] for d in gql('{metafieldDefinitions(first:50,ownerType:PRODUCT,namespace:"voltzeno"){nodes{key}}}')["metafieldDefinitions"]["nodes"]}
    for key, (name, kind) in METAFIELDS.items():
        if key not in defined:
            gql("mutation($d:MetafieldDefinitionInput!){metafieldDefinitionCreate(definition:$d){userErrors{field message}}}",
                {"d": {"namespace": "voltzeno", "key": key, "name": name, "type": kind, "ownerType": "PRODUCT", "access": {"storefront": "PUBLIC_READ"}}})
            print("definition created:", key, flush=True)

    existing = {}
    for node in gql("{products(first:100){nodes{id handle descriptionHtml media(first:1){nodes{id}}}}}")["products"]["nodes"]:
        existing[node["handle"]] = node
    ids, start, total = {}, time.monotonic(), len(catalog.PRODUCTS)
    for n, item in enumerate(catalog.PRODUCTS, 1):
        handle, node = item["handle"], existing.get(item["handle"])
        ids[handle] = node["id"] if node else create(item)
        files = image_files(handle)
        if files and not (node and node["media"]["nodes"]):
            gql("mutation($p:ProductUpdateInput!,$m:[CreateMediaInput!]){productUpdate(product:$p,media:$m){userErrors{field message}}}",
                {"p": {"id": ids[handle]}, "m": [{**m, "mediaContentType": "IMAGE"} for m in media_input(item, files)]})
        publish(ids[handle])
        progress("products", n, total, start, f"{handle} {'kept' if node else 'created'}")

    start = time.monotonic()
    for n, item in enumerate(catalog.PRODUCTS, 1):
        gql("mutation($m:[MetafieldsSetInput!]!){metafieldsSet(metafields:$m){userErrors{field message}}}",
            {"m": metafield_values(item, ids)})
        progress("metafields", n, total, start, item["handle"])

    for (handle, title), items in catalog.COLLECTIONS.items():
        found = gql("query($h:String!){collectionByIdentifier(identifier:{handle:$h}){id products(first:100){nodes{id}}}}",
                    {"h": handle})["collectionByIdentifier"]
        wanted = [ids[i] for i in items]
        if found:
            gid = found["id"]
            missing = [i for i in wanted if i not in {p["id"] for p in found["products"]["nodes"]}]
            if missing:
                gql("mutation($id:ID!,$p:[ID!]!){collectionAddProducts(id:$id,productIds:$p){userErrors{field message}}}",
                    {"id": gid, "p": missing})
        else:
            gid = gql("mutation($input:CollectionInput!){collectionCreate(input:$input){collection{id} userErrors{field message}}}",
                      {"input": {"handle": handle, "title": title, "products": wanted}})["collectionCreate"]["collection"]["id"]
        publish(gid)
        print(f"collection {handle}: {len(wanted)} products", flush=True)

    (HERE / "worker" / "catalog.json").write_text(json.dumps(worker_catalog(), indent=1) + "\n", encoding="utf-8")
    print("DONE: worker/catalog.json written")

if __name__ == "__main__":
    check() if "--check" in sys.argv else main()
