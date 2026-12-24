"""Evaluate compatible checkpoints on the independent benchmark."""
# ruff: noqa
from __future__ import annotations
import json,time,math,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/'src'))
import torch
from bhondu_ai.generation import generate_text,load_model_for_inference
from bhondu_ai.tokenizer import BPETokenizer
def main():
    out=ROOT/'experiments/evaluation'; tok=BPETokenizer.load(ROOT/'data/tokenizer/tokenizer.json'); inputs=[json.loads(x) for x in (out/'dataset/inputs.jsonl').read_text(encoding='utf-8').splitlines() if x]; refs={json.loads(x)['item_id']:json.loads(x) for x in (out/'dataset/references.jsonl').read_text(encoding='utf-8').splitlines() if x}; ckpts=list((ROOT/'experiments/cpu_extended_diagnostic/checkpoints').glob('checkpoint_step_*.pt'))[-2:]
    results=[]
    for ckpt in ckpts:
        model,cfg,meta=load_model_for_inference(ckpt,device='cpu',tokenizer=tok)
        for item in inputs:
            start=time.perf_counter(); g=generate_text(model,tok,item['prompt'],max_new_tokens=24,temperature=0.0,top_k=0,top_p=1.0,seed=42,device='cpu'); latency=time.perf_counter()-start; ids=g.generated_token_ids; text=g.generated_text; results.append({'checkpoint':str(ckpt.relative_to(ROOT)),'item_id':item['item_id'],'language':item['language'],'category':item['category'],'generated_text':text,'generated_token_ids':ids,'latency_seconds':latency,'tokens_per_second':len(ids)/latency if latency else 0,'empty_output':not bool(text),'invalid_token_ids':any(i<0 or i>=cfg.model.vocab_size for i in g.token_ids),'repetition_ratio':len(ids)/len(set(ids)) if ids else 0,'character_loop':len(text)>=8 and len(set(text[-8:]))==1,'reference_answer':None,'scoring_method':refs[item['item_id']]['scoring_method'],'pipeline_validation_only':True})
    (out/'results'/'checkpoint_generation_results.json').write_text(json.dumps(results,indent=2,ensure_ascii=False)+'\n',encoding='utf-8'); print(f'evaluated {len(results)} checkpoint/item pairs')
if __name__=='__main__': main()
