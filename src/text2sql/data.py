import hashlib
import json
from pathlib import Path
from .core import grouped_split, write_jsonl, digest

def spider_schema(table):
    names=table['table_names_original']; columns=table['column_names_original']; types=table['column_types']
    primary=set(table.get('primary_keys', [])); parts=[]
    for ti,name in enumerate(names):
        cols=[f'"{col}" {types[i]}' + (' PRIMARY KEY' if i in primary else '') for i,(t,col) in enumerate(columns) if t==ti]
        parts.append(f'CREATE TABLE "{name}" (' + ', '.join(cols) + ');')
    for a,b in table.get('foreign_keys',[]):
        ta,ca=columns[a]; tb,cb=columns[b]
        parts.append(f'-- Foreign key: "{names[ta]}"."{ca}" = "{names[tb]}"."{cb}"')
    return '\n'.join(parts)

def prepare_spider(source, output, seed=42):
    source=Path(source); output=Path(output)
    tables={t['db_id']:t for t in json.loads((source/'tables.json').read_text())}
    def convert(file):
        return [dict(id=f'{file.stem}-{i}', question=r['question'], sql=r['query'], schema=spider_schema(tables[r['db_id']]),
                     db_id=r['db_id'], db_path=f"{r['db_id']}/{r['db_id']}.sqlite") for i,r in enumerate(json.loads(file.read_text()))]
    train_files=[source/'train_spider.json']
    # train_others is deliberately excluded: core protocol uses Spider train only.
    train=convert(train_files[0]); dev=convert(source/'dev.json')
    split=grouped_split(train,seed)
    # Official public dev is held out as local test; validation uses only train databases.
    split['train'] += split.pop('test')
    split['test']=dev
    assert not ({r['db_id'] for r in split['train']+split['validation']} & {r['db_id'] for r in dev})
    for name,rows in split.items(): write_jsonl(output/f'{name}.jsonl',rows)
    manifest={'source':'Spider local distribution', 'seed':seed, 'protocol':'train database holdout validation; public dev local test',
              'source_sha256':{p.name:digest(p) for p in train_files+[source/'dev.json',source/'tables.json']},
              'splits':{n:{'rows':len(rs),'databases':len({r['db_id'] for r in rs}), 'sha256':digest(output/f'{n}.jsonl')} for n,rs in split.items()}}
    (output/'manifest.json').write_text(json.dumps(manifest,indent=2))

def prepare_context(output, seed=42):
    from datasets import load_dataset
    ds=load_dataset('b-mc2/sql-create-context', split='train')
    rows=[]; seen=set()
    for i,r in enumerate(ds):
        schema=r['context'].strip(); key=(schema,r['question'].strip(),r['answer'].strip())
        if key in seen: continue
        seen.add(key)
        rows.append(dict(id=f'context-{i}',question=r['question'],schema=schema,sql=r['answer'],
                         db_id=hashlib.sha256(schema.encode()).hexdigest(),db_path=None))
    output=Path(output); split=grouped_split(rows,seed)
    for name,rs in split.items(): write_jsonl(output/f'{name}.jsonl',rs)
    (output/'manifest.json').write_text(json.dumps({'source':'b-mc2/sql-create-context','fingerprint':ds._fingerprint,'seed':seed,
       'protocol':'exact schema grouped split; related schemas may still overlap semantically; exact match only',
       'splits':{n:{'rows':len(rs),'sha256':digest(output/f'{n}.jsonl')} for n,rs in split.items()}},indent=2))
