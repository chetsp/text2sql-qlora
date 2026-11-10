"""Optional local SQL-generation demo. Generated SQL is never executed."""
import argparse
import json
from pathlib import Path
from .core import extract_sql
from .model import load_model, render

def main():
    import gradio as gr
    import torch
    p=argparse.ArgumentParser(); p.add_argument('--config',required=True); p.add_argument('--adapter'); args=p.parse_args()
    config=json.loads(Path(args.config).read_text()); model,tok=load_model(config,args.adapter); model.eval()
    def generate(schema,question):
        if not schema.strip() or not question.strip(): return 'Enter a schema and question.'
        row={'schema':schema,'question':question}
        inputs=tok(render(tok,row,config['template']),return_tensors='pt',add_special_tokens=False).to(model.device)
        if inputs.input_ids.shape[1]+config['max_new_tokens']>getattr(model.config,'max_position_embeddings',32768):
            return 'Input exceeds model context limit.'
        with torch.inference_mode():
            output=model.generate(**inputs,max_new_tokens=config['max_new_tokens'],do_sample=False,pad_token_id=tok.pad_token_id)
        return extract_sql(tok.decode(output[0,inputs.input_ids.shape[1]:],skip_special_tokens=True))
    gr.Interface(generate,[gr.Textbox(label='SQLite schema',lines=8),gr.Textbox(label='Question')],gr.Code(label='Generated SQL',language='sql'),
        title='Chetana Patel — Text-to-SQL',description='Review generated SQL for correctness before use. This demo generates SQL without executing it.',concurrency_limit=1).launch(server_name='127.0.0.1',share=False)
if __name__=='__main__': main()
