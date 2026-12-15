"""Inspect workbook headers and identifier coverage, without interpreting ratings."""
import argparse, collections, hashlib, json, zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

EXPECTED='e9197d58e9f806cccc994f7db12b5de087f02e38bb1bb941c49f2ae0231df348'
NS='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'

def rows(z,member,allowed):
    with z.open(member) as f:
        for _,el in ET.iterparse(f,events=('end',)):
            if el.tag!=NS+'row': continue
            entries={}
            for cell in el.findall(NS+'c'):
                ref=cell.get('r','');column=''.join(c for c in ref if c.isalpha())
                if column in allowed:
                    entries[column]=(cell.get('t'),cell.findtext(NS+'v'))
            yield el.get('r'),entries
            el.clear()

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    raw=args.source.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=EXPECTED: raise ValueError('Source changed')
    import io
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        data=list(rows(z,'xl/worksheets/sheet1.xml',{'A','B','C'}))
        demographics=list(rows(z,'xl/worksheets/sheet2.xml',{'A'}))
        conditions=collections.Counter(row.get('B') for n,row in data if n!='1' and row)
        data_ids={row['A'] for n,row in data if n!='1' and 'A' in row}
        demo_ids={row['A'] for n,row in demographics if n!='1' and 'A' in row}
        poem_ids={row['C'] for n,row in data if n!='1' and 'C' in row}
        participant_groups=collections.defaultdict(set)
        triples=collections.Counter()
        for n,row in data:
            if n!='1' and all(k in row for k in ('A','B','C')):
                participant_groups[(row['A'],row['B'])].add(row['C'])
                triples[(row['A'],row['B'],row['C'])]+=1
        wanted={int(k[1]) for k in conditions if k and k[0]=='s'}; labels={}; i=0
        with z.open('xl/sharedStrings.xml') as f:
            for _,el in ET.iterparse(f,events=('end',)):
                if el.tag!=NS+'si': continue
                if i in wanted: labels[i]=''.join(t.text or '' for t in el.iter(NS+'t'))
                i+=1;el.clear()
                if len(labels)==len(wanted):break
    condition_rows={labels[int(k[1])]:v for k,v in conditions.items()}
    condition_participants=collections.Counter(labels[int(k[1])] for _,k in participant_groups)
    report={'source_sha256':EXPECTED,'data_rows':sum(condition_rows.values()),
            'condition_row_counts':condition_rows,'distinct_data_participant_keys':len(data_ids),
            'condition_participant_counts':dict(condition_participants),
            'participant_condition_groups_with_all_16_poems':sum(len(p)==16 for p in participant_groups.values()),
            'participant_condition_groups':len(participant_groups),
            'duplicate_participant_condition_poem_rows':sum(v-1 for v in triples.values()),
            'demographics_rows':sum(bool(row) for n,row in demographics if n!='1'),
            'distinct_demographics_keys':len(demo_ids),'exact_stored_key_intersection':len(data_ids&demo_ids),
            'distinct_poem_keys':len(poem_ids),'rating_cells_interpreted':False,
            'participant_identifiers_output':False,
            'limitations':['Stored key matches do not independently establish identity or eligibility.',
                           'Rows include participants apparently excluded from published analyses.',
                           'No rating values, source text, eligibility flags or number-to-poem mapping verified.']}
    b=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode()
    with args.output.open('xb') as f:f.write(b)
    print(hashlib.sha256(b).hexdigest())
if __name__=='__main__':main()
