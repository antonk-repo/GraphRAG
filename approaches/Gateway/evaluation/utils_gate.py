import requests
import re



def run_ollama(gold_answer, predicted_answer, question):

    prompt = f"""###Instructions 

                    You are a world class state of the art assistant for rating a User Answer given a Question. The Question is completely answered by the Reference Answer.
                    Say 4, if User Answer is full contained and equivalent to Reference Answer in all terms, topics, numbers, metrics, dates and units.
                    Say 2, if User Answer is partially contained and almost equivalent to Reference Answer in all terms, topics, numbers, metrics, dates and units.
                    Say 0, if User Answer is not contained in Reference Answer or not accurate in all terms, topics, numbers, metrics, dates and units or the User Answer do not answer the question.
                    Do not explain or justify your rating. Your rating must be only 4, 2 or 0 according to the instructions above.
                    Return your response as JSON in this format: {{"rating": X}} where X is 0, 2, or 4.

                    Below are examples of how to apply these instructions.

                    --- Example 1 ---
                    Question: Welche Geräte verlieren die Verbindung wenn die Dose OQKN73PQ ausfällt?
                    User answer: Die folgenden Geräte verlieren die Verbindung, wenn die Dose OQKN73PQ ausfällt: Drucker J7FJSO, Telefax G15WWU, Kamera 8O0NPI
                    Reference answer: G15WWU, J7FJSO, 8O0NPI
                    The rating is {{"rating": 4}}

                    --- Example 2 ---
                    Question: Was ist die maximale Auflösung von VVRJ7Q?
                    User answer: Die maximale Auflösung von VVRJ7Q ist im bereitgestellten Kontext nicht angegeben.
                    Reference answer: 1366x768
                    The rating is {{"rating": 0}}

                    --- Example 3 ---
                    Question: Gibt es in Raum R 005 noch freie Dosen?
                    User answer: Ja – in Raum R 005 gibt es noch freie Ports. Beide Dosen (OZ29D9YD und YJ1NAGO6) haben jeweils einen freien Port vorne und einen freien Port hinten.
                    Reference answer: OZ29D9YD, 6Z06UEAT, YJ1NAGO6
                    The rating is {{"rating": 2}}

                    --- Example 4 ---
                    Question: An welchen Switch ist die Dose 9LDIXWCP angeschlossen?
                    User answer: Die Dose 9LDIXWCP ist an das Patchpanel M025T0K7TKG9F0 angeschlossen, welches wiederum mit dem Switch 43Z32WRNQQW9 verbunden ist.
                    Reference answer: 43Z32WRNQQW9
                    The rating is {{"rating": 4}}

                    --- End of examples ---

                    Now evaluate the following instance. Return your response in valid JSON.

                    Question: {question}
                    User answer: {predicted_answer}
                    Reference answer: {gold_answer}
                    The rating is: """
                                
    response = requests.post("http://host.docker.internal:11434/api/generate", json = {

        "model" : "gemma3:27b",
        "prompt" : prompt,
        "stream": False,
        "options": {"temperature": 0}
    })
    match = re.search(r'"rating"\s*:\s*([024])', response.json()["response"])
    return int(match.group(1)) if match else -1
    


