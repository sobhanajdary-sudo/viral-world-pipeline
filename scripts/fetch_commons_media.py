#!/usr/bin/env python3
"""Download Wikimedia Commons images with explicit allow-listed license metadata."""
import argparse, json, pathlib, re, sys, time, urllib.parse, urllib.request
p=argparse.ArgumentParser(); p.add_argument("--input",required=True); a=p.parse_args()
root=pathlib.Path(a.input); story_path=root/"story.json"; story=json.loads(story_path.read_text(encoding="utf-8"))
queries=story.get("media_queries",[])
if not isinstance(queries,list) or not queries: sys.exit("Add media_queries to story.json before asset retrieval.")
scene_dir=root/"scenes"; scene_dir.mkdir(parents=True,exist_ok=True); existing=story.setdefault("media",[])
seen={str(x.get("source_url","")) for x in existing}
allowed={"public domain","cc0","cc by 4.0","cc by-sa 4.0","cc by 4.0 international","cc by-sa 4.0 international"}
headers={"User-Agent":"VIRAL-WORLD-ShortsPipeline/1.1 (media provenance and license tracking; contact via repository)"}
def get_json(url):
    req=urllib.request.Request(url,headers=headers)
    with urllib.request.urlopen(req,timeout=45) as r: return json.loads(r.read().decode("utf-8"))
def clean(v): return re.sub(r"<[^>]+>"," ",str(v or "")).strip()
def norm(v):
    x=clean(v).lower().replace("creative commons","cc").replace("attribution-sharealike","by-sa").replace("attribution","by")
    return re.sub(r"\s+"," ",x).strip()
def search(term):
    params={"action":"query","format":"json","generator":"search","gsrsearch":term,"gsrnamespace":"6","gsrlimit":"30","prop":"imageinfo","iiprop":"url|extmetadata","iiurlwidth":"1600"}
    payload=get_json("https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode(params))
    return list(payload.get("query",{}).get("pages",{}).values())
def candidates(q):
    q=str(q)
    terms=[q, re.sub(r"(?i)wikimedia commons|public domain|cc0|cc by(?:-sa)? 4\.0|close-up|close up|image|photo|illustration|on moon","",q).strip()]
    if "retroreflector" in q.lower() or "laser" in q.lower(): terms += ["Apollo lunar laser retroreflector","ALSEP lunar laser ranging reflector","Apollo 11 retroreflector"]
    if "earth" in q.lower() or "moon" in q.lower(): terms += ["Earth and Moon NASA","Apollo Earthrise NASA","Moon surface NASA Apollo"]
    seen_terms=set()
    for term in terms:
        term=re.sub(r"\s+"," ",term).strip()
        if term and term.lower() not in seen_terms:
            seen_terms.add(term.lower())
            try:
                for page in search(term): yield page
            except Exception as exc:
                print(f"Search warning for {term!r}: {exc}",file=sys.stderr)
for query in queries:
    chosen=None
    for page in candidates(query):
        info=(page.get("imageinfo") or [{}])[0]; meta=info.get("extmetadata",{})
        lic=norm(meta.get("LicenseShortName",{}).get("value",""))
        if lic in allowed and (info.get("thumburl") or info.get("url")):
            title=page.get("title","")
            source="https://commons.wikimedia.org/wiki/"+urllib.parse.quote(title.replace(" ","_"))
            if source not in seen: chosen=(page,info,meta,lic,source); break
    if not chosen:
        print(f"No approved-license Commons image found for: {query}",file=sys.stderr)
        continue
    page,info,meta,lic,source=chosen
    image_url=info.get("thumburl") or info.get("url"); ext=pathlib.Path(urllib.parse.urlparse(image_url).path).suffix.lower()
    if ext not in {".jpg",".jpeg",".png",".webp"}: ext=".jpg"
    filename=f"{len(existing)+1:02d}{ext}"; dest=scene_dir/filename
    req=urllib.request.Request(image_url,headers=headers)
    with urllib.request.urlopen(req,timeout=90) as response,dest.open("wb") as out: out.write(response.read())
    license_url=clean(meta.get("LicenseUrl",{}).get("value",""))
    if not license_url.startswith("https://"):
        if lic=="cc0": license_url="https://creativecommons.org/publicdomain/zero/1.0/"
        elif lic=="public domain": license_url="https://commons.wikimedia.org/wiki/Commons:Licensing"
        else:
            dest.unlink(missing_ok=True); print(f"Missing HTTPS license URL for {page.get('title')}",file=sys.stderr); continue
    existing.append({"file":"scenes/"+filename,"source_url":source,"creator":clean(meta.get("Artist",{}).get("value","Unknown creator")) or "Unknown creator","license":lic,"license_url":license_url,"query":str(query)})
    seen.add(source); print(f"Downloaded {page.get('title')} [{lic}]"); time.sleep(1)
if not existing: sys.exit("No approved-license Commons media could be retrieved; no render will be attempted.")
story_path.write_text(json.dumps(story,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(f"Media records ready: {len(existing)}")
