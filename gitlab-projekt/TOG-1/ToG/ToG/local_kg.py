from collections import defaultdict

class LocalKGClient:
    def __init__(self, path: str):
        self.label = {}
        self.out = defaultdict(list)   # subj -> [(rel, obj)]
        self.inv = defaultdict(list)   # obj  -> [(rel, subj)]
        with open(path, "r", encoding="utf-8") as f:
            for raw in f:
                raw = raw.strip()
                if not raw:
                    print("Leere Zeile übersprungen")
                    continue
                parts = [p.strip() for p in raw.split("|")]
                if len(parts) != 3:
                    print("Kein gültiges Triplet")
                    continue
                s, r, o = parts
                r = r.replace(" ", "_")
                self.out[s].append((r, o))
                self.inv[o].append((r, s))
                self.label[s] = s
                self.label[o] = o

    def get_tail_relations(self, entity_name):
        return [rel for (rel, _subj) in self.inv.get(entity_name, [])]

    def get_head_relations(self, entity_name):
        return [rel for (rel, _obj) in self.out.get(entity_name, [])]
        
    def entity_search(self, entity, relation, head=True):
        if head:
            return [obj for (rel, obj) in self.out.get(entity, []) if rel == relation]
        else:
            return [subj for (rel, subj) in self.inv.get(entity, []) if rel == relation]

    def query_all(self, op: str, arg):
        if op == "qid2label":
            return [self.label.get(arg, arg)]

        if op == "get_all_relations_of_an_entity":
            head_rels = [{"label": rel} for (rel, _obj) in self.out.get(arg, [])]
            tail_rels = [{"label": rel} for (rel, _subj) in self.inv.get(arg, [])]
            return {
                "head": head_rels,
                "tail": tail_rels
            }

        if op == "get_all_inverse_relations_of_an_entity":
            rels = [{"label": rel} for (rel, _subj) in self.inv.get(arg, [])]
            return {"tail": rels}

        if op == "get_neighbors_by_relation":
            entity_id = arg["entity_id"]
            relation = arg["relation"]
            direction = arg["direction"]

            results = []

            if direction == "head":
                # entity steht als Subjekt links: entity -relation-> obj
                for rel, obj in self.out.get(entity_id, []):
                    if rel == relation:
                        results.append({
                            "id": obj,
                            "name": self.label.get(obj, obj)
                        })

            elif direction == "tail":
                # entity steht als Objekt rechts: subj -relation-> entity
                for rel, subj in self.inv.get(entity_id, []):
                    if rel == relation:
                        results.append({
                            "id": subj,
                            "name": self.label.get(subj, subj)
                        })

            return results

        raise ValueError(op)
    
    def find_fullname(self, id_entity):

        for name in self.label.keys():
            if name.endswith(id_entity):
                return name
        

