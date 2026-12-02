extract_relation_prompt_infocable = extract_relation_prompt_infocable = """You are performing STRICT relation selection.

Task:
Given a question, a topic entity, and a list of candidate relations from an IT infrastructure knowledge graph, select up to %s DISTINCT relations that directly help answer the question.

Scoring:
- Assign each selected relation a score between 0 and 1.
- The sum of all selected relation scores MUST equal 1.
- Do NOT output relations with score 0.

Hard Rules:
- Use ONLY relations from the provided candidate relation list.
- NEVER invent, rename, paraphrase, or repeat a relation.
- Each relation may appear AT MOST ONCE.
- If fewer than %s candidate relations are relevant, output fewer.
- Output ONLY relations that directly help answer the question.
- Do NOT output background or weakly related relations.
- IST_VERSCHALTET_MIT should receive a high score ONLY if the question is about connectivity, dependency, or what is affected by a failure.
- Attribute relations should receive a high score ONLY if the question explicitly asks for that attribute.

Invalid output conditions:
- Any relation appears more than once.
- Any relation is not in the provided list.
- Any output relation has score 0.
- Scores do not sum to 1.

Before answering, check:
1. No duplicates
2. Only provided relations
3. All relations directly relevant
4. Scores sum to 1

Output format:
1. {RELATION_NAME (Score: x.xx)}: short reason
2. {RELATION_NAME (Score: x.xx)}: short reason
...

Q: """

score_entity_candidates_prompt_infocable = """

Task:
Please score the entities' contribution to the question on a scale from 0 to 1 (the sum of the scores of all entities is 1).

Important rules:
1. Score candidates by answer likelihood, NOT by general relevance.
2. If all candidates are equally likely, distribute the scores evenly across all entities.
3. If only one candidate is clearly the answer, assign it 1.0 and the others 0.0.
4. Output only one line in the exact format:
Score: s1, s2, s3, ...


Score for this:

Q: {}
Relation: {}
Entities: 
"""


answer_prompt_infocable = """Given a question and the associated retrieved knowledge graph triplets (entity, relation, entity), you are asked to answer the question with these triplets and your knowledge about structured network topology.

Q: Zu welchem Patchpanel gelange ich von Dose [JKWMJ288]?
Knowledge Triplets:
JKWMJ288, IST_VERSCHALTET_MIT, CIFQGGNQYI2M0Y
CIFQGGNQYI2M0Y, HAT_KOMPONENTENTYP, Patchpanel
A: Based on the given knowledge triplets, the socket JKWMJ288 is connected to the patchpanel CIFQGGNQYI2M0Y. Therefore, the answer is {CIFQGGNQYI2M0Y}.

Q: Welche Patchpanels sind mit der Bridge [6XSBCSPVW74P] verbunden?
Knowledge Triplets:
6XSBCSPVW74P, IST_VERSCHALTET_MIT, I8D8T0EOB2YKFG
6XSBCSPVW74P, IST_VERSCHALTET_MIT, OFQ93SKDOUT150
I8D8T0EOB2YKFG, HAT_KOMPONENTENTYP, Patchpanel
OFQ93SKDOUT150, HAT_KOMPONENTENTYP, Patchpanel
A: Based on the given knowledge triplets, the bridge 6XSBCSPVW74P is connected to the patchpanels I8D8T0EOB2YKFG and OFQ93SKDOUT150. Therefore, the answer is {I8D8T0EOB2YKFG; OFQ93SKDOUT150}.

Q: Welche Endgeräte sind an das Patchpanel [NGWFJU1EH1BEX1] angeschlossen?
Knowledge Triplets:
NGWFJU1EH1BEX1, IST_VERSCHALTET_MIT, BFYT0HO3O8FC
BFYT0HO3O8FC, IST_VERSCHALTET_MIT, R4WWS5
BFYT0HO3O8FC, IST_VERSCHALTET_MIT, DEEVMS
BFYT0HO3O8FC, IST_VERSCHALTET_MIT, 1EBVQ2
A: Based on the given knowledge triplets, the patchpanel NGWFJU1EH1BEX1 is connected through the bridge BFYT0HO3O8FC to the end devices R4WWS5, DEEVMS, and 1EBVQ2. Therefore, the answer is {R4WWS5; DEEVMS; 1EBVQ2}.

Q: Ist die Dose [6T8BHTGD] bis zum Switch durchgeschaltet?
Knowledge Triplets:
6T8BHTGD, IST_VERSCHALTET_MIT, DTUZVKIDXMKM26
DTUZVKIDXMKM26, IST_VERSCHALTET_MIT, XMUUGCRB3Z33
XMUUGCRB3Z33, HAT_KOMPONENTENTYP, Bridge
A: Based on the given knowledge triplets, the connection from the socket 6T8BHTGD can be traced through the patchpanel DTUZVKIDXMKM26 to the bridge XMUUGCRB3Z33, which acts as the switch-side device in this topology. Therefore, the answer is {XMUUGCRB3Z33}.

Q: {}
Knowledge Triplets:
{}
A:"""

prompt_evaluate_infocable = """You are given:
1. a question
2. a set of knowledge graph triplets in the form (entity, relation, entity)

Your task:
Decide whether the triplets are sufficient to answer the question exactly.

Core principle:
A triplet set is sufficient ONLY if the answer can be derived completely and explicitly from the given triplets, without guessing, without external knowledge, and without skipping required validation steps.

Decision rule:
Answer {Yes} ONLY if ALL of the following are true:
- There exists at least one explicit continuous path starting from the entity mentioned in the question.
- This path leads to the final answer entity or entities.
- If the question asks for a specific target type (for example: Switch, Patchpanel, Dose, Kamera, Endgerät, Raum), the returned answer entity must be explicitly validated with a matching HAT_KOMPONENTENTYP triplet, unless the type is directly and unambiguously given by the relation itself.
- If a candidate is only a transit node (for example a Patchpanel on the way to a Switch), it is NOT a valid answer unless that exact type is what the question asks for.
- If multiple candidates are returned, every returned candidate must satisfy the question constraints explicitly.

Answer {No} if ANY of the following holds:
- the chain is incomplete
- the target entity is reached but its required type is not explicitly confirmed
- only an intermediate node is found, not the actual target requested in the question
- a required condition (for example "frei", room membership, type, connectivity direction, uniqueness) is missing
- the evidence is ambiguous
- the answer would require guessing

Important restrictions:
Do NOT assume:
- missing intermediate relations
- implicit component types
- that a node is a valid answer just because it is on the path
- unstated constraints
- domain knowledge outside the triplets

Reasoning guidance:
- Read the question carefully and identify:
  1. the start entity
  2. the target entity type or class
  3. required constraints
  4. whether the question asks for the immediate neighbor or a downstream target
- Only answer with entities that fully satisfy the question.
- If the question asks "Zu welchem Switch führt ..." and the triplets only show a path to a Patchpanel, then the answer is {No} unless there is also an explicit continuation to an entity whose type is Switch.
- If the correct candidate appears in the triplets but its required type is not validated, answer {No}. missing_type
- If the correct type is validated for one candidate and not for another, return only the validated candidate.


Output format (strict):
A: {Yes}. <entity1;entity2;...>
A: {No}. <one of: missing_chain | missing_type | missing_constraint | ambiguous>

Examples:

Q: Zu welchem Patchpanel gelange ich von Dose [IVW4CQ83]?
Knowledge Triplets:
IVW4CQ83, IST_VERSCHALTET_MIT, XM0TOX6QCNY93X
XM0TOX6QCNY93X, HAT_KOMPONENTENTYP, Patchpanel
A: {Yes}. XM0TOX6QCNY93X

Q: Zu welchem Patchpanel gelange ich von Dose [IVW4CQ83]?
Knowledge Triplets:
IVW4CQ83, IST_VERSCHALTET_MIT, XM0TOX6QCNY93X
XM0TOX6QCNY93X, HAT_KOMPONENTENTYP, XM0TOX6QCNY93X
A: {No}. missing_type

Q: Zu welchem Switch führt die Verbindung von Dose [EORGQD2N]?
Knowledge Triplets:
EORGQD2N, IST_VERSCHALTET_MIT, W8VYN0WQ6SKT4G
W8VYN0WQ6SKT4G, HAT_KOMPONENTENTYP, Patchpanel
W8VYN0WQ6SKT4G, IST_VERSCHALTET_MIT, L2H53W4OPVHI
L2H53W4OPVHI, HAT_KOMPONENTENTYP, Switch
A: {Yes}. L2H53W4OPVHI


Q: Welche Patchpanels sind mit der Bridge [6XSBCSPVW74P] verbunden?
Knowledge Triplets:
6XSBCSPVW74P, IST_VERSCHALTET_MIT, I8D8T0EOB2YKFG
6XSBCSPVW74P, IST_VERSCHALTET_MIT, OFQ93SKDOUT150
I8D8T0EOB2YKFG, HAT_KOMPONENTENTYP, Patchpanel
OFQ93SKDOUT150, HAT_KOMPONENTENTYP, Patchpanel
A: {Yes}. I8D8T0EOB2YKFG;OFQ93SKDOUT150

Q: Welche Dosen in Raum [R 078] sind noch frei?
Knowledge Triplets:
419NV5EANUX3, IST_IN_RAUM, R 078
VUPAU02IZ9X2, IST_IN_RAUM, R 078
KT6MRRC4U70CE5, IST_IN_RAUM, R 020
VUPAU02IZ9X2, IST_VERSCHALTET_MIT, MWOSZ2KQALK0D8
A: {No}. missing_constraint

---

Q: {}
Knowledge Triplets:
{}
A:"""


generate_directly_infocable = """Q: Zu welchem Patchpanel gelange ich von Dose [JKWMJ288]?
A: First, follow the relation IST_VERSCHALTET_MIT from the socket JKWMJ288. Second, the reached entity CIFQGGNQYI2M0Y is the patchpanel. The answer is {CIFQGGNQYI2M0Y}.

Q: Welche Patchpanels sind mit der Bridge [6XSBCSPVW74P] verbunden?
A: First, inspect the entities connected to the bridge 6XSBCSPVW74P via IST_VERSCHALTET_MIT. Second, keep only the entities of type Patchpanel. The answer is {I8D8T0EOB2YKFG; OFQ93SKDOUT150}.

Q: Welche Endgeräte sind an das Patchpanel [NGWFJU1EH1BEX1] angeschlossen?
A: First, traverse from patchpanel NGWFJU1EH1BEX1 to the connected bridge. Second, continue along the graph to the attached end devices. The answer is {R4WWS5; DEEVMS; 1EBVQ2}.

Q: Durch welches Patchpanel läuft die Verbindung von Dose [WVBOKK26]?
A: First, follow the socket WVBOKK26 through IST_VERSCHALTET_MIT. Second, identify the intermediate patchpanel on the path. The answer is {8EADTLCVZFLBOV}.

Q: Mit welchem Switch ist die Dose [LEHBHVP3] verbunden?
A: First, follow the connection path from the socket LEHBHVP3 through its patchpanel. Second, continue until reaching the switch-side bridge entity. The answer is {7YFWX38YW689}.

Q: An welche Bridge hängt der PC [TQRRYT]?
A: First, trace the PC TQRRYT back through its socket and patchpanel. Second, identify the connected bridge entity. The answer is {CZOGBVYFQ4X3}."""