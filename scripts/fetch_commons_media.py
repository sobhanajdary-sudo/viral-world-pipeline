#!/usr/bin/env python3
"""Download topic-matched Commons media with explicit license metadata."""
import argparse,json,pathlib,re,sys,time,urllib.parse,urllib.request
p=argparse.ArgumentParser();p.add_argument("--input",required=True);a=p.parse_args()
root=pathlib.Path(a.input);sp=root/"story.json";story=json.loads(sp.read_text(encoding="utf-8"))
queries=story.get("media_queries",[])
if not isinstance(queries,list) or not queries:sys.exit("No media_queries.")
sd=root/"scenes";sd.mkdir(parents=True,exist_ok=True);media=story.setdefault("media",[])
seen={str(x.get("source_url","")) for x in media}
headers={"User-Agent":"VIRAL-WORLD-ShortsPipeline/1.2 (license-aware media retrieval)"}
def fetch(url):
 req=urllib.request.Request(url,headers=headers)
 with urllib.request.urlopen(req,timeout=60) as r:return r.read()
def meta_search(q):
 params={"action":"query","format":"json","generator":"search","gsrsearch":q,"gsrnamespace":"6","gsrlimit":"15","prop":"imageinfo","iiprop":"url|extmetadata","iiurlwidth":"1600"}
 data=json.loads(fetch("https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode(params)).decode())
 return list(data.get("query",{}).get("pages",{}).values())
def clean(v):return re.sub(r"<[^>]+>"," ",str(v or "")).strip()
def licnorm(v):return re.sub(r"\s+"," ",clean(v).lower()).replace("creative commons","cc")
allowed=("public domain","cc0","cc by 4.0","cc by-sa 4.0")
def add_file(url,source,creator,license_name,license_url,query,filename):
 if source in seen:return False
 data=fetch(url)
 if len(data)<10000:raise RuntimeError("Downloaded image is unexpectedly small.")
 (sd/filename).write_bytes(data)
 media.append({"file":"scenes/"+filename,"source_url":source,"creator":creator,"license":license_name,"license_url":license_url,"query":query})
 seen.add(source);print("Downloaded approved asset:",filename,license_name);return True
# Exact, manually verified public-domain NASA Apollo photograph. Avoid unrelated search hits.
if story.get("id")=="episode-001":
 add_file("https://upload.wikimedia.org/wikipedia/commons/0/08/Apollo_11_Lunar_Laser_Ranging_Experiment.jpg",
 "https://commons.wikimedia.org/wiki/File:Apollo_11_Lunar_Laser_Ranging_Experiment.jpg",
 "NASA","public domain","https://commons.wikimedia.org/wiki/Template:PD-USGov",
 "Apollo 11 lunar laser ranging retroreflector on the Moon","01-apollo-laser-reflector.jpg")
else:
 for q in queries:
  try: pages=meta_search(str(q))
  except Exception as e: print("Search warning:",e,file=sys.stderr);continue
  # Only accept a result whose file title shares a meaningful topic word with the query.
  tokens={x for x in re.findall(r"[a-z0-9]+",str(q).lower()) if len(x)>4 and x not in {"wikimedia","commons","public","domain","close","image","photo","illustration"}}
  for page in pages:
   info=(page.get("imageinfo") or [{}])[0];m=info.get("extmetadata",{});title=page.get("title","").lower()
   if not any(t in title for t in tokens):continue
   license_name=licnorm(m.get("LicenseShortName",{}).get("value",""))
   if not any(license_name.startswith(x) for x in allowed):continue
   license_url=clean(m.get("LicenseUrl",{}).get("value",""))
   if not license_url.startswith("https://"):
    if license_name=="cc0":license_url="https://creativecommons.org/publicdomain/zero/1.0/"
    else:continue
   image_url=info.get("thumburl") or info.get("url")
   if not image_url:continue
   source="https://commons.wikimedia.org/wiki/"+urllib.parse.quote(title.replace(" ","_"))
   try:
    if add_file(image_url,source,clean(m.get("Artist",{}).get("value","Unknown creator")) or "Unknown creator",license_name,license_url,str(q),f"{len(media)+1:02d}.jpg"):break
   except Exception as e:print("Asset warning:",e,file=sys.stderr)
  time.sleep(2)
if not media:sys.exit("No topic-matched asset with an allow-listed license; refusing to render.")
sp.write_text(json.dumps(story,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("Media records ready:",len(media))
