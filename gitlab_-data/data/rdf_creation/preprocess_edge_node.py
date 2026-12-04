import json


from typing import Dict, List, Tuple


def load_json(path: str, flag: bool = False):


    data = {}
    if flag == True:
        add_output = "_by_name"
    else:
        add_output=""

    files= ["node_data", f"edge_data{add_output}"]
    
    for name in files:
        with open(f"{path}{name}.json", "r", encoding="utf-8") as f:
            data[name] = json.load(f)

    return data["node_data"], data[f"edge_data{add_output}"]



def preprocessing(path:str)-> str:



    node_data, edge_data = load_json(path, flag=True)
    by_id = {}

    for node in node_data:
        node.setdefault("connected_to", [])
        node_id = node.get("Name")
        by_id[node_id] = node


    for rel1,rel2 in edge_data:
        
        n1 = by_id.get(rel1)
        if n1 is not None:
            n1["connected_to"].append(rel2)

        n2 = by_id.get(rel2)
        if n2 is not None:
            n2["connected_to"].append(rel1)

    return node_data



def save_json(out_path: str, data) -> None:
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def build_id_to_name(nodes: List[dict]) -> Dict[str, str]:
    """
    Baut ein Mapping: node["Id"] -> node["Name"].
    Nur Nodes mit beiden Feldern werden übernommen.
    """
    mapping: Dict[str, str] = {}
    for n in nodes:
        node_id = n.get("Id")
        name = n.get("Name")
        if node_id and name:
            mapping[node_id] = name
    return mapping


def rebuild_edges_ids_to_names(
    edges: List[List[str]] | List[Tuple[str, str]],
    id_to_name: Dict[str, str],
    skip_missing: bool = True,
) -> Tuple[List[Tuple[str, str]], List[Tuple[str, str]]]:
    """
    Wandelt Kanten (id_a, id_b) -> (name_a, name_b) um.

    Returns:
      - new_edges: Liste von (name_a, name_b)
      - missing: Liste von (id_a, id_b), bei denen mindestens ein Name fehlt
    """
    new_edges: List[Tuple[str, str]] = []
    missing: List[Tuple[str, str]] = []

    for a_id, b_id in edges:
        a_name = id_to_name.get(a_id)
        b_name = id_to_name.get(b_id)

        if not a_name or not b_name:
            missing.append((a_id, b_id))
            if skip_missing:
                continue
            a_name = a_name or f"__MISSING__{a_id}"
            b_name = b_name or f"__MISSING__{b_id}"

        new_edges.append((a_name, b_name))

    return new_edges, missing


def rebuild_edge_json_file(

    path: str,
    out_path: str,
    skip_missing: bool = True,
    print_report: bool = True,
) -> dict:
    """
    End-to-end: node_data.json + edge_data.json -> edge_data_by_name.json
    """
    nodes, edges = load_json(path)

    id_to_name = build_id_to_name(nodes)

    new_edges, missing = rebuild_edges_ids_to_names(edges, id_to_name, skip_missing=skip_missing)

    save_json(out_path, new_edges)

    report = {
        "nodes_in": len(nodes),
        "mapped_ids": len(id_to_name),
        "edges_in": len(edges),
        "edges_out": len(new_edges),
        "missing_edges": len(missing),
        "missing_examples": missing[:20],
        "out_path": out_path,
    }

    if print_report:
        print(json.dumps(report, ensure_ascii=False, indent=2))

    return report


