import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from text2sql.core import *
from text2sql.data import prepare_spider

class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name)
        db=sqlite3.connect(self.root/'test.sqlite'); db.executescript("CREATE TABLE people(id INTEGER, name TEXT); INSERT INTO people VALUES(1,'Ada'),(2,'Bob'),(3,'Ada');"); db.close()
        self.row=dict(id='x',db_id='test',db_path='test.sqlite',question='names',schema='CREATE TABLE people(id INTEGER,name TEXT);',sql='SELECT name FROM people')
    def tearDown(self): self.tmp.cleanup()
    def test_normalization(self):
        self.assertEqual(normalize_sql('SELECT name FROM people;'),normalize_sql('select name from people'))
        self.assertNotEqual(normalize_sql("select 'Ada'"),normalize_sql("select 'ada'"))
    def test_unordered_duplicates(self):
        self.assertTrue(score(self.row,'SELECT name FROM people ORDER BY id DESC',self.root)['execution_match'])
        self.assertFalse(score(self.row,'SELECT DISTINCT name FROM people',self.root)['execution_match'])
    def test_ordering(self):
        self.row['sql']='SELECT name FROM people ORDER BY id'
        self.assertFalse(score(self.row,'SELECT name FROM people ORDER BY name',self.root)['execution_match'])
        self.assertFalse(ordered_query("SELECT 'order by' FROM people"))
        self.assertFalse(ordered_query('SELECT * FROM (SELECT * FROM people ORDER BY id)'))
    def test_unsafe(self):
        for query in ['DELETE FROM people','DROP TABLE people',"ATTACH DATABASE ':memory:' AS x",'SELECT 1; SELECT 2']:
            self.assertFalse(score(self.row,query,self.root)['execution_match'])
        self.assertEqual(len(execute(self.root/'test.sqlite','SELECT * FROM people')),3)
    def test_errors(self):
        self.assertEqual(score(self.row,'SELECT nope FROM people',self.root)['category'],'schema')
        self.assertEqual(score(self.row,'SELEC name FROM people',self.root)['category'],'syntax')
        self.row['sql']='SELECT missing FROM people'
        self.assertIsNone(score(self.row,'SELECT 1',self.root)['execution_match'])
    def test_bounded(self):
        with self.assertRaises(ValueError): execute(self.root/'test.sqlite','SELECT * FROM people',max_rows=1)
        with self.assertRaises(sqlite3.OperationalError): execute(self.root/'test.sqlite','WITH RECURSIVE x(n) AS (SELECT 1 UNION ALL SELECT n+1 FROM x) SELECT sum(n) FROM x',timeout=.01)
    def test_split(self):
        rows=[dict(id=str(i),db_id=str(i//3)) for i in range(90)]
        a=grouped_split(rows); self.assertEqual(a,grouped_split(rows))
        groups=[{r['db_id'] for r in a[n]} for n in a]
        self.assertFalse(groups[0]&groups[1]); self.assertFalse(groups[0]&groups[2]); self.assertEqual(sum(map(len,a.values())),90)
    def test_path_guard(self):
        self.row['db_path']='../outside.sqlite'
        with self.assertRaises(ValueError): score(self.row,'SELECT 1',self.root)
    def test_spider_prepare(self):
        table=lambda name:dict(db_id=name,table_names_original=['people'],column_names_original=[[-1,'*'],[0,'name']],column_types=['text','text'],primary_keys=[],foreign_keys=[])
        (self.root/'tables.json').write_text(json.dumps([table(str(i)) for i in range(11)]))
        row=lambda i:dict(db_id=str(i),question='names',query='SELECT name FROM people')
        (self.root/'train_spider.json').write_text(json.dumps([row(i) for i in range(10)]))
        (self.root/'dev.json').write_text(json.dumps([row(10)]))
        prepare_spider(self.root,self.root/'processed')
        splits={n:read_jsonl(self.root/'processed'/f'{n}.jsonl') for n in ['train','validation','test']}
        self.assertEqual(sum(map(len,splits.values())),11)
        self.assertEqual(len(splits['test']),1)
    def test_answer_masking(self):
        from text2sql.model import encode_example
        class Tokenizer:
            eos_token_id=99
            def apply_chat_template(self,*a,**kw): return 'PREFIX'
            def __call__(self,text,**kw): return {'input_ids':list(range(len(text)))}
        encoded=encode_example(Tokenizer(),self.row,'plain',200)
        self.assertEqual(encoded['labels'][:6],[-100]*6)
        self.assertEqual(encoded['labels'][6:],encoded['input_ids'][6:])
        self.assertEqual(encoded['labels'][-1],99)
        self.assertIsNone(encode_example(Tokenizer(),self.row,'plain',5))
    def test_fences(self): self.assertEqual(extract_sql('```sql\nSELECT 1;\n```'),'SELECT 1;')

if __name__=='__main__': unittest.main()
