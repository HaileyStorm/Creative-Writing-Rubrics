"""Check keys and text-location metadata without interpreting reader ratings."""
import argparse, collections, hashlib, io, json, unicodedata, zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
import fitz

N='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
PINS={'DATASET.xlsx':'3a3509c775e7ba010e81c2eebbab7482eec76258f7b0bbeccab00315b25959f7',
      'Stimuli_Details.xlsx':'d15b6d04350100520e2d99cf41bea67aec86050d638ef949cc76341272255288',
      'Stimuli.pdf':'1d6e474962908741f3b254fa5eb76559ad2ba181e5bb5967ab5cec871d224fc3'}
def rows(z,columns):
    with z.open('xl/worksheets/sheet1.xml') as f:
        for _,el in ET.iterparse(f,events=('end',)):
            if el.tag!=N+'row': continue
            row={}
            for c in el.findall(N+'c'):
                col=''.join(v for v in c.get('r','') if v.isalpha())
                if col in columns: row[col]=(c.get('t'),c.findtext(N+'v'))
            yield el.get('r'),row
            el.clear()
def strings(z,wanted):
    out={};i=0
    with z.open('xl/sharedStrings.xml') as f:
        for _,el in ET.iterparse(f,events=('end',)):
            if el.tag!=N+'si':continue
            if i in wanted:out[i]=''.join(t.text or '' for t in el.iter(N+'t'))
            i+=1;el.clear()
            if len(out)==len(wanted):break
    if len(out)!=len(wanted):raise ValueError('Missing string')
    return out
def norm(s):return ''.join(c for c in unicodedata.normalize('NFKC',s).casefold() if c.isalnum())
def main():
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
    raw={name:(a.source/name).read_bytes() for name in PINS}
    if any(hashlib.sha256(raw[k]).hexdigest()!=v for k,v in PINS.items()):raise ValueError('Source changed')
    with zipfile.ZipFile(io.BytesIO(raw['DATASET.xlsx'])) as z:
        data=[row for n,row in rows(z,{'A','B'}) if n!='1' and row]
    with zipfile.ZipFile(io.BytesIO(raw['Stimuli_Details.xlsx'])) as z:
        detail=[row for n,row in rows(z,{'A','B','E'}) if n!='1' and row]
        wanted={int(r[k][1]) for r in detail for k in ('B','E') if k in r and r[k][0]=='s'}
        lookup=strings(z,wanted)
    if any(set(r)!={'A','B'} for r in data) or any(set(r)!={'A','B','E'} for r in detail):raise ValueError('Incomplete keys')
    keys=[(r['A'],r['B']) for r in data];participants={x for x,_ in keys};poems={x for _,x in keys}
    details={r['A'] for r in detail}; matrix=collections.Counter(keys)
    missing={(person,poem) for person in participants for poem in poems if (person,poem) not in matrix}
    duplicates={k for k,v in matrix.items() if v>1}
    singleton_counts=collections.Counter(collections.Counter(poem for (person,poem),v in matrix.items() if v==1).values())
    doc=fitz.open(stream=raw['Stimuli.pdf'],filetype='pdf');pages=[norm(p.get_text()) for p in doc];doc.close()
    def found(v):
        if v[0]!='s':raise ValueError('Unexpected text type')
        query=norm(lookup[int(v[1])])
        return [i for i,page in enumerate(pages) if query and query in page]
    title_matches=[];first_matches=[];same_page=0
    for r in detail:
        t=found(r['B']);f=found(r['E']);title_matches.append(len(t));first_matches.append(len(f))
        if len(t)==len(f)==1 and t[0]==f[0]:same_page+=1
    result={'source_sha256':PINS,'rating_rows':len(data),'participant_keys':len(participants),'rating_poem_keys':len(poems),
            'details_rows':len(detail),'details_poem_keys':len(details),'exact_stored_poem_key_intersection':len(poems&details),
            'distinct_participant_poem_pairs':len(matrix),'duplicate_participant_poem_rows':sum(v-1 for v in matrix.values()),
            'duplicated_keys':len(duplicates),'missing_participant_poem_keys':len(missing),
            'participants_with_duplicates':len({p for p,_ in duplicates}),
            'participants_with_missing':len({p for p,_ in missing}),
            'participants_with_both':len({p for p,_ in duplicates}&{p for p,_ in missing}),
            'distinct_poems_with_duplicate_keys':len({q for _,q in duplicates}),
            'distinct_poems_with_missing_keys':len({q for _,q in missing}),
            'poems_with_both_duplicate_and_missing_keys':len({q for _,q in duplicates}&{q for _,q in missing}),
            'single_record_participant_counts_per_poem':{str(k):v for k,v in sorted(singleton_counts.items())},
            'complete_participant_poem_matrix':len(matrix)==len(participants)*len(poems),
            'pdf_page_count':len(pages),'titles_on_exactly_one_page':title_matches.count(1),
            'titles_on_no_page':title_matches.count(0),'titles_on_multiple_pages':sum(v>1 for v in title_matches),
            'first_lines_on_exactly_one_page':first_matches.count(1),'unique_title_and_first_line_on_same_page':same_page,
            'matching_normalization':'NFKC, casefold, retain alphanumeric characters',
            'reader_ratings_interpreted':False,'participant_ids_output':False,'poem_text_output':False,
            'limitations':['Key agreement does not authenticate historical presentation.',
                           'Page-level title/first-line matching does not establish full text identity or reuse rights.',
                           'No numerical reader ratings, source-population exposure or prior-request overlap assessed.']}
    b=(json.dumps(result,indent=2,sort_keys=True)+'\n').encode()
    with a.output.open('xb') as f:f.write(b)
    print(hashlib.sha256(b).hexdigest())
if __name__=='__main__':main()
