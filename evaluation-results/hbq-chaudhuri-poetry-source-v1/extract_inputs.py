"""Extract numbered poems from the retained PDF without reading ratings."""
import hashlib, json, re, runpy, zipfile
from pathlib import Path
import fitz

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'input-only-v1'
PDF_SHA='1d6e474962908741f3b254fa5eb76559ad2ba181e5bb5967ab5cec871d224fc3'
DETAIL_SHA='d15b6d04350100520e2d99cf41bea67aec86050d638ef949cc76341272255288'
def h(b):return hashlib.sha256(b).hexdigest()
def main():
    pdf=(ROOT/'Stimuli.pdf').read_bytes(); details=(ROOT/'Stimuli_Details.xlsx').read_bytes()
    if h(pdf)!=PDF_SHA or h(details)!=DETAIL_SHA:raise ValueError('Source changed')
    helper=runpy.run_path(str(ROOT/'inspect_metadata.py'))
    with zipfile.ZipFile(ROOT/'Stimuli_Details.xlsx') as z:
        rows=[r for n,r in helper['rows'](z,{'A','E','F','G'}) if n!='1' and r]
        lookup=helper['strings'](z,{int(r['E'][1]) for r in rows})
    expected={int(r['A'][1]):r for r in rows}
    if len(rows)!=25 or set(expected)!=set(range(1,26)):raise ValueError('Unexpected inventory')
    doc=fitz.open(stream=pdf,filetype='pdf');poems={};active=None;practice=False
    try:
        for page in doc:
            for block in page.get_text('blocks'):
                text=block[4]
                if re.match(r'^\s*PRACTICE\s*_?\s*POEM',text,re.I):active=None;practice=True;break
                match=re.match(r'^\s*Poem\s*(\d{1,2})(?:[^\d]|$)',text,re.I)
                if match:
                    active=int(match.group(1))
                    if active in poems:raise ValueError('Repeated heading')
                    poems[active]=[]
                elif active is not None:
                    poems[active].extend(line.strip() for line in text.splitlines() if line.strip())
    finally:doc.close()
    if not practice or set(poems)!=set(expected):raise ValueError('Incomplete PDF extraction')
    outputs={}
    for i in sorted(poems):
        lines=poems[i];row=expected[i]
        if len(lines)!=int(row['F'][1]) or helper['norm'](lines[0])!=helper['norm'](lookup[int(row['E'][1])]):
            raise ValueError('First line or line count differs')
        outputs[i]=('\n'.join(lines)+'\n').encode('utf8')
    if len({h(b) for b in outputs.values()})!=25:raise ValueError('Duplicate text')
    OUT.mkdir(exist_ok=False)
    records=[]
    for i,b in outputs.items():
        file=OUT/f'poem-{i:02}.txt'
        with file.open('xb') as f:f.write(b)
        records.append({'id':i,'path':file.name,'sha256':h(b),'lines':len(poems[i]),
                        'whitespace_word_count':len(b.decode().split()),'source_reported_word_count':int(expected[i]['G'][1])})
    manifest={'policy':'pdf_numbered_poetry_inputs_v1','pdf_sha256':PDF_SHA,'details_sha256':DETAIL_SHA,
              'extraction':'PyMuPDF block order; numbered headings omitted; strip line edges, join with LF; stop at practice heading',
              'items':records,'rating_values_read':False,'historical_display_verified':False,
              'license_or_hosted_processing_verified':False}
    b=(json.dumps(manifest,indent=2,sort_keys=True)+'\n').encode()
    with (OUT/'manifest.json').open('xb') as f:f.write(b)
    print(json.dumps({'items':len(records),'manifest_sha256':h(b),'provider_contact':False,'rating_values_read':False}))
if __name__=='__main__':main()
