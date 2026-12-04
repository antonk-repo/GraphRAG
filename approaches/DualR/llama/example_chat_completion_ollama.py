# Copyright (c) Meta Platforms, Inc. and affiliates.
# This software may be used and distributed according to the terms of the Llama 2 Community License Agreement.

from typing import List, Optional
import fire, json
#from llama.llama import Llama, Dialog
import os
import json
from typing import List, Dict, Any
from tqdm import tqdm
from llama.utils import candidate_path
from llama.check import check
from ollama import Client




def load_results(results, qid=0,):
    all_entities = []
    all_scores = []
    all_paths = []
    all_ids = {}

    entities = []
    scores = []
    paths = []

    for part in results:
        entity = part.get("gnn_answer", "")

        score = float(part.get("prob", 0.0))
        path = part.get("path", [])

        split_path = []
        for p in path:


            h, r, t = p
            triple_str = f"({h}, {r}, {t})"

            if 'self_loop' not in triple_str and triple_str != '' and triple_str not in split_path:
                split_path.append(triple_str)

        split_path = ', '.join(split_path)

        entities.append(entity)
        scores.append(score)
        paths.append(split_path)

    all_entities.append(entities)
    all_scores.append(scores)
    all_paths.append(paths)
    all_ids[qid] = 0

    return all_entities, all_scores, all_paths, all_ids

def main(
        
    ollama_model: str = "gemma3:27b",
    temperature: float = 0.0,
    top_p: float = 0.9,
    dataset: str = 'InfoCable2',
    results: List[Dict[str, Any]] = None,
    topic_entity: str = None,
    question: str = None,
    top_k_candidates: int = 8,

):
    """
    Entry point of the program for generating text using a pretrained model.

    Args:
        ckpt_dir (str): The directory containing checkpoint files for the pretrained model.
        tokenizer_path (str): The path to the tokenizer model used for text encoding/decoding.
        temperature (float, optional): The temperature value for controlling randomness in generation.
            Defaults to 0.6.
        top_p (float, optional): The top-p sampling parameter for controlling diversity in generation.
            Defaults to 0.9.
        max_seq_len (int, optional): The maximum sequence length for input prompts. Defaults to 512.
        max_batch_size (int, optional): The maximum batch size for generating sequences. Defaults to 8.
        max_gen_len (int, optional): The maximum length of generated sequences. If None, it will be
            set to the model's max sequence length. Defaults to None.
    """
    labels =["A", "B", "C", "D", "E", "F", "G", "H", "I", "J"]

    client = Client(host="http://host.docker.internal:11434")

    # myprompt = {"role": "system", "content": "Given a question, and the reference answers with their correct probabilities and associated retrieved knowledge graph triples (entity, relation, entity) as related facts, you are asked to answer the question with this information and your own knowledge. Please output the answer label and content directly. Do not output the correct probability, related facts and other words."}
    myprompt = {"role": "system", "content": "Given a question, and the reference answers with their correct probabilities and associated retrieved knowledge graph triples (entity, relation, entity) as related facts, you are asked to answer the question with this information and your own knowledge. If the reference answers contain the correct answer, please output the content of the answer; If not, please answer the question based on your own knowledge."}
    
    myqs = {"role": "user", "content":""}
    all_q = []

    if results is None:
    # dataset = 'webqsp'
        if dataset.startswith('MetaQA'):  # MetaQA/1-hop
            f = open('../data/'+dataset+'/ntm/qa_test.txt')  
            for line in f: 
                line = line.strip().split('\t')
                q = line[0]
                q = q.replace('[','')
                q = q.replace(']','')
                q = q + "?"
                all_q.append(q)
            dataset = dataset.replace('/','-')
            path_file = '../explore/' + dataset + '-path.txt'

        elif dataset.startswith('InfoCable2'):
            f = open('../data/'+dataset+'/qa_test.txt')  
            for line in f: 
                #line = line.strip().split('\t')
                raw = line.strip()
                parts = raw.split('|', 1)
                q = parts[0].strip()

                q = q.replace('[','')
                q = q.replace(']','')
                all_q.append(q)
            dataset = dataset.replace('/','-')
            path_file = '../explore/' + dataset + '-path.txt'
        

        elif dataset == 'webqsp':
            mode = 'test'
            filepath = f'../data/webqsp/'+mode+'_simple.json'
            json_file = open(filepath, 'r') 
            data = json_file.readlines()

            for line in data:
                entry = json.loads(line.strip())
                question = entry.get('question', '')
                question += '?'
                all_q.append(question)
            path_file = '../explore/webqsp-path.txt'
        
        elif dataset == 'CWQ':
            filepath = '../data/CWQ/test_simple.json'
            json_file = open(filepath, 'r') 
            data = json_file.readlines()
            for line in data:
                entry = json.loads(line.strip())
                question = entry.get('question', '')
                all_q.append(question)
            path_file = '../explore/CWQ-path.txt'



        all_candi, all_score, all_p, all_ids = candidate_path(path_file)

    else:
        all_candi, all_score, all_p, all_ids = load_results(results, qid=0)
        all_q = [question]
        
    fout = open(dataset + '-ans.jsonl','+a')

    for qid in tqdm(range(len(all_q))):
        q = all_q[qid]

        if qid in all_ids:
            i = all_ids[qid]
            
            parts= []
            for k in range(top_k_candidates):
                parts.append(labels[k] + '. ' + all_candi[i][k] + ' (correct probability: ' + str(all_score[i][k]) + ')  {relevant facts: ' + all_p[i][k] + '}')
            
            hints_topk = ' '.join(parts)+" Answer: "
            hints_topk_return ='\n---\n'.join(parts)

            hintABCpp = (
                ' A. ' + all_candi[i][0] + ' (correct probability: ' + str(all_score[i][0]) + ')  {relevant facts: ' + all_p[i][0] + '}'
                '  B. ' + all_candi[i][1] + ' (correct probability: ' + str(all_score[i][1]) + ')  {relevant facts: ' + all_p[i][1] + '}'
                ' C. ' + all_candi[i][2] + ' (correct probability: ' + str(all_score[i][2]) + ')  {relevant facts: ' + all_p[i][2] + '}  Answer: '
            )

            user_content = 'Question: ' + q  +  ' Reference answer: '+  hints_topk
        else:
            user_content = 'Question: ' + q + ' Answer:'

        myprompt = {"role": "system", "content": "Given a question, and the reference answers with their correct probabilities and associated retrieved knowledge graph triples (entity, relation, entity) as related facts, you are asked to answer the question with this information and your own knowledge. If the reference answers contain the correct answer, please output the content of the answers without the label; If not, please answer the question based on your own knowledge."}
        
        myqs = {"role": "user", "content": user_content}

        resp = client.chat(
            model=ollama_model,
            messages=[myprompt, myqs],
            options={
                "temperature": float(temperature),
                "top_p": float(top_p),
            },
        )

        a = resp["message"]["content"].replace('\n', ' ')
        data = {
            "id": qid,
            "answer": a,
            "question": user_content.replace('\n', ' '),
        }
        fout.write(json.dumps(data, ensure_ascii=False) + '\n' )         

    fout.close()

    if results is not None:
        return a, hints_topk_return
    check(dataset=dataset)


    
if __name__ == "__main__":
    os.environ["CUDA_VISIBLE_DEVICES"] = '0'  
    fire.Fire(main)


