#!/usr/bin/env python3
"""Download Wikimedia Commons images only when their listed license is allow-listed."""
import argparse,json,pathlib,re,sys,time,urllib.parse,urllib.request
p=argparse.ArgumentParser(); p.add_argument("--input",required=True); a=p.parse_args()
root=pathlib.Path(a.input); story_path=root/"story.json"; story=json.loads(story_path.read_text(encoding="utf-8"))
queries=story.get("media_queries",[])
if not isinstance(queries,list) or not queries: sys.exit("Add media_queries to story.json before asset retrieval.")
scene_dir=root/"scenes"; scene_dir.mkdir(parents=True,exist_ok=True); existing=story.setdefault("media",[])
seen={str(x.get("source_url","")) for x in existing}; allowed={"public domain","cc0","cc by 4.0","cc by-sa 4.0"}
headers={"User-Agent":"VIRAL-WORLD-ShortsPipeline/1.0 (media provenance and license tracking)"}
def get_json(url):
    req=urllib.request.Request(url,headers=headers)
    with urllib.request.urlopen(req,timeout=45) as r: return json.loads(r.read().decode("utf-8"))
def clean(v): return re.sub(r"<[^>]+>"," ",str(v or "")).strip()
for query in queries:
    params={"action":"query","format":"json","generator":"search","gsrsearch":"filetype:bitmap "+str(query),"gsrnamespace":"6","gsrlimit":"15","prop":"imageinfo","iiprop":"url|extmetadata","iiurlwidth":"1600"}
    payload=get_json("https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode(params)); chosen=None
    for page in payload.get("query",{}).get("pages",{}).values():
        info=(page.get("imageinfo") or [{}])[0]; meta=info.get("extmetadata",{})
        lic=clean(meta.get("LicenseShortName",{}).get("value","")).lower().replace("creative commons","cc").strip()
        if lic in allowed and (info.get("thumburl") or info.get("url")): chosen=(page,info,meta,lic); break
    if not chosen: sys.exit(f"No approved-license Commons image found for: {query}")
    page,info,meta,lic=chosen; source="https://commons.wikimedia.org/wiki/"+urllib.parse.quote(page["title"].replace(" ","_"))
    if source in seen: continue
    image_url=info.get("thumburl") or info.get("url"); ext=pathlib.Path(urllib.parse.urlparse(image_url).path).suffix.lower()
    if ext not in {".jpg",".jpeg",".png",".webp"}: ext=".jpg"
    filename=f"{len(existing)+1:02d}{ext}"; dest=scene_dir/filename
    req=urllib.request.Request(image_url,headers=headers)
    with urllib.request.urlopen(req,timeout=90) as r,dest.open("wb") as out: out.write(r.read())
    license_url=clean(meta.get("LicenseUrl",{}).get("value",""))
    if not license_url.startswith("https://"):
        if lic=="cc0": license_url="https://creativecommons.org/publicdomain/zero/1.0/"
        elif lic=="public domain": license_url="https://commons.wikimedia.org/wiki/Commons:Licensing"
        else:
            dest.unlink(missing_ok=True); sys.exit("Missing HTTPS license URL for "+page["title"])
    existing.append({"file":"scenes/"+filename,"source_url":source,"creator":clean(meta.get("Artist",{}).get("value","Unknown creator")) or "Unknown creator","license":lic,"license_url":license_url,"query":str(query)})
    seen.add(source); time.sleep(1)
story_path.write_text(json.dumps(story,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(f"Media records ready: {len(existing)}")
