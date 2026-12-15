"""Inspect study geometry using only identifier and condition columns."""
import argparse, collections, hashlib, json, zipfile
from pathlib import Path
from xml.etree import ElementTree as E

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--source',type=Path,required=True)
parser.add_argument('--output',type=Path,required=True)
args=parser.parse_args()
data=args.source.read_bytes()
if hashlib.sha256(data).hexdigest()!='89855eda2d06fa553cf60a975ccdd1217ef434cc85ec24af0df63f3bdd6ead2c':
    raise ValueError('source bytes changed')
n='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
with zipfile.ZipFile(__import__('io').BytesIO(data)) as z:
    rows=[];needed=set()
    for _,el in E.iterparse(z.open('xl/worksheets/sheet1.xml'),events=('end',)):
        if el.tag!=n+'row':continue
        if el.get('r')!='1':
            row={}
            for c in el.findall(n+'c'):
                col=''.join(ch for ch in c.get('r','') if ch.isalpha())
                if col=='K':
                    row['_imagery_present']=(c.find(n+'v') is not None and c.findtext(n+'v') is not None)
                if col in {'A','C','D','E','F','G'}:
                    typ,val=c.get('t'),c.findtext(n+'v')
                    if typ=='s' and val is not None:needed.add(int(val))
                    row[col]=(typ,val)
            rows.append(row)
        el.clear()
    strings={};idx=0
    for _,el in E.iterparse(z.open('xl/sharedStrings.xml'),events=('end',)):
        if el.tag==n+'si':
            if idx in needed:strings[idx]=''.join(x.text or '' for x in el.iter(n+'t'))
            idx+=1;el.clear()
    def decode(cell):
        typ,val=cell
        return strings[int(val)] if typ=='s' and val is not None else val
    decoded=[{k:(v if k=='_imagery_present' else decode(v)) for k,v in row.items()} for row in rows]
    if any(not all(k in row and row[k] is not None for k in ('A','C','D','E','F')) for row in decoded):
        raise ValueError('missing identifier or condition')
    language=collections.Counter(row['C'] for row in decoded)
    form=collections.Counter(row['D'] for row in decoded)
    theme=collections.Counter(row['E'] for row in decoded)
    groups=collections.defaultdict(set)
    for row in decoded:groups[(row['C'],row['D'])].add(row['F'])
    triples=collections.Counter((row['A'],row['C'],row['D'],row['F']) for row in decoded)
    poems={row['F'] for row in decoded}
    subjects={row['A'] for row in decoded}
    group_forms=collections.defaultdict(set)
    poem_language=collections.defaultdict(set)
    for row in decoded:
        group_forms[(row['C'],row['F'],row['A'])].add(row['D'])
        poem_language[row['C']].add(row['F'])
    if set(language)!={'CN','EN'} or set(form)!={'Poem','Para'} or len(subjects)!=75:
        raise ValueError('unexpected condition labels')
    pairs_by_language={}
    for lang,keys in poem_language.items():
        per_poem=[sum(group_forms[(lang,poem,person)]=={'Poem','Para'} for person in subjects) for poem in keys]
        pairs_by_language[lang]={'poems':len(keys),'paired_observations':sum(per_poem),
                                 'paired_readers_per_poem_range':[min(per_poem),max(per_poem)]}
    result={'source_sha256':hashlib.sha256(data).hexdigest(),'rows':len(decoded),
            'distinct_participant_keys':len({row['A'] for row in decoded}),
            'language_row_counts':dict(language),'form_row_counts':dict(form),'theme_row_counts':dict(theme),
            'poem_keys_per_language_form':{str(k):len(v) for k,v in groups.items()},
            'distinct_poem_keys':len(poems),'poem_key_character_length_range':[min(map(len,poems)),max(map(len,poems))],
            'duplicate_participant_language_form_poem_rows':sum(v-1 for v in triples.values()),
            'complete_form_pairs_by_language':pairs_by_language,
            'rows_with_imagery_cell_value_present':sum(bool(row.get('_imagery_present')) for row in decoded),
            'expected_full_matrix_rows':len(subjects)*len(poems)*2,
            'row_xml_parsed':True,'rating_values_interpreted':False,'participant_or_poem_identifiers_output':False,
            'limitations':['Identifiers are stored keys, not verified stimulus texts or personal identities.',
                           'No individual ratings, poems, use rights, prior exposure or reference alignment verified.']}
    raw=(json.dumps(result,indent=2,sort_keys=True,ensure_ascii=False)+'\n').encode()
    with args.output.open('xb') as f:f.write(raw)
    print(json.dumps(result,sort_keys=True,ensure_ascii=False))
    print('sha256',hashlib.sha256(raw).hexdigest())
