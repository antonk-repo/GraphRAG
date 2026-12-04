from llama.llama import Llama, Dialog
from tqdm import tqdm
from typing import List, Optional
import fire
import os, json, pickle, csv
import torch
import numpy as np
from sentence_transformers import SentenceTransformer


def main(
    model_name: str = "BAAI/bge-m3",
    dataset: str = 'InfoCable'):

    device = "cuda" if torch.cuda.is_available() else "cpu"

    model = SentenceTransformer(model_name, device=device)
    emb_dim = model.get_sentence_embedding_dimension()
    data = dataset 
    
    modes = ['test','train' ,'dev', 'rel'] 
    for mode in modes:
        all_q = []

        if data == 'CWQ':
            # CWQ
            if mode != 'rel':
                filepath = f'../data/CWQ/'+mode+'_simple.json'
                json_file = open(filepath, 'r') 
                lines = json_file.readlines()          

                for line in lines:
                # 解析JSON行数据
                    entry = json.loads(line.strip())  
                    question = entry.get('question', '')
                    all_q.append(question)
            else:
                with open('../data/CWQ/relations.txt', 'r', encoding='utf-8') as f:
                    for line in f:
                        rel = line.strip()
                        all_q.append(rel)
        
        elif data == 'webqsp':
            if mode != 'rel':
                filepath = f'../data/webqsp/'+mode+'_simple.json'
                json_file = open(filepath, 'r') 
                lines = json_file.readlines()       

                for line in lines:
                # 解析JSON行数据
                    entry = json.loads(line.strip())  
                    question = entry.get('question', '')
                    all_q.append(question)
            else:
                with open('../data/webqsp/relations.txt', 'r', encoding='utf-8') as f:
                    for line in f:
                        rel = line.strip()
                        all_q.append(rel)

        elif data.startswith('MetaQA'):
            if mode != 'rel':
                f = open('../data/'+data+'/ntm/qa_'+mode+'.txt')  
                for line in f: 
                    line = line.strip().split('\t')
                    q = line[0]
                    q = q.replace('[','')
                    q = q.replace(']','')
                    q = q + "?"
                    all_q.append(q)
            else:
                with open('../data/MetaQA/kb.txt') as f:
                    for line in f:
                        _, r, _ = line.strip().split('|')   
                        all_q.append(r)

        elif data.startswith('InfoCable2'):
            if mode != 'rel':

                f = open('../data/'+data+'/qa_'+mode+'.txt')  
                for line in f: 
                    raw = line.strip()
                    if not raw:
                        continue
                    parts = raw.split('|', 1)
                    q = parts[0].strip()
                    q = q.replace('[','')
                    q = q.replace(']','')
                    all_q.append(q)
            else:
                with open('../data/InfoCable2/kb.txt') as f:
                    for line in f:
                        _, r, _ = line.strip().split('|')   
                        all_q.append(r)
        
        n = len(all_q)
        # print(n,n_rel,all_q)

        all_emb = np.zeros((n,emb_dim))
        # print(n)
        with torch.no_grad():
            for i in tqdm(range(len(all_q))):
                q = all_q[i]
                prompts = [q]
                emb = get_emb(model, [q])
                all_emb[i, :] = emb.cpu().data.numpy()

        if mode == 'dev':
            mode = 'valid'
        if data.startswith('MetaQA'):
            data = 'Meta-' + data[7] + 'm'
            if mode == 'rel':
                data = 'Meta'

        np.save('../embedding/' + data + '-' + mode +'.npy',all_emb)
        print(f'save done for {data}-{mode}')



def get_emb(model, prompts: List[str]):
    # sentence-transformers BGE-M3
    emb = model.encode(
        prompts,
        convert_to_tensor=True,
        normalize_embeddings=True
    )
    assert emb.shape[0] == 1
    return emb[0]

def get_h(model, tokens, start_pos):   # forward() in model.py 

    _bsz, seqlen = tokens.shape
    try:
        h = model.tok_embeddings(tokens)  
    except:
        print('get token emb error!')
        exit(0)
    model.freqs_cis = model.freqs_cis.to(h.device)
    freqs_cis = model.freqs_cis[start_pos : start_pos + seqlen]

    mask = None
    if seqlen > 1:
        mask = torch.full(
            (1, 1, seqlen, seqlen), float("-inf"), device=tokens.device
        )
        mask = torch.triu(mask, diagonal=start_pos + 1).type_as(h)
    x = 0
    for layer in model.layers:
        h = layer(h, start_pos, freqs_cis, mask)
        if x == 0:
            h_first = h
        x += 1
    h = model.norm(h)
    h_first = model.norm(h_first)
    h = 0.5*(h+h_first)
    return h
    
if __name__ == '__main__':
    os.environ["CUDA_VISIBLE_DEVICES"] = '0'  
    fire.Fire(main)