"""Aggregate edit magnitude on the published P5 development revisions."""
import argparse, hashlib, json, re, statistics
from collections import Counter
from pathlib import Path
PINS={'originals-development.json':'ce93d077f0543466f2bf602b3b2801496590a70fbc1fd2c8a61b621d157bf2a2',
      'revisions-development.json':'3785df7cd277d4a36b91af24f956e9bde9bc2c229c89d4dffc68f9142c48b162',
      'revisions-summary.json':'c5d7289c9b6c81e9552452f9960826f2839c94caef5432c9c57099a0f2685687'}
def sha(b):return hashlib.sha256(b).hexdigest()
def load(root,name):
    b=(root/name).read_bytes()
    if sha(b)!=PINS[name]:raise ValueError('Input differs: '+name)
    return json.loads(b)
def distance(a,b):
    if len(a)>len(b):a,b=b,a
    previous=list(range(len(a)+1))
    for i,y in enumerate(b,1):
        row=[i]
        for j,x in enumerate(a,1):row.append(min(row[-1]+1,previous[j]+1,previous[j-1]+(x!=y)))
        previous=row
    return previous[-1]
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--source-root',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);args=ap.parse_args()
    originals=load(args.source_root,'originals-development.json')
    revisions=load(args.source_root,'revisions-development.json')
    summary=load(args.source_root,'revisions-summary.json')
    if len(originals['drafts'])!=12 or len(revisions['revisions'])!=24 or originals['protocol_sha256']!=revisions['protocol_sha256'] or summary['protocol_sha256']!=revisions['protocol_sha256']:
        raise ValueError('Unexpected development set')
    source={x['root_id']:x for x in originals['drafts']}
    if len(source)!=12:raise ValueError('Repeated original')
    admitted={(x['root_id'],x['method']):x for x in summary['roots']}
    if len(admitted)!=24:raise ValueError('Unexpected summary identities')
    indexed={}
    for row in revisions['revisions']:
        key=(row['root_id'],row['method'])
        if key in indexed or row['root_id'] not in source or row['method'] not in ('cwr','generic'):raise ValueError('Unexpected revision identity')
        original=source[row['root_id']]
        if (row['form']!=original['form'] or row['work_context']!=original['work_context']
            or sha(original['text'].encode('utf8'))!=row['original_text_sha256']
            or sha(row['text'].encode('utf8'))!=row['revision_text_sha256']
            or admitted[key]['text_sha256']!=row['revision_text_sha256']
            or admitted[key]['form']!=row['form']
            or admitted[key]['strict_native_execution_admitted']!=row['strict_native_execution_admitted']
            or admitted[key]['errors']):
            raise ValueError('Original or revision differs')
        indexed[key]=row
    if len(indexed)!=24:raise ValueError('Missing arm')
    tokens={'whitespace_case_sensitive':lambda s:s.split(),
            'lexical_casefold_with_punctuation':lambda s:re.findall(r"\w+(?:['’]\w+)?|[^\w\s]",s.casefold())}
    groups={'all':[], 'clean':[], 'story':[], 'poem':[], 'excerpt_execution_exception':[]}
    for root,original in source.items():
        c,g=indexed[(root,'cwr')],indexed[(root,'generic')]
        clean=c['strict_native_execution_admitted'] is True and g['strict_native_execution_admitted'] is True
        if not clean and (original['form']!='excerpt' or c['strict_native_execution_admitted'] is not True or g['strict_native_execution_admitted'] is not False):
            raise ValueError('Unexpected execution exception')
        record={'metrics':{},'cwr_unchanged':c['text']==original['text'],'generic_unchanged':g['text']==original['text']}
        for metric,tokenize in tokens.items():
            base=tokenize(original['text'])
            if not base:raise ValueError('Empty original')
            record['metrics'][metric]={method:distance(base,tokenize(item['text']))/len(base) for method,item in [('cwr',c),('generic',g)]}
        groups['all'].append(record)
        if clean:groups['clean'].append(record)
        form=original['form']
        if form in ('story','poem'):groups[form].append(record)
        elif form=='excerpt':groups['excerpt_execution_exception'].append(record)
        else:raise ValueError('Unknown form')
    if [len(groups[k]) for k in ('all','clean','story','poem','excerpt_execution_exception')]!=[12,8,4,4,4]:
        raise ValueError('Unexpected strata')
    result={'policy':'p5_revision_edit_profile_v1','source_sha256':PINS,'groups':{},
            'limits':['AI-generated development text and same-model editors; no human judgments or quality results.',
                      'Edit distance is not a percentage of words replaced, semantic preservation, or revision quality.',
                      'Feedback differs in content; equal length and bounds do not establish equal effort or causal mechanism.',
                      'Generic excerpt revisions have a retained native execution exception and are reported separately.']}
    for name,rows in groups.items():
        group={'roots':len(rows),'identical_to_original':{m:sum(r[m+'_unchanged'] for r in rows) for m in ('cwr','generic')},'metrics':{}}
        for metric in tokens:
            c=[r['metrics'][metric]['cwr'] for r in rows];g=[r['metrics'][metric]['generic'] for r in rows]
            group['metrics'][metric]={'median_cwr':statistics.median(c),'median_generic':statistics.median(g),
                'cwr_less':sum(x<y for x,y in zip(c,g)),'equal':sum(x==y for x,y in zip(c,g)),
                'cwr_more':sum(x>y for x,y in zip(c,g))}
        result['groups'][name]=group
    out=(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False)+'\n').encode('utf8')
    with args.output.open('xb') as f:f.write(out)
    print(json.dumps({'sha256':sha(out),'result':result},sort_keys=True))
if __name__=='__main__':main()
