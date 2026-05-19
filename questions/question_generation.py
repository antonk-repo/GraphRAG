import random

from config import Config
from utils.db_connectors import GraphDBConnector
import os

#python -m questions.question_generation   

class QuestionGenerator:
    def __init__(self, config: Config, include_property_questions=True, gnn_training=False):
        self.config = config
        self.include_property_questions = include_property_questions
        self.gnn_training = gnn_training

        self.graph_db = GraphDBConnector(config)

    def run(self):
        questions = []
        os.makedirs(self.config.DATA_PATH, exist_ok=True)

        if self.include_property_questions:
            questions += self.property_question1()
            questions += self.property_question2()
            questions += self.property_question3()
            questions += self.property_question4()
            #questions += self.property_question5()
            questions += self.property_question6()
            questions += self.property_question7()
            questions += self.property_question8()
            questions += self.property_question9()
            questions += self.property_question10()
            questions += self.property_question11()
            #questions += self.property_question12()

        questions += self.connectivity_question1()
        questions += self.connectivity_question2()
        questions += self.connectivity_question3()
        questions += self.connectivity_question4()
        questions += self.connectivity_question5()
        questions += self.connectivity_question6()
        questions += self.connectivity_question7()
        questions += self.connectivity_question8()
        questions += self.connectivity_question9()
        questions += self.connectivity_question10()
        questions += self.connectivity_question11()
        questions += self.connectivity_question12()
        questions += self.connectivity_question13()

        if not questions:
            print("Keine Fragen generiert. Erstelle zunächst die Property Neo4j um anschließend Fragen generieren zu können.")
            return
        random.shuffle(questions)

        print(f"Generated {len(questions)} questions. ")

        if self.gnn_training:
            test_split = int(0.2 * len(questions))   # 20% for testing
            with open(f"{self.config.DATA_PATH}/qa_test.txt", "w", encoding="utf-8") as f_test:
                for question in questions[:test_split]:
                    f_test.write(question + "\n")

            with open(f"{self.config.DATA_PATH}/qa_train.txt", "w", encoding="utf-8") as f_train:
                for question in questions[test_split:]:
                    f_train.write(question + "\n")
        else:
            with open(f"{self.config.DATA_PATH}/qa_eval.txt", "w", encoding="utf-8") as f:
                for question in questions:
                    f.write(question + "\n")

    def property_question1(self) -> list[str]:
        questions = []

        templates = [
            "Wo kann ich [{entity}] drucken? | {gold_answer}",
            "In welchem Raum kann ich im Format [{entity}] drucken? | {gold_answer}",
            "In welchem Raum steht ein [{entity}] Drucker? | {gold_answer}"
        ]

        records = self.graph_db.execute("MATCH (n:Drucker) RETURN n")

        format_dict = {}

        for item in records:
            if "Raum" in item["n"] and "Format" in item["n"]:
                if item["n"]["Format"] in format_dict:
                    format_dict[item["n"]["Format"]].append(item["n"]["Raum"])
                else:
                    format_dict[item["n"]["Format"]] = [item["n"]["Raum"]]

        for key, value in format_dict.items():
            questions.append(random.choice(templates).format(
                entity=key,
                gold_answer=';'.join(value),
            ))

        return questions

    def property_question2(self) -> list[str]:
        questions = []

        templates = [
            "Welche Auflösung unterstützt der PC [{entity}]? | {gold_answer}",
            "Was ist die maximale Auflösung von [{entity}]? | {gold_answer}",
            "Welche Auflösung darf der Bildschirm den ich an den PC [{entity}] anschließe maximal haben? | {gold_answer}"
        ]

        records = self.graph_db.execute("MATCH (n:PC) RETURN n")
        for item in records:
            if "Auflösung" in item["n"]:
                questions.append(random.choice(templates).format(
                    entity=item['n']['Name'],
                    gold_answer=item['n']['Auflösung']
                ))

        return questions

    def property_question3(self) -> list[str]:
        questions = []

        templates = [
            "Welche PCs stehen in Raum [{entity}]? | {gold_answer}",
            "Ich bin im Raum [{entity}]. Welche PCs sind hier hinterlegt? | {gold_answer}",
        ]

        room_dict = {}

        records = self.graph_db.execute("MATCH (n:PC) RETURN n")

        for item in records:
            if "Raum" in item["n"]:
                if item["n"]["Raum"] not in room_dict:
                    room_dict[item["n"]["Raum"]] = [item["n"]["Name"]]
                else:
                    room_dict[item["n"]["Raum"]].append(item["n"]["Name"])

        for key, value in room_dict.items():
            questions.append(random.choice(templates).format(
                entity=key,
                gold_answer=';'.join(value)
            ))

        return questions

    def property_question4(self) -> list[str]:
        questions = []

        templates = [
            "In welchem Format kann Drucker [{entity}] drucken? | {gold_answer}",
            "Welches Format unterstützt der Drucker [{entity}]? | {gold_answer}",
            "Welche Ausgabeformate sind für den Drucker [{entity}] hinterlegt? | {gold_answer}"
        ]

        records = self.graph_db.execute("MATCH (n:Drucker) RETURN n")

        for item in records:
            if item["n"]["Format"]:
                questions.append(random.choice(templates).format(
                    entity=item['n']['Name'],
                    gold_answer=item['n']['Format']
                ))

        return questions

    def property_question5(self) -> list[str]:
        questions = []

        templates = [
            "Hat das Telefon [{entity}] einen eingebauten Lautsprecher? | {gold_answer}",
            "Kann ich mit dem Telefon [{entity}] auch laut telefonieren? | {gold_answer}"
        ]

        records = self.graph_db.execute("MATCH (n:Telefon) RETURN n")

        for item in records:
            if item["n"]["Lautsprecher"]:
                answer = item["n"]["Lautsprecher"] == "j"
            else:
                answer = "n"

            questions.append(random.choice(templates).format(
                entity=item['n']['Name'],
                gold_answer=answer
            ))

        return questions

    def property_question6(self) -> list[str]:
        questions = []

        templates = [
            "Der Raum [{entity}] benötigt neue Teppichböden. Wieviel Quadratmeter Teppich muss ich bestellen? | {gold_answer}",
            "Wie groß ist die Grundfläche vom Raum [{entity}]? | {gold_answer}",
            "Welche Größe ist für den Raum [{entity}] hinterlegt? | {gold_answer}"
        ]

        records = self.graph_db.execute("MATCH (n:Raum) RETURN n")

        for item in records:
            if "Fläche" in item["n"]:
                questions.append(random.choice(templates).format(
                    entity=item['n']['Name'],
                    gold_answer=f"{item['n']['Fläche']}{'' if self.gnn_training else ' m²'}"
                ))

        return questions

    def property_question7(self) -> list[str]:
        questions = []

        templates = [
            "Wie viele Etagen hat das Gebäude [{entity}]? | {gold_answer}",
            "Wie viele Geschosse hat das Gebäude [{entity}]? | {gold_answer}"
        ]

        records = self.graph_db.execute("MATCH (n:Gebäude) RETURN n")

        for item in records:
            if "Etagen" in item["n"]:
                questions.append(random.choice(templates).format(
                    entity=item['n']['Name'],
                    gold_answer=item['n']['Etagen']
                ))

        return questions

    def property_question8(self) -> list[str]:
        questions = []

        templates = [
            "Wie lautet die Adresse vom Gebäude [{entity}]? | {gold_answer}",
            "Nenne mir die Anschrift von [{entity}]. | {gold_answer}",
            "Wo genau befindet sich das Gebäude [{entity}]? | {gold_answer}"
        ]

        records = self.graph_db.execute("MATCH (n:Gebäude) RETURN n")

        for item in records:
            if "Straße" in item["n"]:
                questions.append(random.choice(templates).format(
                    entity=item['n']['Name'],
                    gold_answer=item['n']['Straße']
                ))

        return questions

    def property_question9(self) -> list[str]:
        questions = []

        templates = [
            "Auf welcher Höhe befindet sich die Dose [{entity}]? | {gold_answer}",
            "Wie hoch hängt die Dose [{entity}]? | {gold_answer}"
        ]

        records = self.graph_db.execute("MATCH (n:Dose) RETURN n")

        for item in records:
            if "Höhe" in item["n"]:
                questions.append(random.choice(templates).format(
                    entity=item['n']['Name'],
                    gold_answer=f"{item['n']['Höhe']}{'' if self.gnn_training else ' mm'}"
                ))

        return questions

    def property_question10(self) -> list[str]:
        questions = []

        templates = [
            "In welchen Schrank- oder Patchgruppen ist der Schrank [{entity}] enthalten? | {gold_answer}",
            "Zu welcher Schrank- oder Patchgruppe gehört der Schrank [{entity}]? | {gold_answer}",
            "Nenne mir die Gruppenzugehörigkeit vom Schrank [{entity}]? | {gold_answer}"
        ]

        records = self.graph_db.execute("MATCH (n) WHERE n.Gruppentyp IN ['SCHRANK', 'PATCH'] RETURN n")

        for item in records:
            questions.append(random.choice(templates).format(
                entity=item['n']['Name'],
                gold_answer=item['n']['Gruppenbezeichnung']
            ))

        return questions

    def property_question11(self) -> list[str]:
        questions = []

        templates = [
            "Welche Dosen in Raum [{entity}] sind noch frei? | {gold_answer}",
            "Gibt es in Raum [{entity}] noch freie Dosen? | {gold_answer}",
            "Welche Dose in Raum [{entity}] ist unbelegt? | {gold_answer}",
        ]

        records = self.graph_db.execute("MATCH (n:Dose) WHERE n.PortsVorneBelegt < n.PortsVorne RETURN n")

        room_dict = {}

        for item in records:
            if "Raum" in item["n"]:
                if item["n"]["Raum"] in room_dict:
                    room_dict[item["n"]["Raum"]].append(item["n"]["Name"])
                else:
                    room_dict[item["n"]["Raum"]] = [item["n"]["Name"]]

        for key, value in room_dict.items():
            dosen = list(set(value))
            if len(dosen) > 0:
                questions.append(random.choice(templates).format(
                    entity=key,
                    gold_answer=';'.join(dosen)
                ))

        return questions

    def property_question12(self) -> list[str]:
        # This is not working correctly
        questions = []

        templates = [
            "Welche unbelegte Dose in Raum [{entity}] ist bis zum Switch durchgeschaltet? | {gold_answer}",
            "Gibt es in Raum [{entity}] noch eine freie Dose mit Verbindung zum Switch? | {gold_answer}",
            "An welche Dose in Raum [{entity}] kann ich mich noch ranhängen? Sie sollte bis zum Switch durchgeschaltet sein. | {gold_answer}"
        ]

        records = self.graph_db.execute("MATCH (n:Dose) WHERE n.PortsVorneBelegt < n.PortsVorne RETURN n")

        for item in records:
            query = f"MATCH (n:Dose {{identifier:'{item['n']['identifier']}'}})-[*1..2]-(m:Switch) RETURN m"

            switches = self.graph_db.execute(query)
            switches = list(set([switch["m"]["Name"] for switch in switches]))

            if len(switches) > 0:
                questions.append(random.choice(templates).format(entity=item['n']['Raum'], answer=';'.join(switches)))

        return questions

    def connectivity_question1(self) -> list[str]:
        questions = []

        templates = [
            "Zu welchem Switch führt die Verbindung von Dose [{entity}]? | {gold_answer}",
            "Mit welchem Switch ist die Dose [{entity}] verbunden? | {gold_answer}",
            "An welchen Switch ist die Dose [{entity}] angeschlossen? | {gold_answer}",
            "Zu welchem Switch gelange ich über die Dose [{entity}]? | {gold_answer}"
        ]

        if self.gnn_training:
            templates.append("Ist die Dose [{entity}] bis zum Switch durchgeschaltet? | {gold_answer}")

        records = self.graph_db.execute("MATCH (n:Dose) RETURN n")

        for item in records:
            switches = self.graph_db.execute(f"MATCH (n:Dose {{identifier:'{item['n']['identifier']}'}})-[*1..2]-(m:Switch) RETURN m")
            switches = list(set([switch["m"]["Name"] for switch in switches]))

            if len(switches) > 0:
                questions.append(random.choice(templates).format(
                    entity=item['n']['Name'],
                    gold_answer=';'.join(switches)
                ))

        return questions

    def connectivity_question2(self) -> list[str]:
        questions = []

        templates = [
            "An welche Dose ist der Drucker [{entity}] angeschlossen? | {gold_answer}",
            "Über welche Dose läuft die Verbindung vom Drucker [{entity}]? | {gold_answer}",
            "Zu welcher Dose läuft das Kabel von Drucker [{entity}]? | {gold_answer}"
        ]

        records = self.graph_db.execute("MATCH (n:Drucker) RETURN n")

        for item in records:
            query = f"MATCH (n {{identifier: '{item['n']['identifier']}'}})-[r]->(m:Dose) RETURN m"

            dosen = self.graph_db.execute(query)
            dosen = list(set([dose["m"]["Name"] for dose in dosen]))

            if len(dosen) > 0:
                questions.append(random.choice(templates).format(
                    entity=item['n']['Name'],
                    gold_answer=';'.join(dosen)
                ))

        return questions

    def connectivity_question3(self) -> list[str]:
        questions = []

        templates = [
            "Welche Telefone haben eine Verbindung zur Switch [{entity}]? | {gold_answer}",
            "Sind an die Switch [{entity}] Telefone angeschlossen? | {gold_answer}",
            "Zu welchen Telefonen gelange ich von der Switch [{entity}]? | {gold_answer}"
        ]

        records = self.graph_db.execute("MATCH (n:Switch)-[*1..3]-(m:Telefon) RETURN n")

        records = list(set([item["n"]["Name"] for item in records]))

        for item in records:
            query = f"MATCH (n:Switch {{Name: '{item}'}})-[*1..3]-(m:Telefon) RETURN n, m"

            telefone = self.graph_db.execute(query)
            telefone = list(set([telefon["m"]["Name"] for telefon in telefone]))

            if len(telefone) > 0:
                questions.append(random.choice(templates).format(
                    entity=item,
                    gold_answer=';'.join(telefone)
                ))

        return questions

    def connectivity_question4(self) -> list[str]:
        questions = []

        templates = [
            "Durch welches Patchpanel läuft die Verbindung von Dose [{entity}]? | {gold_answer}",
            "An welches Patchpanel ist die Dose [{entity}] angeschlossen? | {gold_answer}",
            "Zu welchem Patchpanel gelange ich von Dose [{entity}]? | {gold_answer}"
        ]

        records = self.graph_db.execute("MATCH (n:Dose)-[r]-(m:Patchpanel) RETURN n, m")
        for item in records:
            questions.append(random.choice(templates).format(
                entity=item['n']['Name'],
                gold_answer=item['m']['Name']
            ))

        return questions

    def connectivity_question5(self) -> list[str]:
        questions = []

        templates = [
            "An welche Switch hängt der PC [{entity}]? | {gold_answer}",
            "Über welche Switch läuft die Verbindung von PC [{entity}]? | {gold_answer}",
            "Zu welcher Switch führt das Ethernetkabel von PC [{entity}]? | {gold_answer}"
        ]

        records = self.graph_db.execute("MATCH (n:PC)-[*1..3]-(m:Switch) RETURN n")

        records = list(set([item["n"]["Name"] for item in records]))

        for item in records:
            query = f"MATCH (n:PC {{Name: '{item}'}})-[*1..3]-(m:Switch) RETURN n, m"

            switches = self.graph_db.execute(query)
            switches = list(set([switch["m"]["Name"] for switch in switches]))

            if len(switches) > 0:
                questions.append(random.choice(templates).format(
                    entity=item,
                    gold_answer=';'.join(switches)
                ))

        return questions

    def connectivity_question6(self) -> list[str]:
        questions = []

        templates = [
            "Welche Endgeräte sind von einem Ausfall von Patchpanel [{entity}] betroffen? | {gold_answer}",
            "Welche Endgeräte verlieren die Verbindung wenn das Patchpanel [{entity}] ausfällt? | {gold_answer}",
            "Welche Endgeräte sind über das Patchpanel [{entity}] mit dem Netzwerk verbunden? | {gold_answer}"
        ]

        records = self.graph_db.execute("MATCH (n:Patchpanel) RETURN n")
        records = list(set([item["n"]["Name"] for item in records]))

        for item in records:
            endgeraete = self.graph_db.execute(
                f"MATCH (n:Patchpanel {{Name: '{item}'}})-[*1..3]-(m:PC|Drucker|Telefon|Lautsprecher|Telefax) RETURN m")

            if self.gnn_training:
                endgeraete = list(set([endgeraet['m']['Name'] for endgeraet in endgeraete]))
            else:
                endgeraete = list(set([f"{endgeraet['m']['Komponententyp']} {endgeraet['m']['Name']}" for endgeraet in endgeraete]))

            if len(endgeraete) > 0:
                questions.append(random.choice(templates).format(
                    entity=item,
                    gold_answer=';'.join(endgeraete)
                ))

        return questions

    def connectivity_question7(self) -> list[str]:
        questions = []

        templates = [
            "Welche Endgeräte sind von einem Ausfall von Switch [{entity}] betroffen? | {gold_answer}",
            "Welche Endgeräte verlieren die Verbindung wenn die Switch [{entity}] ausfällt? | {gold_answer}",
            "Welche Endgeräte sind über die Switch [{entity}] mit dem Netzwerk verbunden? | {gold_answer}"
        ]

        records = self.graph_db.execute("MATCH (n:Switch) RETURN n")
        records = list(set([item["n"]["Name"] for item in records]))

        for item in records:
            endgeraete = self.graph_db.execute(
                f"MATCH (n:Switch {{Name: '{item}'}})-[*1..3]-(m:PC|Drucker|Telefon|Lautsprecher|Telefax) RETURN m")

            if self.gnn_training:
                endgeraete = list(set([endgeraet['m']['Name'] for endgeraet in endgeraete]))
            else:
                endgeraete = list(set([f"{endgeraet['m']['Komponententyp']} {endgeraet['m']['Name']}" for endgeraet in endgeraete]))

            if len(endgeraete) > 0:
                questions.append(random.choice(templates).format(
                    entity=item,
                    gold_answer=';'.join(endgeraete)
                ))

        return questions

    def connectivity_question8(self) -> list[str]:
        questions = []

        templates = [
            "Welche Endgeräte verlieren die Verbindung wenn Dose [{entity}] abgeklemmt wird? | {gold_answer}",
            "Welche Endgeräte sind von einem Ausfall der Dose [{entity}] betroffen? | {gold_answer}",
            "Welche Endgeräte verlieren die Verbindung wenn die Dose [{entity}] ausfällt? | {gold_answer}",
            "Welche Endgeräte sind über die Dose [{entity}] mit dem Netzwerk verbunden? | {gold_answer}"
        ]

        records = self.graph_db.execute("MATCH (n:Dose) RETURN n")
        records = list(set([item["n"]["Name"] for item in records]))

        for item in records:
            endgeraete = self.graph_db.execute(
                f"MATCH (n:Dose {{Name: '{item}'}})-[r]-(m:PC|Drucker|Telefon|Lautsprecher|Telefax|Kamera) RETURN m")

            if self.gnn_training:
                endgeraete = list(set([endgeraet['m']['Name'] for endgeraet in endgeraete]))
            else:
                endgeraete = list(set([f"{endgeraet['m']['Komponententyp']} {endgeraet['m']['Name']}" for endgeraet in endgeraete]))

            if len(endgeraete) > 0:
                questions.append(random.choice(templates).format(
                    entity=item,
                    gold_answer=';'.join(endgeraete)
                ))

        return questions

    def connectivity_question9(self) -> list[str]:
        questions = []

        templates = [
            "Welche Patchpanels wären von einer fehlerhaften Switch [{entity}] betroffen? | {gold_answer}",
            "Welche Patchpanels sind mit der Switch [{entity}] verbunden? | {gold_answer}",
            "Welche Patchpanel verlieren die Verbindung wenn die Switch [{entity}] ausfällt? | {gold_answer}"
        ]

        records = self.graph_db.execute("MATCH (n:Switch) RETURN n")
        records = list(set([item["n"]["Name"] for item in records]))

        for item in records:
            patchpanels = self.graph_db.execute(f"MATCH (n:Switch {{Name: '{item}'}})-[*1..3]-(m:Patchpanel) RETURN m")
            patchpanels = list(set([patchpanel["m"]["Name"] for patchpanel in patchpanels]))

            if len(patchpanels) > 0:
                questions.append(random.choice(templates).format(
                    entity=item,
                    gold_answer=';'.join(patchpanels)
                ))

        return questions

    def connectivity_question10(self) -> list[str]:
        questions = []

        templates = [
            "Welche PCs sind über Patchpanel [{entity}] miteinander verbunden? | {gold_answer}",
            "Welche PCs sind an das Patchpanel [{entity}] angeschlossen? | {gold_answer}",
            "Welche PCs wären von einem Ausfall von Patchpanel [{entity}] beeinflusst? | {gold_answer}"
        ]

        records = self.graph_db.execute("MATCH (n:Patchpanel) RETURN n")
        records = list(set([item["n"]["Name"] for item in records]))

        for item in records:
            pcs = self.graph_db.execute(f"MATCH (n:PC)-[*1..3]-(m:Patchpanel {{Name: '{item}'}}) RETURN n")
            pcs = list(set([pc["n"]["Name"] for pc in pcs]))

            if len(pcs) > 1:
                questions.append(random.choice(templates).format(
                    entity=item,
                    gold_answer=';'.join([f"PC {pcs}" for pcs in pcs])
                ))

        return questions

    def connectivity_question11(self) -> list[str]:
        questions = []

        templates = [
            "Welche redundanten Pfade gibt es zwischen den Switchs [{entity1}] und {entity2}? | {gold_answer}",
            "Wie sind die Switchs [{entity1}] und {entity2} miteinander verbunden? | {gold_answer}",
            "Über welche Verbindung gelange ich von der Switch [{entity1}] zur Switch {entity2}? | {gold_answer}"
        ]

        if self.gnn_training:
            records = self.graph_db.execute(f"MATCH (n:Switch)-[*1..4]-(m:Switch) RETURN n, m")

            for item in records:
                switch1 = item["n"]["Name"]
                switch2 = item["m"]["Name"]

                if switch1 != switch2:
                    questions.append(random.choice(templates).format(
                        entity1=switch1,
                        entity2=switch2,
                        gold_answer=switch2
                    ))
        else:
            records = self.graph_db.execute("MATCH p=shortestPath((n:Switch)-[*1..4]-(m:Switch)) WHERE n.Name <> m.Name RETURN [n in nodes(p)] AS pathNodes")

            for item in records:
                path = " -> ".join([f"{pathNode['Komponententyp']} {pathNode['Name']}" for pathNode in item["pathNodes"]])
                switch1 = item["pathNodes"][0]["Name"]
                switch2 = item["pathNodes"][-1]["Name"]

                questions.append(random.choice(templates).format(
                    entity1=switch1,
                    entity2=switch2,
                    gold_answer=path
                ))

        return questions

    def connectivity_question12(self) -> list[str]:
        questions = []

        templates = [
            "Welche Endgeräte kommunizieren über Patchpanel [{entity}]? | {gold_answer}",
            "Welche Endgeräte sind an das Patchpanel [{entity}] angeschlossen? | {gold_answer}",
            "Welche Endgeräte verlieren die Verbindung wenn das Patchpanel [{entity}] ausfällt? | {gold_answer}"
        ]

        records = self.graph_db.execute("MATCH (n:Patchpanel) RETURN n")
        records = list(set([item["n"]["Name"] for item in records]))

        for item in records:
            endgeraete = self.graph_db.execute(
                f"MATCH (n:PC|Drucker|Telefon|Kamera|Lautsprecher|Telefax)-[*1..3]-(m:Patchpanel {{Name: '{item}'}}) RETURN n")

            if self.gnn_training:
                endgeraete = list(set([endgeraet['n']['Name'] for endgeraet in endgeraete]))
            else:
                endgeraete = list(set([f"{endgeraet['n']['Komponententyp']} {endgeraet['n']['Name']}" for endgeraet in endgeraete]))

            if len(endgeraete) > 1:
                questions.append(random.choice(templates).format(
                    entity=item,
                    gold_answer=';'.join(endgeraete)
                ))

        return questions

    def connectivity_question13(self) -> list[str]:
        questions = []

        templates = [
            "Über welche Verbindung ist PC [{entity1}] mit PC {entity2} verbunden? | {gold_answer}",
            "Nenne mir den Signalweg von PC [{entity1}] zu PC {entity2}. | {gold_answer}",
            "Gibt es einen Signalweg von PC [{entity1}] zu PC {entity2}? | {gold_answer}"
        ]

        if self.gnn_training:
            records = self.graph_db.execute("MATCH (n:PC)-[*1..4]-(m:PC) RETURN n, m")

            for item in records:
                pc1 = item["n"]["Name"]
                pc2 = item["m"]["Name"]

                if pc1 != pc2:
                    questions.append(random.choice(templates).format(entity1=pc1, entity2=pc2, gold_answer=pc2,))
        else:
            records = self.graph_db.execute("MATCH p=shortestPath((n:PC)-[*1..4]-(m:PC)) WHERE n.Name <> m.Name RETURN [n in nodes(p)] AS pathNodes")

            for item in records:
                path = " -> ".join([f"{pathNode['Komponententyp']} {pathNode['Name']}" for pathNode in item["pathNodes"]])
                pc1 = item["pathNodes"][0]["Name"]
                pc2 = item["pathNodes"][-1]["Name"]

                questions.append(random.choice(templates).format(entity1=pc1, entity2=pc2, gold_answer=path))

        return questions


if __name__ == "__main__":
    cfg = Config(
        data_path="./data/generated",
        neo4j_yaml="config/default.neo4j.yaml"
    )

    QuestionGenerator(
        config=cfg,
        include_property_questions=True,
        gnn_training=True
    ).run()
