"""Synthetic integration check; scores are NOT model research results."""
import json
import sqlite3
import subprocess
import sys
from pathlib import Path
from text2sql.core import write_jsonl
out=Path('work/smoke'); out.mkdir(parents=True,exist_ok=True)
conn=sqlite3.connect(out/'toy.sqlite'); conn.executescript('DROP TABLE IF EXISTS items; CREATE TABLE items(id INTEGER, price INTEGER); INSERT INTO items VALUES (1,10),(2,20);'); conn.close()
rows=[dict(id=str(i),db_id='toy',db_path='toy.sqlite',question='How many items?',schema='CREATE TABLE items(id INTEGER, price INTEGER);',sql='SELECT COUNT(*) FROM items') for i in range(3)]
write_jsonl(out/'data.jsonl',rows)
write_jsonl(out/'predictions.jsonl',[dict(id=str(i),prediction=q) for i,q in enumerate(['SELECT COUNT(*) FROM items','SELECT bad FROM items','SELECT SUM(price) FROM items'])])
subprocess.run([sys.executable,'-m','text2sql.cli','evaluate','--data',str(out/'data.jsonl'),'--predictions',str(out/'predictions.jsonl'),'--db-root',str(out),'--output',str(out/'runs/synthetic/evaluation')],check=True)
subprocess.run([sys.executable,'-m','text2sql.cli','analyze','--runs',str(out/'runs'),'--output',str(out/'figures')],check=True)
print('Synthetic integration check passed. No LLM was trained or evaluated.')
