"""Decode source-bound StoryER author-file scores (scale provenance unresolved) after predictions are frozen.

This module does not open a file or validate a prediction freeze; its caller
must establish the original join, prediction freeze and approved input binding.
"""
import hashlib
import io
import math
import pickle

SOURCE_SHA256='e11fa4ad262c0f2feb27e8458bd65e701afde2b11d4322dddafac892ad5490fa'
SOURCE_SIZE=470037


class PrimitiveReader(pickle._Unpickler):
    dispatch=pickle._Unpickler.dispatch.copy()
    def find_class(self,module,name):
        raise pickle.UnpicklingError('Object construction is not permitted')
    def persistent_load(self,pid):
        raise pickle.UnpicklingError('Persistent references are not permitted')
    def reject_object(self):
        raise pickle.UnpicklingError('Object or external opcode is not permitted')


for opcode in (pickle.GLOBAL,pickle.STACK_GLOBAL,pickle.REDUCE,pickle.BUILD,
               pickle.INST,pickle.OBJ,pickle.NEWOBJ,pickle.NEWOBJ_EX,
               pickle.EXT1,pickle.EXT2,pickle.EXT4,pickle.PERSID,pickle.BINPERSID):
    PrimitiveReader.dispatch[opcode[0]]=PrimitiveReader.reject_object


def _extract(raw, selected):
    if type(raw) is not bytes or type(selected) is not list or len(selected)!=12:
        raise ValueError('Expected source bytes and 12 selected identities')
    wanted={}
    for item in selected:
        if type(item) is not dict or set(item)!={'ordinal','source_sha256'}:
            raise ValueError('Malformed source identity')
        n,h=item['ordinal'],item['source_sha256']
        if type(n) is not int or not 1<=n<=200 or n in wanted or type(h) is not str or len(h)!=64:
            raise ValueError('Invalid source identity')
        try: parsed=bytes.fromhex(h)
        except ValueError as error: raise ValueError('Invalid source digest') from error
        if h!=h.lower() or len(parsed)!=32:raise ValueError('Invalid source digest')
        wanted[n]=h
    source=io.BytesIO(raw); data=PrimitiveReader(source).load()
    if source.read(1) or type(data) is not list or len(data)!=200:
        raise ValueError('Unexpected source shape')
    result=[]
    for ordinal,row in enumerate(data,1):
        if type(row) not in (list,tuple) or len(row)!=2:
            raise ValueError('Unexpected source record')
        text,value=row
        if type(text) is not str or not text or type(value) not in (int,float) or not math.isfinite(value) or not 0<=value<=1:
            raise ValueError('Invalid source record')
        if ordinal in wanted:
            digest=hashlib.sha256(text.encode('utf-8')).hexdigest()
            if digest!=wanted[ordinal]:raise ValueError('Selected source identity differs')
            result.append({'ordinal':ordinal,'source_sha256':digest,'reference_mean':value})
    if len(result)!=12 or len({x['source_sha256'] for x in result})!=12:
        raise ValueError('Selected source membership differs')
    return result


def extract(raw,selected):
    if type(raw) is not bytes or len(raw)!=SOURCE_SIZE or hashlib.sha256(raw).hexdigest()!=SOURCE_SHA256:
        raise ValueError('Pinned reference source differs')
    return _extract(raw,selected)
