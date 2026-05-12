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
                    continue
                parts = [p.strip() for p in raw.split("|")]
                if len(parts) != 3:
                    continue
                s, r, o = parts
                r = r.replace(" ", "_").strip()
                self.out[s].append((r, o))
                self.inv[o].append((r, s))
                self.label[s] = s
                self.label[o] = o

    def test_connections(self):
        return True

    def query_all(self, op: str, *args, **kwargs):
        if op == "qid2label":
            arg = args[0]
            return [self.label.get(arg, arg)]

        if op == "get_all_relations_of_an_entity":
            entity = args[0]

            head_rels = [{"label": rel} for (rel, _obj) in self.out.get(entity, [])]
            tail_rels = [{"label": rel} for (rel, _subj) in self.inv.get(entity, [])]

            return {"head": head_rels, "tail": tail_rels}


        if op == "get_neighbors_by_relation":
            entity, relation, direction = args  # direction: "head" (outgoing) oder "tail" (incoming)
            relation = relation.replace(" ", "_").strip()

            if direction == "head":  # outgoing
                return [{"id": o, "name": self.label.get(o, o)}
                        for (rel, o) in self.out.get(entity, [])
                        if rel == relation]

            if direction == "tail":  # incoming
                return [{"id": s, "name": self.label.get(s, s)}
                        for (rel, s) in self.inv.get(entity, [])
                        if rel == relation]

            raise ValueError("direction must be 'head' or 'tail'")
        
        raise ValueError(op)