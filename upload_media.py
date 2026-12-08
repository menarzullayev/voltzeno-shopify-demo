"""Put the cut-out photos and the 3D models on the products. Safe to re-run.

Old photos are only detached from the product (they stay in the store's Files), never deleted.
"""
import pathlib, shutil, tempfile, time, urllib.request, uuid

from import_products import IMAGES, SLUGS, catalog, gql, image_files, progress

CUTOUT = IMAGES / "cutout"
MODELS = pathlib.Path(__file__).parent / "models3d"
MEDIA = ("query($h:String!){productByIdentifier(identifier:{handle:$h}){id media(first:20){nodes{id alt mediaContentType status "
         "... on MediaImage{image{url}}}} variants(first:10){nodes{id title media(first:1){nodes{id}}}}}}")

def stage(path, mime, resource):
    spec = {"filename": path.name, "mimeType": mime, "resource": resource, "httpMethod": "POST", "fileSize": str(path.stat().st_size)}
    target = gql("mutation($input:[StagedUploadInput!]!){stagedUploadsCreate(input:$input){stagedTargets{url resourceUrl parameters{name value}} userErrors{field message}}}",
                 {"input": [spec]})["stagedUploadsCreate"]["stagedTargets"][0]
    boundary = uuid.uuid4().hex
    body = b"".join(f'--{boundary}\r\nContent-Disposition: form-data; name="{p["name"]}"\r\n\r\n{p["value"]}\r\n'.encode() for p in target["parameters"])
    body += (f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{path.name}"\r\nContent-Type: {mime}\r\n\r\n').encode()
    body += path.read_bytes() + f"\r\n--{boundary}--\r\n".encode()
    request = urllib.request.Request(target["url"], data=body, method="POST", headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    urllib.request.urlopen(request, timeout=180).read()
    return target["resourceUrl"]

def add(product_id, entries):
    gql("mutation($p:ProductUpdateInput!,$m:[CreateMediaInput!]){productUpdate(product:$p,media:$m){userErrors{field message}}}",
        {"p": {"id": product_id}, "m": entries})

def ready(handle, ids):
    for _ in range(40):
        product = gql(MEDIA, {"h": handle})["productByIdentifier"]
        states = {m["id"]: m["status"] for m in product["media"]["nodes"] if m["id"] in ids}
        assert "FAILED" not in states.values(), f"{handle}: media failed"
        if all(s == "READY" for s in states.values()):
            return product
        time.sleep(3)
    raise RuntimeError(f"{handle}: media not ready")

def view_of(alt):
    return alt.rsplit(", ", 1)[-1].replace(" view", "")

def update(handle, tmp):
    title = catalog.BY_HANDLE[handle]["title"]
    product = gql(MEDIA, {"h": handle})["productByIdentifier"]
    media = product["media"]["nodes"]
    cut = [m for m in media if m["mediaContentType"] == "IMAGE" and "-cut" in (m.get("image") or {}).get("url", "")]
    have = {view_of(m["alt"]) for m in cut}
    sources = {f.stem.rsplit("-", 1)[1]: CUTOUT / f.name for f in image_files(handle) if (CUTOUT / f.name).is_file()}
    entries = []
    for view, source in sources.items():
        if view not in have:
            copy = pathlib.Path(tmp) / f"{source.stem}-cut.png"
            shutil.copy2(source, copy)
            entries.append({"originalSource": stage(copy, "image/png", "IMAGE"), "alt": f"{title}, {view} view", "mediaContentType": "IMAGE"})
    model = MODELS / f"{handle}.glb"
    if model.is_file() and not any(m["mediaContentType"] == "MODEL_3D" for m in media):
        entries.append({"originalSource": stage(model, "model/gltf-binary", "MODEL_3D"), "alt": f"{title} in 3D", "mediaContentType": "MODEL_3D"})
    before = {m["id"] for m in media}
    if entries:
        add(product["id"], entries)
        product = gql(MEDIA, {"h": handle})["productByIdentifier"]
        product = ready(handle, {m["id"] for m in product["media"]["nodes"]} - before)
        media = product["media"]["nodes"]
    new = {view_of(m["alt"]): m for m in media if m["mediaContentType"] == "IMAGE" and "-cut" in (m.get("image") or {}).get("url", "")}
    # Detach (not delete) the old photos that now have a cut-out replacement.
    old = [m["id"] for m in media if m["mediaContentType"] == "IMAGE" and view_of(m["alt"]) in new and m["id"] != new[view_of(m["alt"])]["id"]]
    if old:
        gql("mutation($f:[FileUpdateInput!]!){fileUpdate(files:$f){userErrors{field message}}}",
            {"f": [{"id": i, "referencesToRemove": [product["id"]]} for i in old]})
    # Order: main photo first, then other angles, the 3D model, the close-up last.
    rank = lambda m: (
        2 if m["mediaContentType"] == "MODEL_3D" else {"main": 0, "detail": 3}.get(view_of(m["alt"]), 1))
    wanted = sorted((m for m in media if m["id"] not in old), key=rank)
    gql("mutation($id:ID!,$moves:[MoveInput!]!){productReorderMedia(id:$id,moves:$moves){userErrors{field message}}}",
        {"id": product["id"], "moves": [{"id": m["id"], "newPosition": str(i)} for i, m in enumerate(wanted)]})
    for variant in product["variants"]["nodes"]:
        target = new.get("cloud") if variant["title"] == "Cloud" else None
        if target and not any(m["id"] == target["id"] for m in variant["media"]["nodes"]):
            gql("mutation($p:ID!,$v:[ProductVariantAppendMediaInput!]!){productVariantAppendMedia(productId:$p,variantMedia:$v){userErrors{field message}}}",
                {"p": product["id"], "v": [{"variantId": variant["id"], "mediaIds": [target["id"]]}]})
    return len(entries), len(old)

def posters(tmp):
    """Shopify's own preview of a 3D model has a white box behind it, so a transparent render replaces it."""
    query = "query($h:String!){productByIdentifier(identifier:{handle:$h}){media(first:20){nodes{id mediaContentType preview{image{url}}}}}}"
    for render in sorted((MODELS / "posters").glob("*.png")):
        nodes = gql(query, {"h": render.stem})["productByIdentifier"]["media"]["nodes"]
        model = next((m for m in nodes if m["mediaContentType"] == "MODEL_3D"), None)
        if not model or "-poster" in ((model["preview"] or {}).get("image") or {}).get("url", ""):
            continue
        copy = pathlib.Path(tmp) / f"{render.stem}-poster.png"
        shutil.copy2(render, copy)
        gql("mutation($f:[FileUpdateInput!]!){fileUpdate(files:$f){userErrors{field message}}}",
            {"f": [{"id": model["id"], "previewImageSource": stage(copy, "image/png", "IMAGE")}]})
        print("3D poster", render.stem, flush=True)

def collections():
    for c in gql("{collections(first:20){nodes{id handle products(first:20){nodes{featuredMedia{preview{image{url}}}}}}}}")["collections"]["nodes"]:
        url = next((p["featuredMedia"]["preview"]["image"]["url"] for p in c["products"]["nodes"]
                    if p["featuredMedia"] and "-cut" in p["featuredMedia"]["preview"]["image"]["url"]), None)
        if url and c["handle"] != "frontpage":
            gql("mutation($input:CollectionInput!){collectionUpdate(input:$input){userErrors{field message}}}",
                {"input": {"id": c["id"], "image": {"src": url}}})
            print("collection cover", c["handle"], flush=True)

def main():
    handles = [h for h in catalog.BY_HANDLE if any((CUTOUT / f.name).is_file() for f in image_files(h))]
    start = time.monotonic()
    with tempfile.TemporaryDirectory() as tmp:
        for n, handle in enumerate(handles, 1):
            added, detached = update(handle, tmp)
            progress("media", n, len(handles), start, f"{handle} +{added} -{detached}")
        posters(tmp)
    collections()
    print("DONE")

if __name__ == "__main__":
    main()
