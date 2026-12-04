from tqdm import tqdm
import argparse
from utils import *
from local_kg import LocalKGClient
from infocable_func import *
import random
from fastapi import FastAPI
import uvicorn
from pydantic import BaseModel



#from client import *
# python main_infocable.py --dataset InfoCable --max_length 256 --temperature_exploration 0.4 --temperature_reasoning 0 --width 4 --depth 4 --remove_unnecessary_rel True --num_retain_entity 5 --prune_tools llm

def build_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", type=str,
                        default="InfoCable", help="choose the dataset.")
    parser.add_argument("--max_length", type=int,
                        default=256, help="the max length of LLMs output.")
    parser.add_argument("--temperature_exploration", type=float,
                        default=0, help="the temperature in exploration stage.")
    parser.add_argument("--temperature_reasoning", type=float,
                        default=0, help="the temperature in reasoning stage.")
    parser.add_argument("--width", type=int,
                        default=5, help="choose the search width of ToG.")
    parser.add_argument("--depth", type=int,
                        default=5, help="choose the search depth of ToG.")
    parser.add_argument("--remove_unnecessary_rel", type=bool,
                        default=True, help="whether removing unnecessary relations.")
    parser.add_argument("--LLM_type", type=str,
                        default="gemma3:27b", help="base LLM model.")
    parser.add_argument("--opeani_api_keys", type=str,
                        default="", help="if the LLM_type is gpt-3.5-turbo or gpt-4, you need add your own openai api keys.")
    parser.add_argument("--num_retain_entity", type=int,
                        default=5, help="Number of entities retained during entities search.")
    parser.add_argument("--prune_tools", type=str,
                        default="llm", help="prune tools for ToG, can be llm (same as LLM_type), bm25 or sentencebert.")
    args = parser.parse_args([])
    return args




def tog_main_info(args, message, kg_instance):
    trace = []

    topic_entity_pre = message.split("[")[1].split("]")[0]
    topic_entity_name = kg_instance.find_fullname(id_entity=topic_entity_pre)
    topic_entity = {topic_entity_name: topic_entity_name}
    cluster_chain_of_entities = []        
    pre_relations = []
    pre_heads= [-1] * len(topic_entity)
    flag_printed = False
    print(topic_entity_name)

    for depth in range(1, args.depth+1):
        current_entity_relations_list = []
        i=0
        for entity in topic_entity:
            if entity!="[FINISH_ID]":
                retrieve_relations_with_scores = relation_search_prune(entity, pre_relations, pre_heads[i], message, args, kg_instance, trace)  # best entity triplet, entitiy_id
                current_entity_relations_list.extend(retrieve_relations_with_scores)
            i+=1
        total_candidates = []
        total_scores = []
        total_relations = []
        total_entities_id = []
        total_topic_entities = []
        total_head = []

        for entity in current_entity_relations_list:
            print(f"Neue Entität wird durchsucht {entity['entity']} mit {entity['relation']}")
            if entity['head']:
                entity_candidates_id = kg_instance.entity_search(entity['entity'], entity['relation'], True)
            else:
                entity_candidates_id = kg_instance.entity_search(entity['entity'], entity['relation'], False)
            if args.prune_tools == "llm":
                if len(entity_candidates_id) >=20:
                    entity_candidates_id = random.sample(entity_candidates_id, args.num_retain_entity)

            if len(entity_candidates_id) ==0:
                continue

            scores, entity_candidates, entity_candidates_id = entity_score(message, entity_candidates_id, entity['score'], entity['relation'], args, trace)
            
            total_candidates, total_scores, total_relations, total_entities_id, total_topic_entities, total_head = update_history(entity_candidates, entity, scores, entity_candidates_id, total_candidates, total_scores, total_relations, total_entities_id, total_topic_entities, total_head)
        
        if len(total_candidates) ==0:
            trace.append({"step": "stop", "reason": "no_candidates_found", "depth": depth})

            half_stop(message, cluster_chain_of_entities, depth, args, trace)
            answer_json = half_stop(message, cluster_chain_of_entities, depth, args, trace)

            flag_printed = True
            return answer_json

        for i, (candidate, score) in enumerate(zip(total_candidates, total_scores)):
            print(f"Tupel {i}: {candidate} mit Score : {score}")

        flag, chain_of_entities, entities_id, pre_relations, pre_heads = entity_prune(total_entities_id, total_relations, total_candidates, total_topic_entities, total_head, total_scores, args, trace, depth)
        cluster_chain_of_entities.append(chain_of_entities)
        if flag:
            stop, results = reasoning(message, cluster_chain_of_entities, args, trace)
            if stop:
                print("ToG stoped at depth %d." % depth)
                answer_json = save_2_jsonl(message, results, cluster_chain_of_entities, file_name=args.dataset, trace=trace)
                flag_printed = True
                return answer_json
            else:
                print("depth %d still not find the answer." % depth)
                flag_finish, entities_id = if_finish_list(entities_id)
                if flag_finish:
                    trace.append({"step": "stop", "reason": "all_paths_finished", "depth": depth})

                    answer_json = half_stop(message, cluster_chain_of_entities, depth, args, trace)

                    flag_printed = True

                    return answer_json
                else:
                    topic_entity = {entity: id2entity_name_or_type(entity) for entity in entities_id}
                    continue
        else:
            answer_json= half_stop(message, cluster_chain_of_entities, depth, args,trace)
            print("Abgebrochen")
            return answer_json
    if not flag_printed:
        results = generate_without_explored_paths(message, args)
        trace.append({"step": "stop", "reason": "max_depth_reached", "depth": args.depth})
        answer_json = save_2_jsonl(message, results, [], file_name=args.dataset, trace=trace)
        return answer_json
    

class ChatInput(BaseModel):
    message: str


args = build_args()

app = FastAPI()
kg_instance =   LocalKGClient("../data/InfoCable/kb_comp.txt")

@app.post("/chat")
async def chat(chat_input: ChatInput):
    
    return tog_main_info(args,chat_input.message,kg_instance)


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8001)