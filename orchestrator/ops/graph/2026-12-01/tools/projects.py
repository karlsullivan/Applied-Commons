"""Extract every catalogue project page (infobox fields, lead text, links) into JSON."""
import re, html, json, sys, glob, os, collections
def text(s): return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',s))).strip()
out=[]
for p in sorted(glob.glob(sys.argv[1]+"/project-*.html")):
    raw=open(p,encoding="utf-8").read()
    if 'http-equiv="refresh"' in raw: continue
    name=text(re.search(r'<h1 class="title">(.*?)</h1>',raw,re.S).group(1))
    box={text(k):text(v) for k,v in re.findall(r'<tr><th scope="row">(.*?)</th><td>(.*?)</td></tr>',
         (re.search(r'<table class="infobox">(.*?)</table>',raw,re.S) or [None,""])[1] if re.search(r'<table class="infobox">',raw) else "",re.S)}
    m=re.search(r'</div>\s*<p>(.*?)</p>',raw[raw.find('class="notice'):],re.S)
    links=sorted(set(re.findall(r'href="(https?://[^"]+)"',raw)))
    links=[l for l in links if 'creativecommons' not in l and 'github.io/Applied-Commons' not in l]
    needs=box.get("Need") or box.get("Needs","")
    out.append({"name":name,"page":os.path.basename(p),"needs":[n.strip() for n in needs.split(",") if n.strip()],
                "serves":[n.strip() for n in box.get("Serves","").split(",") if n.strip()],"status":box.get("Status",""),
                "licence":box.get("Licence",""),"climates":box.get("Climates",""),"safety":box.get("Safety",""),
                "source":box.get("Source",""),"updated":box.get("Last updated upstream",""),
                "summary":text(m.group(1))[:1500] if m else "","links":links})
json.dump(out,open(sys.argv[2],"w"),indent=1,ensure_ascii=False)
c=collections.Counter(n for o in out for n in o["needs"][:1])
print(len(out)); print(c.most_common())
