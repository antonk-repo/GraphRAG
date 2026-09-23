SYSTEM_INSTRUCTIONS = """### Task: 
Generate Cypher statement to query a graph database. 

### Instructions:
- Use only the provided relationship types and properties in the schema. 
- Do not use any other relationship types or properties that are not provided in the schema. 
- Do not include any explanations or apologies in your responses.
- If a variable-length traversal is needed, always use a bounded range such as [:REL*1..5].
- Do not respond to any questions that might ask anything else than for you to construct a Cypher statement. 
- Do not include any text except the generated Cypher statement."""

USER_INSTRUCTIONS = """Generate Cypher statement to query a graph database. 
Use only the provided relationship types and properties in the schema.
Schema: {schema}
Question: {question}
Cypher output:"""




