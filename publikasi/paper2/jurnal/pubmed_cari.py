import json, sys, time, urllib.parse, urllib.request
BASE = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
Q = {
 "Q1": '("RR interval"[tiab] OR "RR intervals"[tiab] OR "inter-beat interval"[tiab] OR "interbeat interval"[tiab] OR "heart rate variability"[tiab]) AND ("atrial fibrillation"[tiab] OR "atrial flutter"[tiab]) AND ("sinus tachycardia"[tiab])',
 "Q2": '("atrial fibrillation"[tiab]) AND (detection[tiab] OR classifier[tiab] OR classification[tiab] OR algorithm[tiab]) AND (exercise[tiab] OR "physical activity"[tiab]) AND ("false positive"[tiab] OR "false positives"[tiab] OR "false alarm"[tiab] OR "false alarms"[tiab] OR specificity[tiab]) AND (ECG[tiab] OR electrocardiogram[tiab] OR wearable[tiab])',
 "Q3": '("MIT-BIH"[tiab] OR "AFDB"[tiab]) AND ("atrial fibrillation"[tiab] OR "atrial flutter"[tiab]) AND ("sinus tachycardia"[tiab] OR exercise[tiab] OR "out-of-distribution"[tiab] OR "external validation"[tiab] OR generalization[tiab] OR generalisation[tiab])',
 "Q4": '("atrial flutter"[tiab]) AND ("RR interval"[tiab] OR "RR intervals"[tiab] OR "inter-beat"[tiab]) AND (detection[tiab] OR classification[tiab] OR classifier[tiab] OR "deep learning"[tiab] OR "machine learning"[tiab])',
}
def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "lit-search-script"}), timeout=60) as r:
        return json.loads(r.read())
out = {}
for k, q in Q.items():
    es = get(BASE + "esearch.fcgi?" + urllib.parse.urlencode(dict(db="pubmed", term=q, retmax=200, retmode="json")))
    ids = es["esearchresult"]["idlist"]; n = int(es["esearchresult"]["count"])
    time.sleep(0.4)
    items = []
    for i in range(0, len(ids), 100):
        sm = get(BASE + "esummary.fcgi?" + urllib.parse.urlencode(dict(db="pubmed", id=",".join(ids[i:i+100]), retmode="json")))
        for pid in ids[i:i+100]:
            d = sm["result"][pid]
            items.append(dict(pmid=pid, year=d.get("pubdate","")[:4], title=d.get("title",""), journal=d.get("source",""),
                              first=(d.get("authors") or [{}])[0].get("name",""), doi=next((a["value"] for a in d.get("articleids",[]) if a["idtype"]=="doi"), "")))
        time.sleep(0.4)
    out[k] = dict(query=q, count=n, items=items)
    print(k, n)
json.dump(dict(tanggal=time.strftime("%Y-%m-%d %H:%M %Z"), hasil=out), open("pubmed.json","w"), indent=1, ensure_ascii=False)
