import collections
import hashlib
import json
import random
import re
import sqlite3
import time
from pathlib import Path

def read_jsonl(path):
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]

def write_jsonl(path, rows):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in rows))

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def prompt(row, template='plain'):
    if template == 'plain':
        return f"Write one SQLite SELECT query. Return SQL only.\nSchema:\n{row['schema']}\nQuestion: {row['question']}\nSQL:"
    if template == 'structured':
        return f"You are a SQLite expert. Use only the supplied tables and columns. Return one SQL query without explanation.\n<schema>\n{row['schema']}\n</schema>\n<question>{row['question']}</question>\nSQL:"
    raise ValueError(f'Unknown template: {template}')

def messages(row, template='plain'):
    return [{'role': 'user', 'content': prompt(row, template)}]

def extract_sql(text):
    text = text.strip()
    fence = re.fullmatch(r'```(?:sql|sqlite)?\s*([\s\S]*?)\s*```', text, re.I)
    return fence.group(1).strip() if fence else text

def normalize_sql(sql):
    # Token-level normalization preserves quoted strings and identifiers.
    tokens = re.findall(r"'(?:''|[^'])*'|\"(?:\"\"|[^\"])*\"|`[^`]*`|\[[^\]]*\]|[A-Za-z_][\w$]*|\d+(?:\.\d+)?|<>|!=|<=|>=|[^\s]", sql.strip())
    while tokens and tokens[-1] == ';': tokens.pop()
    return tuple(t if t[:1] in "'\"`[" else t.lower() for t in tokens)

def ordered_query(sql):
    # Strip strings/comments; only the outermost ORDER BY controls result order.
    clean = re.sub(r"'(?:''|[^'])*'|\"(?:\"\"|[^\"])*\"|--[^\n]*|/\*[\s\S]*?\*/", ' ', sql)
    depth = 0; words = []
    for token in re.findall(r'\(|\)|\b\w+\b', clean.lower()):
        if token == '(': depth += 1
        elif token == ')': depth -= 1
        elif depth == 0: words.append(token)
    return any(a == 'order' and b == 'by' for a,b in zip(words, words[1:]))

def execute(db, sql, timeout=2.0, max_rows=10000):
    """Read-only query with VM deadline and bounded materialization."""
    start = time.monotonic()
    conn = sqlite3.connect(Path(db).resolve().as_uri() + '?mode=ro', uri=True)
    try:
        conn.execute('PRAGMA query_only=ON')
        allowed = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_FUNCTION, sqlite3.SQLITE_RECURSIVE}
        def authorize(action, a, b, c, d):
            if action == sqlite3.SQLITE_FUNCTION and (b or '').lower() in {'load_extension','writefile','readfile'}:
                return sqlite3.SQLITE_DENY
            return sqlite3.SQLITE_OK if action in allowed else sqlite3.SQLITE_DENY
        conn.set_authorizer(authorize)
        conn.set_progress_handler(lambda: int(time.monotonic()-start > timeout), 1000)
        cursor = conn.execute(sql)
        if cursor.description is None: raise ValueError('Query has no result set')
        rows = cursor.fetchmany(max_rows+1)
        if len(rows) > max_rows: raise ValueError('row_limit')
        return rows
    finally:
        conn.close()

def error_category(error):
    text = str(error).lower()
    if 'no such table' in text or 'no such column' in text or 'ambiguous column' in text: return 'schema'
    if 'syntax' in text or 'incomplete input' in text or 'one statement' in text: return 'syntax'
    if 'interrupt' in text or 'row_limit' in text: return 'resource_limit'
    if 'authorized' in text or 'readonly' in text: return 'unsafe_query'
    return 'execution_other'

def score(row, prediction, db_root=None):
    sql = extract_sql(prediction)
    result = dict(id=row['id'], db_id=row.get('db_id'), question=row['question'], reference=row['sql'], prediction=sql,
                  exact_match=normalize_sql(sql)==normalize_sql(row['sql']), execution_match=None, category=None)
    if db_root is None or not row.get('db_path'): return result
    base = Path(db_root).resolve(); db = (base / row['db_path']).resolve()
    if not db.is_relative_to(base): raise ValueError('Database path escapes db root')
    try: gold = execute(db, row['sql'])
    except Exception as e:
        result.update(category='reference_error', error=str(e)); return result
    try: predicted = execute(db, sql)
    except Exception as e:
        result.update(execution_match=False, category=error_category(e), error=str(e)); return result
    equal = gold == predicted if ordered_query(row['sql']) else collections.Counter(gold) == collections.Counter(predicted)
    result.update(execution_match=equal, category='correct' if equal else 'semantic_review')
    return result

def summarize(rows):
    n = len(rows); valid = [r for r in rows if r['execution_match'] is not None]
    return {'n':n, 'exact_match':sum(r['exact_match'] for r in rows)/n if n else None,
            'execution_n':len(valid), 'execution_accuracy':sum(r['execution_match'] for r in valid)/len(valid) if valid else None,
            'reference_errors':sum(r.get('category')=='reference_error' for r in rows),
            'categories':dict(collections.Counter(r.get('category') or 'not_executed' for r in rows))}

def grouped_split(rows, seed=42):
    groups = sorted({r['db_id'] for r in rows}); random.Random(seed).shuffle(groups)
    if len(groups)<3: raise ValueError('Need at least three database groups')
    nval=max(1, round(len(groups)*.1)); ntest=max(1,round(len(groups)*.1))
    test=set(groups[:ntest]); val=set(groups[ntest:ntest+nval])
    return {name:[r for r in rows if ('test' if r['db_id'] in test else 'validation' if r['db_id'] in val else 'train')==name]
            for name in ('train','validation','test')}
