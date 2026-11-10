import json
import os
import random
import subprocess
import time
from pathlib import Path
from .core import read_jsonl, digest, messages

def render(tokenizer, row, template):
    return tokenizer.apply_chat_template(messages(row,template), tokenize=False, add_generation_prompt=True)

def load_model(config, adapter=None, training=False):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
    if config.get('quantize',True) and not torch.cuda.is_available():
        raise RuntimeError('QLoRA requires a CUDA GPU. Use a GPU host or quantize=false for CPU inference.')
    name=config['model']; revision=config.get('revision','main')
    tokenizer=AutoTokenizer.from_pretrained(name,revision=revision)
    tokenizer.pad_token=tokenizer.eos_token; tokenizer.padding_side='right' if training else 'left'
    kwargs={'revision':revision,'device_map':'auto'}
    if config.get('quantize',True):
        dtype=torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
        kwargs.update(quantization_config=BitsAndBytesConfig(load_in_4bit=True,bnb_4bit_quant_type='nf4',bnb_4bit_use_double_quant=True,bnb_4bit_compute_dtype=dtype),torch_dtype=dtype)
    else: kwargs['torch_dtype']=torch.float32
    model=AutoModelForCausalLM.from_pretrained(name,**kwargs)
    if adapter:
        from peft import PeftModel
        model=PeftModel.from_pretrained(model,adapter)
    return model,tokenizer

def encode_example(tokenizer,row,template,max_length):
    prefix=tokenizer(render(tokenizer,row,template),add_special_tokens=False)['input_ids']
    answer=tokenizer(row['sql'],add_special_tokens=False)['input_ids']+[tokenizer.eos_token_id]
    if len(prefix)+len(answer)>max_length: return None
    return {'input_ids':prefix+answer,'attention_mask':[1]*(len(prefix)+len(answer)), 'labels':[-100]*len(prefix)+answer}

def train(config, data, output):
    import torch
    from datasets import Dataset
    from transformers import Trainer, TrainingArguments, set_seed
    from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
    set_seed(config['seed']); output=Path(output)
    if output.exists() and any(output.iterdir()): raise ValueError('Training output must be empty')
    model,tok=load_model(config,training=True)
    model=prepare_model_for_kbit_training(model,use_gradient_checkpointing=True)
    model=get_peft_model(model,LoraConfig(r=config['rank'],lora_alpha=config['rank']*2,lora_dropout=.05,
        target_modules=config['target_modules'],bias='none',task_type='CAUSAL_LM'))
    model.config.use_cache=False
    model.print_trainable_parameters()
    rows=read_jsonl(Path(data)/'train.jsonl'); random.Random(config['seed']).shuffle(rows)
    rows=rows[:max(1,int(len(rows)*config['train_fraction']))]
    counts={}
    def dataset(rows,name):
        encoded=[encode_example(tok,r,config['template'],config['max_length']) for r in rows]
        kept=[r for r in encoded if r is not None]; counts[name]={'selected':len(rows),'kept':len(kept),'overlength':len(rows)-len(kept)}
        if not kept: raise ValueError(f'No usable {name} examples')
        return Dataset.from_list(kept)
    train_ds=dataset(rows,'train'); val_ds=dataset(read_jsonl(Path(data)/'validation.jsonl'),'validation')
    def collate(examples):
        length=max(len(e['input_ids']) for e in examples)
        return {key:torch.tensor([e[key]+[(-100 if key=='labels' else tok.pad_token_id if key=='input_ids' else 0)]*(length-len(e[key])) for e in examples]) for key in examples[0]}
    bf16=torch.cuda.is_bf16_supported()
    args=TrainingArguments(output_dir=str(output),num_train_epochs=config['epochs'],learning_rate=config['learning_rate'],
        per_device_train_batch_size=1,per_device_eval_batch_size=1,gradient_accumulation_steps=config['gradient_accumulation_steps'],
        gradient_checkpointing=True,gradient_checkpointing_kwargs={'use_reentrant':False},bf16=bf16,fp16=not bf16,
        optim='paged_adamw_8bit',logging_steps=10,eval_strategy='epoch',save_strategy='epoch',save_total_limit=2,
        load_best_model_at_end=True,metric_for_best_model='eval_loss',greater_is_better=False,report_to='none',seed=config['seed'],data_seed=config['seed'])
    trainer=Trainer(model=model,args=args,train_dataset=train_ds,eval_dataset=val_ds,data_collator=collate)
    started=time.time(); trainer.train(); trainer.save_model(str(output/'adapter')); tok.save_pretrained(output/'adapter')
    metadata={'config':config,'token_counts':counts,'seconds':time.time()-started,'resolved_model_commit':getattr(model.config,'_commit_hash',None),
       'data_hashes':{n:digest(Path(data)/f'{n}.jsonl') for n in ['train','validation']},
       'gpu':torch.cuda.get_device_name(),'peak_gpu_allocated_bytes':torch.cuda.max_memory_allocated(),
       'trainable_parameters':sum(p.numel() for p in model.parameters() if p.requires_grad)}
    (output/'run.json').write_text(json.dumps(metadata,indent=2))
    (output/'history.json').write_text(json.dumps(trainer.state.log_history,indent=2))
    (output/'environment.txt').write_text(subprocess.check_output([os.sys.executable,'-m','pip','freeze'],text=True))

def predict(config, rows, adapter=None):
    import torch
    model,tok=load_model(config,adapter); model.eval()
    for row in rows:
        inputs=tok(render(tok,row,config['template']),return_tensors='pt',add_special_tokens=False).to(model.device)
        if inputs.input_ids.shape[1]+config['max_new_tokens'] > getattr(model.config,'max_position_embeddings',32768):
            yield {'id':row['id'],'prediction':'','generation_error':'context_limit'}; continue
        with torch.inference_mode():
            out=model.generate(**inputs,max_new_tokens=config['max_new_tokens'],do_sample=False,pad_token_id=tok.pad_token_id,eos_token_id=tok.eos_token_id)
        yield {'id':row['id'],'prediction':tok.decode(out[0,inputs.input_ids.shape[1]:],skip_special_tokens=True)}
