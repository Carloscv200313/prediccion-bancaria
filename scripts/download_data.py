"""Acquire the original UCI distribution without modifying team files."""
import csv,datetime,hashlib,io,json,urllib.request,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];dest=ROOT/'data/source';dest.mkdir(parents=True,exist_ok=True)
url='https://archive.ics.uci.edu/static/public/222/bank+marketing.zip'
archive=urllib.request.urlopen(url,timeout=60).read();(dest/'uci_bank_marketing.zip').write_bytes(archive)
z=zipfile.ZipFile(io.BytesIO(archive));additional=zipfile.ZipFile(io.BytesIO(z.read('bank-additional.zip')))
raw=additional.read('bank-additional/bank-additional-full.csv')
for name in ['bank-additional-full.csv','bank-additional-names.txt']:(dest/name).write_bytes(additional.read('bank-additional/'+name))
parsed=list(csv.reader(io.StringIO(raw.decode()),delimiter=';'));localpath=ROOT/'bank-additional-full.csv';local=localpath.read_bytes();same=list(csv.reader(io.StringIO(local.decode()),delimiter=','))==parsed
manifest={'url':url,'retrieved_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'license':'CC BY 4.0','license_source':'https://archive.ics.uci.edu/dataset/222/bank+marketing','official_bytes':len(raw),'official_sha256':hashlib.sha256(raw).hexdigest(),'local_bytes':len(local),'local_sha256':hashlib.sha256(local).hexdigest(),'same_parsed_rows_in_order':same,'rows':len(parsed)-1,'columns':len(parsed[0]),'separator':';'}
assert manifest['rows']==41188 and manifest['columns']==21
out=ROOT/'artifacts/metrics';out.mkdir(parents=True,exist_ok=True);(out/'source_manifest.json').write_text(json.dumps(manifest,indent=2));print(json.dumps(manifest,indent=2))
