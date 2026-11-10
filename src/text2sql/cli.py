import argparse
import json
from pathlib import Path
from .core import read_jsonl, write_jsonl, score, summarize, digest

def main():
    p=argparse.ArgumentParser(description='QLoRA text-to-SQL research pipeline')
    sub=p.add_subparsers(dest='command',required=True)
    d=sub.add_parser('prepare'); d.add_argument('--source',choices=['spider','context'],required=True); d.add_argument('--input'); d.add_argument('--output',required=True); d.add_argument('--seed',type=int,default=42)
    t=sub.add_parser('train'); t.add_argument('--config',required=True); t.add_argument('--data',required=True); t.add_argument('--output',required=True)
    g=sub.add_parser('predict'); g.add_argument('--config',required=True); g.add_argument('--data',required=True); g.add_argument('--adapter'); g.add_argument('--output',required=True)
    e=sub.add_parser('evaluate'); e.add_argument('--data',required=True); e.add_argument('--predictions',required=True); e.add_argument('--db-root'); e.add_argument('--output',required=True)
    a=sub.add_parser('analyze'); a.add_argument('--runs',required=True); a.add_argument('--output',required=True)
    args=p.parse_args()
    if args.command=='prepare':
        from .data import prepare_spider,prepare_context
        if args.source=='spider':
            if not args.input: p.error('--input required for Spider')
            prepare_spider(args.input,args.output,args.seed)
        else: prepare_context(args.output,args.seed)
    elif args.command=='train':
        from .model import train
        train(json.loads(Path(args.config).read_text()),args.data,args.output)
    elif args.command=='predict':
        from .model import predict
        config=json.loads(Path(args.config).read_text())
        write_jsonl(args.output,predict(config,read_jsonl(args.data),args.adapter))
        Path(args.output+'.meta.json').write_text(json.dumps({'config':config,'adapter':args.adapter,'data_sha256':digest(args.data)},indent=2))
    elif args.command=='evaluate':
        rows=read_jsonl(args.data); preds=read_jsonl(args.predictions)
        ids=[r['id'] for r in rows]; pred_ids=[r['id'] for r in preds]
        if len(set(ids))!=len(ids) or len(set(pred_ids))!=len(pred_ids) or set(ids)!=set(pred_ids):
            raise ValueError('Prediction IDs must match dataset exactly, without duplicates')
        lookup={r['id']:r['prediction'] for r in preds}
        results=[score(r,lookup[r['id']],args.db_root) for r in rows]
        out=Path(args.output); out.mkdir(parents=True,exist_ok=True)
        write_jsonl(out/'scores.jsonl',results)
        summary=summarize(results); summary.update(data_sha256=digest(args.data),prediction_sha256=digest(args.predictions))
        (out/'metrics.json').write_text(json.dumps(summary,indent=2)); print(json.dumps(summary,indent=2))
        write_jsonl(out/'review.jsonl',[dict(r,manual_category='',notes='') for r in results if r.get('category')=='semantic_review'])
    else:
        from .analysis import analyze
        analyze(args.runs,args.output)
if __name__=='__main__': main()
