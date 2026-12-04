from .preprocess_edge_node import preprocessing, rebuild_edge_json_file
from rdflib import URIRef, Graph, Namespace, Literal
import json
import re
import ollama
from tqdm import tqdm
from  utils.db_connectors.graph_db_connector import GraphDBConnector
from config import Config


#python -m data.rdf_creation.rdf_main 

# neo4j starten: PS C:\Users\Kaindl\Projekte\ARACHNE\Bachelorarbeit\NEO4J\neo4j-community-5.26.21-windows\neo4j-community-5.26.21\bin> .\neo4j.ps1 console

RELATION_MAP = {

    # ===== BASIC =====
    "Id": "HAS_ID",
    "Name": "HAS_NAME",
    "Component type": "HAS_COMPONENT_TYPE",

    # ===== ENTITY-TO-ENTITY RELATIONS =====
    "Room": "IS_IN_ROOM",
    "Employee": "ASSIGNED_TO_EMPLOYEE",
    "Building": "IS_IN_BUILDING",

    # ===== NETWORK SOCKET =====
    "Height in cm": "HAS_HEIGHT_CM",
    "Rear ports": "HAS_REAR_PORTS",
    "Occupied rear ports": "HAS_OCCUPIED_REAR_PORTS",
    "Front ports": "HAS_FRONT_PORTS",
    "Occupied front ports": "HAS_OCCUPIED_FRONT_PORTS",
    "Free user ports": "HAS_FREE_USER_PORTS",

    # ===== ROOM =====
    "Floor": "IS_ON_FLOOR",
    "Type of use": "HAS_USAGE_TYPE",
    "Area": "HAS_AREA_SQM",

    # ===== BUILDING =====
    "Location": "HAS_LOCATION",
    "Street": "HAS_STREET",
    "Floors": "HAS_NUMBER_OF_FLOORS",

    # ===== EMPLOYEE =====
    "First name": "HAS_FIRST_NAME",
    "Last name": "HAS_LAST_NAME",
    "Department": "BELONGS_TO_DEPARTMENT",
    "Gender": "HAS_GENDER",
    "Phone number": "HAS_PHONE_NUMBER",
    "Email": "HAS_EMAIL",
    "Cost center": "BELONGS_TO_COST_CENTER",

    # ===== PRINTER =====
    "Format": "SUPPORTS_FORMAT",
    "Power consumption in W": "HAS_POWER_CONSUMPTION_W",
    "Languages": "SUPPORTS_PRINT_LANGUAGES",
    "Maximum resolution": "HAS_MAXIMUM_RESOLUTION",
    "RAM in MByte": "HAS_RAM_MBYTE",
    "Type": "HAS_DEVICE_TYPE",
    "Mass in kg": "HAS_MASS_KG",

    # ===== PC =====
    "Resolution": "HAS_RESOLUTION",

    # ===== CAMERA =====
    "Pixel x": "HAS_PIXEL_X",
    "Pixel y": "HAS_PIXEL_Y",
    "Chip x": "HAS_CHIP_X",
    "Chip y": "HAS_CHIP_Y",
    "Focal distance from": "HAS_FOCAL_DISTANCE_MIN",
    "Focal distance to": "HAS_FOCAL_DISTANCE_MAX",
    "Pan from": "HAS_PAN_MIN",
    "Pan to": "HAS_PAN_MAX",
    "Tilt from": "HAS_TILT_MIN",
    "Tilt to": "HAS_TILT_MAX",
    "Alpha minimum": "HAS_ALPHA_MIN",
    "Alpha maximum": "HAS_ALPHA_MAX",

    # ===== LOUDSPEAKER =====
    "Sound pressure level": "HAS_SOUND_PRESSURE_LEVEL",
    "Impedance": "HAS_IMPEDANCE",
    "Nominal capacity": "HAS_NOMINAL_CAPACITY",

    # ===== PHONE =====
    "Data": "SUPPORTS_DATA",
    "Signal": "HAS_SIGNAL_TYPE",
    "Loudspeaker": "HAS_LOUDSPEAKER_FUNCTION",
}
class RDF_Graph():

    def __init__(self,name_space:str = "KG:", path:str = "./synthetic_data/generated/"):

        self.n = Namespace(name_space)
        self.g = Graph()
        self.g.bind("kg", self.n)
        name_edges_out_path = path+("edge_data_by_name.json")

        rebuild_edge_json_file(path, name_edges_out_path, skip_missing=True)
        self.json_data = preprocessing(path)


        self.node_properties ={}


        for node in self.json_data:

            node_id = node.get("Name")
            if not node_id:
                continue

            node_id = node["Name"]
            self.node_properties[node_id] = []
            for key, value in node.items():
                if key =="Name":
                    continue
                if isinstance(value, list):
                    for target in value:
                        self.node_properties[node_id].append((key, target))
                else:
                    self.node_properties[node_id].append((key, value))


    
    def createNeo4j_rdf(self, config: Config) -> None:
        
        for id, tuple in self.node_properties.items():
            
            subject = self.n[id.strip().replace(" ", "_")]

            for relation, value in tuple:

                relation = relation.strip().replace(" ", "_")
                value_str = str(value)
                value =  value_str.strip().replace(" ", "_")


                if relation == "Name":
                    continue
                elif relation == "verschaltet_mit":
                    self.g.add((subject, self.n[relation], self.n[value]))
                    print("verschaltet mit Relation vorhanden")
                else:
                    self.g.add((subject, self.n[relation], self.n[value]))




        zielordner = r"C:\Users\Kaindl\Projekte\ARACHNE\Bachelorarbeit\NEO4J\neo4j-community-5.26.21-windows\neo4j-community-5.26.21\import\graph3.ttl"


        self.g.serialize(destination=zielordner, format="turtle")

        print(f"Graph gespeichert in {zielordner}")

        if config is not None:
            rdf_graph_db = GraphDBConnector(config)
            rdf_graph_db.execute("MATCH (n) DETACH DELETE n;")
            rdf_graph_db.execute("CALL n10s.graphconfig.init()")
            rdf_graph_db.execute(f"""CALL n10s.rdf.import.fetch("file:///C:/Users/Kaindl/Projekte/ARACHNE/Bachelorarbeit/NEO4J/neo4j-community-5.26.21-windows/neo4j-community-5.26.21/import/graph3.ttl","Turtle")""")


        print("n10s Import in Neo4j ausgeführt.")
        return None



    def create_neo4j(self, config:Config, from_textfile:bool = False, output_triples=False):
        triple_list =[]
        if not from_textfile:
            triple_list = self.createTriple_txt( component_names=True, output_file=output_triples)
        else:
            with open("./data/generated/Triple.txt", "r", encoding="utf-8") as f:
                for line in f:
                    parts = [p.strip() for p in line.split("|")]
                    subject, relation, attribute = parts

                    triple_list.append((subject,relation, attribute))

        rdf_graph_db = GraphDBConnector(config)
        rdf_graph_db.execute("MATCH (n) DETACH DELETE n;")

        for subject, relation, attribute in tqdm(triple_list):
            

            query = f'''
            MERGE (s:Entity {{name: "{subject}"}})
            MERGE (a:Attribute {{name: "{attribute}"}})
            MERGE (s)-[:`{relation}`]->(a)
                    '''
            rdf_graph_db.execute(query) 
                                 
    def createTriple_txt(self, component_names: bool = True, output_file: bool = True):
        
        node_properties = self.node_properties

        if component_names:
            component_name_lookup={}
            for node_name,props in tqdm(node_properties.items()):
                for rel,value in props:
                    if rel =="Component type":
                        component_name_lookup[node_name] =str(value).strip()
                        break

            new_node_properties = {}   
            for old_node_name, properties in tqdm(node_properties.items()):
                comp_type = component_name_lookup.get(old_node_name, "")

                new_name = f"{comp_type} {old_node_name}".strip()
                new_properties = []
                for relation, value in properties:
                    if relation in ["Component type", "Id"]:
                        continue
                    
                    value_str = str(value).strip()

                    if value_str in component_name_lookup:
                        value_str = f"{component_name_lookup[value_str]} {value_str}"

                    new_properties.append((relation, value_str))

                new_node_properties[new_name] = new_properties

                    
            node_properties = new_node_properties
            
            

        triple_list = []

        for id, prop in node_properties.items():
        
            subject = id

            for relation, value in prop:

                relation = _map_relation(relation.strip().replace(" ", "_"))

                value_str = str(value)
                value =  value_str.strip()


                if relation == "Name":
                    continue
                else:
                    triple_list.append((subject, relation, value))

        if output_file:
            if component_names:
                with open("./data/generated/kb_component_names.txt", "w", encoding="utf-8") as f:
                    for s,p,o in triple_list:
                        f.write(f"{s} | {p} | {o}\n")

            else:
                with open("./data/generated/kb.txt", "w", encoding="utf-8") as f:
                    for s,p,o in triple_list:
                        f.write(f"{s} | {p} | {o}\n")
        
            return triple_list




def _map_relation(relation: str) -> str:
    relation = relation.strip()
    return RELATION_MAP.get(
        relation,
        relation.upper().replace(" ", "_")
    )




cfg = Config(
        data_path="synthetic_data/generated",
        neo4j_yaml="config/default.neo4j.yaml"
    )

g = RDF_Graph()

#g.createNeo4j_rdf(config=cfg)
#g.create_neo4j(config=cfg, from_textfile=False, output_triples=True)
g.createTriple_txt(component_names=True, output_file=True)



        







    
