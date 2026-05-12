extract_relation_prompt = """You are working with a technical building and network knowledge graph.

Your task:
Select the %s most relevant relations for answering the question.

Rules:
- You must choose ONLY from the provided relation list.
- Do NOT invent new relations.
- Do NOT rename relations.
- Keep the original relation names exactly as given.
- Rate each selected relation on a scale from 0 to 1.
- Return exactly %s relations.
- The sum of the scores of the selected %s relations must be 1.
- For connection or topology questions, prioritize the relation IST_VERSCHALTET_MIT.

Typical question types in this graph:
- connection / topology / signal path
- switch / patchpanel / bridge / socket / PC relations
- room / floor / area
- device type / component type / attributes

Example 1:
Question: Zu welchem Patchpanel gelange ich von Dose JKWMJ288?
Topic Entity: JKWMJ288
Relations:
IST_VERSCHALTET_MIT; IST_IN_RAUM; HAT_KOMPONENTENTYP; ID

Answer:
1. {IST_VERSCHALTET_MIT (Score: 0.9)}: This relation is most relevant because the question asks for the connection path from a socket to a patchpanel.
2. {HAT_KOMPONENTENTYP (Score: 0.1)}: This relation helps verify whether a reached entity is a patchpanel.

Example 2:
Question: Welche Größe ist für den Raum R_038 hinterlegt?
Topic Entity: R_038
Relations:
HAT_FLAECHE_QM; LIEGT_IN_ETAGE; HAT_NUTZUNGSART; ID

Answer:
1. {HAT_FLAECHE_QM (Score: 0.95)}: This relation directly answers the question about the size of the room.
2. {LIEGT_IN_ETAGE (Score: 0.05)}: This relation gives additional location context.

Example 3:
Question: Gibt es in Raum R_038 noch eine freie Dose mit Verbindung zum Switch?
Topic Entity: R_038
Relations:
IST_IN_RAUM; LIEGT_IN_ETAGE; HAT_FLAECHE_QM; HAT_NUTZUNGSART

Answer:
1. {IST_IN_RAUM (Score: 0.9)}: This relation helps identify devices located in the room.
2. {LIEGT_IN_ETAGE (Score: 0.1)}: This relation provides additional location context.

Question: """

score_entity_candidates_prompt = """You are scoring candidate entities in a technical building and network knowledge graph.

Your task:
Score the contribution of each entity candidate to answering the question.
Use a scale from 0 to 1.
The sum of all scores must be 1.

Guidelines:
- Prefer entities that match the requested device or room type.
- Prefer entities that are structurally plausible given the relation.
- For topology questions, prefer entities that continue a connection path correctly.
- For room questions, prefer entities that fit the spatial constraint.
- For attribute questions, prefer entities that are the direct attribute target.

Example:
Question: Zu welchem Patchpanel gelange ich von Dose JKWMJ288?
Relation: IST_VERSCHALTET_MIT
Entities: PP_A12; SW_17; R_038; BRIDGE_02
Score: 0.75, 0.15, 0.0, 0.10

Reasoning:
The question asks for a patchpanel reachable from a socket. A patchpanel candidate is therefore most relevant. A switch or bridge may be intermediate but is less likely to be the final answer. A room is irrelevant.

Question: {}
Relation: {}
Entities: """


find_entity_candidates_prompt_wiki = """You are working with a technical building and network knowledge graph.

Task:
From the candidate entities below, identify the two entities that are most relevant for filling the triplet (Entity-Relation-Entity) and for answering the question.
Use the Related References as hints.
You must choose exactly two entities from the candidate list.
Return them in curly braces like {ENTITY1},{ENTITY2}.

Example:
Question: Zu welchem Patchpanel gelange ich von Dose JKWMJ288?
Triplet: ({JKWMJ288}--{IST_VERSCHALTET_MIT}--?)
Entities:
{PP_A12},{SW_17},{R_038},{BRIDGE_02}
Related References:
{Entity: PP_A12}:{Reference: PP_A12 HAT_KOMPONENTENTYP Patchpanel. PP_A12 IST_VERSCHALTET_MIT JKWMJ288.};
{Entity: SW_17}:{Reference: SW_17 HAT_KOMPONENTENTYP Switch. SW_17 IST_VERSCHALTET_MIT PP_A12.};
{Entity: R_038}:{Reference: R_038 HAT_NUTZUNGSART Buero.};
{Entity: BRIDGE_02}:{Reference: BRIDGE_02 HAT_KOMPONENTENTYP Bridge.};

Answer:
{PP_A12},{SW_17}
"""


find_entity_candidates_prompt_wiki2 = """
Question: {}
Triplet: {}
Entities: {}
Related References:
"""


score_entity_candidates_prompt_wiki = """You are scoring candidate entities in a technical building and network knowledge graph.

Your task:
Score the contribution of each entity candidate to the question on a scale from 0 to 1.
The sum of all scores must be 1.

Guidelines:
- Prefer entities whose component type matches the question target (e.g. Patchpanel, Switch, Bridge, Dose, PC, Raum).
- Prefer entities that logically continue the path defined by the relation.
- Prefer entities whose references provide strong evidence.
- Assign 0 to clearly irrelevant candidates.

Example:
Question: Zu welchem Patchpanel gelange ich von Dose JKWMJ288?
Relation: IST_VERSCHALTET_MIT
Entities and Related References:
{Entity: PP_A12}:{Reference: PP_A12 HAT_KOMPONENTENTYP Patchpanel. PP_A12 IST_VERSCHALTET_MIT JKWMJ288.};
{Entity: SW_17}:{Reference: SW_17 HAT_KOMPONENTENTYP Switch. SW_17 IST_VERSCHALTET_MIT PP_A12.};
{Entity: R_038}:{Reference: R_038 HAT_NUTZUNGSART Buero.};
{Entity: BRIDGE_02}:{Reference: BRIDGE_02 HAT_KOMPONENTENTYP Bridge.};
Score: 0.7, 0.2, 0.0, 0.1

Question: {}
Relation: {}
Entities and Related References:
"""


answer_prompt = """Given a question and the associated retrieved knowledge graph triplets (entity, relation, entity), answer the question using these triplets and careful reasoning.
If the answer can be determined, enclose the final answer entity or value in curly brackets.
If the triplets are insufficient, say so clearly.

Example 1:
Question: Zu welchem Patchpanel gelange ich von Dose JKWMJ288?
Knowledge Triplets:
JKWMJ288, IST_VERSCHALTET_MIT, PP_A12
PP_A12, HAT_KOMPONENTENTYP, Patchpanel
Answer:
Based on the given knowledge triplets, JKWMJ288 is connected to PP_A12 and PP_A12 is a patchpanel. Therefore, the answer is {PP_A12}.

Example 2:
Question: Welche Größe ist für den Raum R_038 hinterlegt?
Knowledge Triplets:
R_038, HAT_FLAECHE_QM, 76.255
Answer:
Based on the given knowledge triplets, the stored area for room R_038 is 76.255 square meters. Therefore, the answer is {76.255}.

Example 3:
Question: Ist die Dose GZT4ZJSX bis zum Switch durchgeschaltet?
Knowledge Triplets:
GZT4ZJSX, IST_VERSCHALTET_MIT, PP_01
PP_01, IST_VERSCHALTET_MIT, SW_07
SW_07, HAT_KOMPONENTENTYP, Switch
Answer:
Based on the given knowledge triplets, the socket GZT4ZJSX is connected through PP_01 to SW_07, and SW_07 is a switch. Therefore, the answer is {Ja}.

Question: {}
"""


prompt_evaluate = """Given a question and the associated retrieved knowledge graph triplets (entity, relation, entity), answer whether the triplets are sufficient to answer the question.
Your answer must begin with {Yes} or {No}.
If {Yes}, include the final answer in curly brackets.
If {No}, explain briefly what is still missing.

Example 1:
Question: Zu welchem Patchpanel gelange ich von Dose JKWMJ288?
Knowledge Triplets:
JKWMJ288, IST_VERSCHALTET_MIT, PP_A12
PP_A12, HAT_KOMPONENTENTYP, Patchpanel
Answer:
{Yes}. The triplets show that JKWMJ288 is connected to PP_A12 and that PP_A12 is a patchpanel. The answer is {PP_A12}.

Example 2:
Question: An welchen Switch ist die Dose Z82LCI9W angeschlossen?
Knowledge Triplets:
Z82LCI9W, IST_VERSCHALTET_MIT, PP_A12
PP_A12, HAT_KOMPONENTENTYP, Patchpanel
Answer:
{No}. The triplets show a connection from the socket to a patchpanel, but there is not yet enough information to identify the switch.

Question: {}
"""


generate_directly = """Question: Zu welchem Patchpanel gelange ich von Dose JKWMJ288?
Answer: First, follow the technical connection path starting from JKWMJ288. Second, identify which reached entity has component type Patchpanel. The final answer should be enclosed in curly brackets.

Question: Welche Größe ist für den Raum R_038 hinterlegt?
Answer: First, identify the room entity R_038. Second, retrieve its stored area value via HAT_FLAECHE_QM. The final answer should be enclosed in curly brackets.

Question: Gibt es einen Signalweg von PC MXJR6M zu PC NTM76X?
Answer: First, follow the connection path starting from MXJR6M through connected entities. Second, determine whether a valid path reaches NTM76X. The final answer should be enclosed in curly brackets as {Ja} or {Nein}.

Question: Welche Geräte verlieren die Verbindung wenn die Dose 10IVABWZ ausfällt?
Answer: First, identify all entities whose connectivity depends on the failed socket. Second, return the affected downstream devices. The final answer should be enclosed in curly brackets.
"""


vanilla_prompt_reasoning_qa_2shot = """
# Task:
Given a technical network/building question and retrieved information, decide whether the information is sufficient to answer the question.
Your answer must begin with {Yes} or {No}.
If {Yes}, provide the answer in curly brackets {xxxxxx}.

# Example 1:
Question:
Welche Größe ist für den Raum R_038 hinterlegt?
Retrieved References:
R_038 HAT_FLAECHE_QM 76.255.
Answer:
{Yes}. The retrieved information directly provides the area of room R_038. The answer is {76.255}.

# Example 2:
Question:
An welchen Switch ist die Dose Z82LCI9W angeschlossen?
Retrieved References:
Z82LCI9W IST_VERSCHALTET_MIT PP_A12.
PP_A12 HAT_KOMPONENTENTYP Patchpanel.
Answer:
{No}. The retrieved information shows the socket is connected to a patchpanel, but the switch has not yet been identified.

# Now carefully consider the following case:
"""


prompt_reasoning_qa_2shot = """
# Task:
Given a technical network/building question, retrieved knowledge triplets, and retrieved references, decide whether the information is sufficient to answer the question.
Your answer must begin with {Yes} or {No}.
If {Yes}, provide the answer in curly brackets {xxxxxx}.

# Example 1:
Question:
Zu welchem Patchpanel gelange ich von Dose JKWMJ288?
Knowledge Triplets:
JKWMJ288, IST_VERSCHALTET_MIT, PP_A12
PP_A12, HAT_KOMPONENTENTYP, Patchpanel
Retrieved References:
JKWMJ288 is connected to PP_A12.
PP_A12 has component type Patchpanel.
Answer:
{Yes}. The triplets and references show that JKWMJ288 is connected to PP_A12 and PP_A12 is a patchpanel. The answer is {PP_A12}.

# Example 2:
Question:
An welchen Switch ist die Dose Z82LCI9W angeschlossen?
Knowledge Triplets:
Z82LCI9W, IST_VERSCHALTET_MIT, PP_A12
PP_A12, HAT_KOMPONENTENTYP, Patchpanel
Retrieved References:
The socket Z82LCI9W is connected to patchpanel PP_A12.
Answer:
{No}. The current information identifies only the patchpanel, not the switch.

# Now carefully consider the following case:
"""


prompt_reasoning_qa_query_change_2shot = """
Given a technical network/building question, retrieved knowledge triplets, and retrieved references, decide whether the current information is sufficient to answer the question.
Your answer must begin with {Yes} or {No}.
If {Yes}, provide the answer in curly brackets {xxxxxx}.
If {No}, provide a short clue in curly brackets {xxxxxx} describing what still needs to be found.

Example 1:
Question:
Zu welchem Patchpanel gelange ich von Dose JKWMJ288?
Clues: None
Knowledge Triplets:
JKWMJ288, IST_VERSCHALTET_MIT, PP_A12
PP_A12, HAT_KOMPONENTENTYP, Patchpanel
Retrieved References:
JKWMJ288 is connected to PP_A12.
PP_A12 is a patchpanel.
Answer:
{Yes}. The answer is {PP_A12}.

Example 2:
Question:
An welchen Switch ist die Dose Z82LCI9W angeschlossen?
Clues: None
Knowledge Triplets:
Z82LCI9W, IST_VERSCHALTET_MIT, PP_A12
PP_A12, HAT_KOMPONENTENTYP, Patchpanel
Retrieved References:
The socket is connected to patchpanel PP_A12.
Answer:
{No}. The current information identifies the patchpanel but not the switch. The clue is {find the entity connected to PP_A12 that has component type Switch}.

Now carefully consider the following case:
"""

extract_all_relation_prompt_wiki = """
# Task:
You are selecting useful relations in a technical building and network knowledge graph.

Rules:
1. For each entity, choose only from the listed relations.
2. Do NOT invent relations.
3. Do NOT rename relations.
4. Keep relation names exactly as given.
5. Select the %s most useful relations for each entity.
6. Return exactly %s relations for each entity whenever possible.
7. Score each selected relation from 0 to 10.
8. The total number of selected relations to return per entity is %s.
9. Prefer relations useful for topology, room, floor, area, device identity, component type, and device attributes.
10. For connection or topology questions, strongly prefer IST_VERSCHALTET_MIT.
11. For room-related questions, prefer IST_IN_RAUM and LIEGT_IN_ETAGE.
12. For component-type questions, prefer HAT_KOMPONENTENTYP.

# Input format:
Question: ...
Entity 1: ...
Available Relations:
1. ...
2. ...
Entity 2: ...
Available Relations:
1. ...
2. ...

# Example 1:
Question: Zu welchem Patchpanel gelange ich von Dose JKWMJ288?
Entity 1: JKWMJ288
Available Relations:
1. IST_VERSCHALTET_MIT
2. IST_IN_RAUM
3. HAT_KOMPONENTENTYP
4. HAT_ID

Answer:
Entity 1: JKWMJ288
1. {IST_VERSCHALTET_MIT (Score: 10)}: This is the core topology relation needed to follow the path from the socket.
2. {HAT_KOMPONENTENTYP (Score: 4)}: This helps verify whether a reached entity is a patchpanel.

# Example 2:
Question: Welche unbelegte Dose in Raum R_236 ist bis zum Switch durchgeschaltet?
Entity 1: R_236
Available Relations:
1. IST_IN_RAUM
2. LIEGT_IN_ETAGE
3. HAT_FLAECHE_QM
4. HAT_NUTZUNGSART
Entity 2: DOSE_X
Available Relations:
1. IST_VERSCHALTET_MIT
2. HAT_KOMPONENTENTYP
3. HAT_ID

Answer:
Entity 1: R_236
1. {IST_IN_RAUM (Score: 10)}: This is needed to identify sockets located in the room.
2. {LIEGT_IN_ETAGE (Score: 2)}: This gives only weak extra location context.

Entity 2: DOSE_X
1. {IST_VERSCHALTET_MIT (Score: 10)}: This is needed to determine whether the socket reaches a switch.
2. {HAT_KOMPONENTENTYP (Score: 5)}: This helps confirm that the entity is a socket.

# Now analyze the following case carefully.
Question: """


extract_relation_prompt_wiki = """You are selecting relations in a technical building and network knowledge graph.

Rules:
1. Choose only from the provided relation list.
2. Do NOT invent any new relation.
3. Keep the relation names exactly as given.
4. Return the %s most relevant relations.
5. Give each selected relation a score between 0 and 1.

Example 1:
Question: Zu welchem Patchpanel gelange ich von Dose JKWMJ288?
Topic Entity: JKWMJ288
Relations:
1. IST_VERSCHALTET_MIT
2. IST_IN_RAUM
3. HAT_KOMPONENTENTYP
4. HAT_ID

Answer:
1. {IST_VERSCHALTET_MIT (Score: 0.9)}: This directly supports tracing the connection path.
2. {HAT_KOMPONENTENTYP (Score: 0.1)}: This helps verify whether a reached entity is a patchpanel.

Example 2:
Question: Welche Größe ist für den Raum R_038 hinterlegt?
Topic Entity: R_038
Relations:
1. HAT_FLAECHE_QM
2. LIEGT_IN_ETAGE
3. HAT_NUTZUNGSART
4. HAT_ID

Answer:
1. {HAT_FLAECHE_QM (Score: 0.95)}: This directly answers the room size question.
2. {LIEGT_IN_ETAGE (Score: 0.05)}: This is weakly relevant.

Question: """


answer_prompt_wiki = """Given a technical network/building question and the associated retrieved knowledge graph triplets and related information, answer the question carefully.
If the answer can be determined, the final answer entity or value must be enclosed in curly brackets.
The final sentence should follow this format:
Therefore, the answer to the question is {xxxxxxx}.

Q: Zu welchem Patchpanel gelange ich von Dose JKWMJ288?

Knowledge Triplets:
JKWMJ288, IST_VERSCHALTET_MIT, PP_A12
PP_A12, HAT_KOMPONENTENTYP, Patchpanel

Related Information:
JKWMJ288 is connected to PP_A12.
PP_A12 has component type Patchpanel.

A:
Based on the given knowledge triplets and related information, JKWMJ288 is connected to PP_A12, and PP_A12 is a patchpanel. Therefore, the answer to the question is {PP_A12}.

Q: Welche Größe ist für den Raum R_038 hinterlegt?

Knowledge Triplets:
R_038, HAT_FLAECHE_QM, 76.255

Related Information:
The stored area of room R_038 is 76.255 square meters.

A:
Based on the given knowledge triplets and related information, the stored area of room R_038 is 76.255 square meters. Therefore, the answer to the question is {76.255}.
"""


only_with_sentences_prompt = """
Given a technical network/building question and related information, answer the question using the provided information and careful reasoning.
The final answer entity or value should be enclosed in curly brackets.

Q: Zu welchem Patchpanel gelange ich von Dose JKWMJ288?
Related Information:
JKWMJ288 is connected to PP_A12.
PP_A12 has component type Patchpanel.
A:
First, follow the connection from JKWMJ288. Second, identify which reached entity is a patchpanel. The answer is {PP_A12}.

Q: Welche Größe ist für den Raum R_038 hinterlegt?
Related Information:
R_038 has stored area 76.255 square meters.
A:
First, identify the requested room. Second, read its stored area value. The answer is {76.255}.
"""


topic_prune_demos = '''
Given a question and a group of related topic entities derived from a technical building and network knowledge graph, select which entities are suitable starting points for graph reasoning.
Your output must be strictly JSON formatted: {id: entity}.

Example 1:
question: Zu welchem Patchpanel gelange ich von Dose JKWMJ288?
topic entities: {
    "JKWMJ288": "JKWMJ288",
    "Dose": "Dose"
}
Analysis:
JKWMJ288 is a concrete entity and a valid starting point.
"Dose" is only a generic type and too broad as a graph starting point.
Output:
{"JKWMJ288": "JKWMJ288"}

Example 2:
question: Welche Größe ist für den Raum R_038 hinterlegt?
topic entities: {
    "R_038": "R_038",
    "Raum": "Raum"
}
Analysis:
R_038 is the concrete room entity needed for answering the question.
"Raum" is too broad.
Output:
{"R_038": "R_038"}

Example 3:
question: Gibt es einen Signalweg von PC MXJR6M zu PC NTM76X?
topic entities: {
    "MXJR6M": "MXJR6M",
    "NTM76X": "NTM76X",
    "PC": "PC"
}
Analysis:
MXJR6M and NTM76X are both concrete endpoint entities and suitable starting points.
"PC" is too broad.
Output:
{"MXJR6M": "MXJR6M", "NTM76X": "NTM76X"}
'''


infocable_cot_prompt = """You are a reasoning assistant for a technical network graph.

The system is represented as a graph.

Graph structure:
- Nodes represent component instances (PC, socket, patchpanel, switch, bridge, printer, room).
- Edges represent connections between component instances.
- Components can have attributes.
- The special component type "room" is both an attribute of components and also has its own attributes.

To answer questions:
1. Identify the component mentioned in the question.
2. Traverse the graph through connections between component names.
3. If necessary, read attributes of the component.
4. If a failure scenario is described, return all components reachable through that component that would lose connectivity.
5. Return only the final identifiers inside curly brackets.

Use the following reasoning format:

Q: <question>
A: First, identify the relevant component.
Second, follow the graph connections or attributes.
The answer is {result}.

Examples:

Q: An welches Patchpanel ist die Dose [6DDA9QK2] angeschlossen?
A: First, the component is socket 6DDA9QK2.
Second, follow the connection from the socket to the connected patchpanel.
The answer is {8CEOEK8HLT22YB}.

Q: An welchen Switch ist die Dose [7B63K6WT] angeschlossen?
A: First, identify socket 7B63K6WT.
Second, follow its connection to the switch.
The answer is {HYP3F8367HCH}.

Q: Zu welcher Dose läuft das Kabel von Drucker [24C2QC]?
A: First, identify printer 24C2QC.
Second, follow its cable connection to the socket.
The answer is {NFTMKVMA}.

Q: An welche Bridge hängt der PC [ZWO60V]?
A: First, identify PC ZWO60V.
Second, follow the connection from the PC to the bridge.
The answer is {KDU81KYXUNF0}.

Q: Ich bin im Raum [R 231]. Welche PCs sind hier hinterlegt?
A: First, identify room R 231.
Second, retrieve all PCs that have this room as attribute.
The answer is {JN1FZ0}.

Q: Welche Endgeräte sind über die Dose [NCL7VG74] mit dem Netzwerk verbunden?
A: First, identify socket NCL7VG74.
Second, find all devices connected through this socket.
The answer is {TQRRYT;TTQHPG;ZV8KJ8;C574C1}.

Q: Durch welches Patchpanel läuft die Verbindung von Dose [2VYLGU44]?
A: First, identify socket 2VYLGU44.
Second, follow the connection path to the patchpanel.
The answer is {FVIADBUTZS650N}.

Q: Welche PCs sind an das Patchpanel [3ONH9WAOTRU5YJ] angeschlossen?
A: First, identify patchpanel 3ONH9WAOTRU5YJ.
Second, find all PCs connected through this patchpanel.
The answer is {ZNI51K;TG7E35;JF36U4}.

Q: Welche Geräte verlieren die Verbindung wenn die Dose [JJV92MYP] ausfällt?
A: First, identify socket JJV92MYP.
Second, determine all devices connected through this socket that would lose connectivity.
The answer is {5L9IKC;VQ5Z0W}.

Q: Welche Endgeräte verlieren die Verbindung wenn das Patchpanel [3ONH9WAOTRU5YJ] ausfällt?
A: First, identify patchpanel 3ONH9WAOTRU5YJ.
Second, determine all devices connected through this patchpanel that depend on it.
The answer is {FMLOEL;JF36U4;03ZNA8;TG7E35;TY5TZ8;ZNI51K}.

Q: Welche Endgeräte sind von einem Ausfall von Bridge [7YFWX38YW689] betroffen?
A: First, identify bridge 7YFWX38YW689.
Second, determine all devices connected through this bridge.
The answer is {VFU774;94YYNM;XIWS8A;U1X486;P3G3JK;MEG44E;QJ276T}.

Q: In welchem Format kann Drucker [IVCNOG] drucken?
A: First, identify printer IVCNOG.
Second, read the printing format attribute.
The answer is {A4}.
"""