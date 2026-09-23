import random

from config import Config
from utils.db_connectors import GraphDBConnector


class QuestionGenerator:
    def __init__(self, config: Config, include_property_questions=True, gnn_training=False):
        self.config = config
        self.include_property_questions = include_property_questions
        self.gnn_training = gnn_training

        self.graph_db = GraphDBConnector(config)

    def run(self):
        questions = []

        generators = [
            self.connectivity_question1, self.connectivity_question2, self.connectivity_question3,
            self.connectivity_question4, self.connectivity_question5, self.connectivity_question6,
            self.connectivity_question7, self.connectivity_question8, self.connectivity_question9,
            self.connectivity_question10, self.connectivity_question11, self.connectivity_question12,
            self.connectivity_question13, self.connectivity_question14, self.connectivity_question15,
            self.connectivity_question16, self.connectivity_question17, self.connectivity_question18,
            self.connectivity_question19, self.connectivity_question20
        ]

        if self.include_property_questions:
            generators += [
                self.property_question1, self.property_question2, self.property_question3,
                self.property_question4, self.property_question5, self.property_question6,
                self.property_question7, self.property_question8, self.property_question9,
                self.property_question11, self.property_question12,
                self.property_question13, self.property_question14, self.property_question15,
                self.property_question16, self.property_question17, self.property_question18,
                self.property_question19, self.property_question21
            ]

        if self.gnn_training:
            sample_size = 200
        else:
            sample_size = 70

        for generator in generators:
            generated_questions = generator()

            print(f"{len(generated_questions)}\t{generated_questions[0]}")


            if len(generated_questions) > sample_size:
                generated_questions = random.sample(generated_questions, sample_size)

            questions += generated_questions

        random.shuffle(questions)

        print(f"Generated {len(questions)} questions. ")

        if self.gnn_training:
            train_split = int(0.8 * len(questions))   # 20% for testing
            dev_split = int(train_split * 0.9)              # 10% des trainings für dev

            with open(f"{self.config.DATA_PATH}/qa_test.txt", "w", encoding="utf-8") as f_test:
                for question in questions[train_split:]:
                    f_test.write(question + "\n")
            
            with open(f"{self.config.DATA_PATH}/qa_train.txt", "w", encoding="utf-8") as f_train:
                for question in questions[:dev_split]:
                    f_train.write(question + "\n")
            
            with open(f"{self.config.DATA_PATH}/qa_dev.txt", "w", encoding="utf-8") as f_dev:
                for question in questions[dev_split:train_split]:
                    f_dev.write(question + "\n")
            
        else:
            with open(f"{self.config.DATA_PATH}/qa_eval.txt", "w", encoding="utf-8") as f:
                for question in questions:
                    f.write(question + "\n")

    def property_question1(self) -> list[str]:
        questions = []

        templates = [
            "Where can I print [{entity}]? | {gold_answer}",
            "In which room can I print in [{entity}] format? | {gold_answer}",
            "In which rooms are the [{entity}] printers located? | {gold_answer}",
            "Where are the [{entity}] printers? | {gold_answer}",
            "Which rooms have [{entity}] printers? | {gold_answer}",
            "Where can I find a [{entity}] printer? | {gold_answer}",
            "In which room is a [{entity}] printer available? | {gold_answer}",
            "Where is it possible to print in [{entity}] format? | {gold_answer}",
            "Which rooms offer [{entity}] printing? | {gold_answer}",
            "Where do I go to print [{entity}]? | {gold_answer}",
            "In what rooms can I print [{entity}]? | {gold_answer}",
            "Where can [{entity}] documents be printed? | {gold_answer}",
            "Which rooms are equipped with [{entity}] printers? | {gold_answer}",
            "Where is [{entity}] printing available? | {gold_answer}",
        ]

        records = self.graph_db.execute("MATCH (n:Printer) RETURN n")

        format_dict = {}

        for item in records:
            if "Room" in item["n"] and "Format" in item["n"]:
                if item["n"]["Format"] in format_dict:
                    format_dict[item["n"]["Format"]].append(item["n"]["Room"])
                else:
                    format_dict[item["n"]["Format"]] = [item["n"]["Room"]]

        for key, value in format_dict.items():
            questions.append(random.choice(templates).format(
                entity=key,
                gold_answer=';'.join(value),
            ))

        return questions

    def property_question2(self) -> list[str]:
        questions = []

        templates = [
            "Which resolution does the PC [{entity}] support? | {gold_answer}",
            "What is the maximum resolution of [{entity}]? | {gold_answer}",
            "What is the maximum resolution for the monitor I'm connecting to the PC [{entity}]? | {gold_answer}",
            "What resolution can the PC [{entity}] handle? | {gold_answer}",
            "What is the highest resolution supported by [{entity}]? | {gold_answer}",
            "Up to which resolution does the PC [{entity}] support? | {gold_answer}",
            "What is the max resolution of the PC [{entity}]? | {gold_answer}",
            "What screen resolution does [{entity}] support? | {gold_answer}",
            "What is the highest screen resolution I can use with the PC [{entity}]? | {gold_answer}",
            "Which monitor resolution is supported by the PC [{entity}]? | {gold_answer}",
            "What display resolution can I use with [{entity}]? | {gold_answer}",
            "What is the maximum display resolution of the PC [{entity}]? | {gold_answer}",
            "How high can the resolution go on the PC [{entity}]? | {gold_answer}",
            "What is the resolution limit of the PC [{entity}]? | {gold_answer}",
        ]

        records = self.graph_db.execute("MATCH (n:PC) RETURN n")
        for item in records:
            if "Resolution" in item["n"]:
                questions.append(random.choice(templates).format(
                    entity=item['n']['Name'],
                    gold_answer=item['n']['Resolution']
                ))

        return questions

    def property_question3(self) -> list[str]:
        questions = []

        templates = [
            "Which PCs are located in room [{entity}]? | {gold_answer}",
            "I am in room [{entity}]. Which PCs are located here? | {gold_answer}",
            "What PCs can I find in room [{entity}]? | {gold_answer}",
            "Which computers are available in room [{entity}]? | {gold_answer}",
            "What computers are located in room [{entity}]? | {gold_answer}",
            "Which PCs are available in room [{entity}]? | {gold_answer}",
            "What PCs are in room [{entity}]? | {gold_answer}",
            "Which computers can I find in room [{entity}]? | {gold_answer}",
            "Which PCs does room [{entity}] have? | {gold_answer}",
            "What computers does room [{entity}] contain? | {gold_answer}",
            "I need a PC in room [{entity}]. Which ones are there? | {gold_answer}",
            "Can you tell me which PCs are in room [{entity}]? | {gold_answer}",
            "How many and which PCs are located in room [{entity}]? | {gold_answer}",
        ]

        room_dict = {}

        records = self.graph_db.execute("MATCH (n:PC) RETURN n")

        for item in records:
            if "Room" in item["n"]:
                if item["n"]["Room"] not in room_dict:
                    room_dict[item["n"]["Room"]] = [item["n"]["Name"]]
                else:
                    room_dict[item["n"]["Room"]].append(item["n"]["Name"])

        for key, value in room_dict.items():
            questions.append(random.choice(templates).format(
                entity=key,
                gold_answer=';'.join(value)
            ))

        return questions

    def property_question4(self) -> list[str]:
        questions = []

        templates = [
            "What paper sizes can the [{entity}] printer handle? | {gold_answer}",
            "What paper sizes does the [{entity}] printer support? | {gold_answer}",
            "Which paper output formats are documented for the printer [{entity}]? | {gold_answer}",
            "Which paper formats does the [{entity}] printer support? | {gold_answer}",
            "What paper formats can I use with the [{entity}] printer? | {gold_answer}",
            "Which paper sizes are supported by the [{entity}] printer? | {gold_answer}",
            "What sizes of paper can the [{entity}] printer process? | {gold_answer}",
            "Which paper formats are available on the [{entity}] printer? | {gold_answer}",
            "What paper sizes is the [{entity}] printer compatible with? | {gold_answer}",
            "Which paper sizes can I print with the [{entity}] printer? | {gold_answer}",
            "What formats of paper does the [{entity}] printer accept? | {gold_answer}",
            "Which paper sizes are listed for the [{entity}] printer? | {gold_answer}",
            "What are the supported paper sizes of the [{entity}] printer? | {gold_answer}",
            "Which paper dimensions does the [{entity}] printer support? | {gold_answer}",
        ]

        records = self.graph_db.execute("MATCH (n:Printer) RETURN n")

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
            "Does the phone [{entity}] have a built-in speaker? | {gold_answer}",
            "Can I make hands-free calls with the phone [{entity}]? | {gold_answer}",
            "Is there a built-in speaker on the phone [{entity}]? | {gold_answer}",
            "Does [{entity}] support hands-free calling? | {gold_answer}",
            "Is a speakerphone function available on the [{entity}]? | {gold_answer}",
            "Does the [{entity}] phone have a speakerphone? | {gold_answer}",
            "Can the phone [{entity}] be used hands-free? | {gold_answer}",
            "Is hands-free calling possible with the phone [{entity}]? | {gold_answer}",
            "Does [{entity}] have a loudspeaker for hands-free calls? | {gold_answer}",
            "Is there a speakerphone feature on the [{entity}]? | {gold_answer}",
            "Can I use the [{entity}] without holding it to my ear? | {gold_answer}",
            "Does the [{entity}] support a built-in loudspeaker? | {gold_answer}",
            "Is the phone [{entity}] equipped with a built-in speaker? | {gold_answer}",
            "Can I activate a hands-free mode on the phone [{entity}]? | {gold_answer}",
        ]

        records = self.graph_db.execute("MATCH (n:Phone) RETURN n")

        for item in records:
            if item["n"]["Loudspeaker"] and item["n"]["Loudspeaker"] == "y":
                answer = "Yes"
            else:
                answer = "No"

            questions.append(random.choice(templates).format(
                entity=item['n']['Name'],
                gold_answer=answer
            ))

        return questions

    def property_question6(self) -> list[str]:
        questions = []

        templates = [
            "The room [{entity}] needs new carpeting. How many square meters of carpet do I need to order? | {gold_answer}",
            "What is the floor area of room [{entity}]? | {gold_answer}",
            "What size is specified for the room [{entity}]? | {gold_answer}",
            "How large is room [{entity}]? | {gold_answer}",
            "What is the area of room [{entity}]? | {gold_answer}",
            "How many square meters does room [{entity}] have? | {gold_answer}",
            "How big is room [{entity}]? | {gold_answer}",
            "What is the size of room [{entity}]? | {gold_answer}",
            "What are the dimensions of room [{entity}]? | {gold_answer}",
            "How much floor space does room [{entity}] have? | {gold_answer}",
            "I need to renovate room [{entity}]. What is its floor area? | {gold_answer}",
            "Can you tell me the size of room [{entity}]? | {gold_answer}",
            "What is the recorded floor space for room [{entity}]? | {gold_answer}",
        ]

        records = self.graph_db.execute("MATCH (n:Room) RETURN n")

        for item in records:
            if "Area_in_square_meters" in item["n"]:
                questions.append(random.choice(templates).format(
                    entity=item['n']['Name'],
                    gold_answer=f"{item['n']['Area_in_square_meters']}{'' if self.gnn_training else ' m²'}"
                ))

        return questions

    def property_question7(self) -> list[str]:
        questions = []

        templates = [
            "How many floors does the building [{entity}] have? | {gold_answer}",
            "How many stories does the building [{entity}] have? | {gold_answer}",
            "How many levels does the building [{entity}] have? | {gold_answer}",
            "What is the number of floors in the building [{entity}]? | {gold_answer}",
            "Over how many floors does the building [{entity}] extend? | {gold_answer}",
            "How tall is the building [{entity}] in terms of floors? | {gold_answer}",
            "How many storeys does [{entity}] have? | {gold_answer}",
            "What is the floor count of the building [{entity}]? | {gold_answer}",
            "How many floors can be found in the building [{entity}]? | {gold_answer}",
            "How many levels are there in the building [{entity}]? | {gold_answer}",
            "Can you tell me how many floors the building [{entity}] has? | {gold_answer}",
            "I am looking for a room in [{entity}]. How many floors does it have? | {gold_answer}",
            "What is the total number of floors in [{entity}]? | {gold_answer}",
            "How many above-ground floors does the building [{entity}] have? | {gold_answer}",
        ]

        records = self.graph_db.execute("MATCH (n:Building) RETURN n")

        for item in records:
            if "Floors" in item["n"]:
                questions.append(random.choice(templates).format(
                    entity=item['n']['Name'],
                    gold_answer=item['n']['Floors']
                ))

        return questions

    def property_question8(self) -> list[str]:
        questions = []

        templates = [
            "What is the address of the [{entity}] building? | {gold_answer}",
            "Give me the address of [{entity}]. | {gold_answer}",
            "Where exactly is the building [{entity}] located? | {gold_answer}",
            "Where is the building [{entity}] located? | {gold_answer}",
            "What is the exact address of [{entity}]? | {gold_answer}",
            "Can you tell me the address of the building [{entity}]? | {gold_answer}",
            "Where can I find the building [{entity}]? | {gold_answer}",
            "What street is the building [{entity}] on? | {gold_answer}",
            "How do I get to the building [{entity}]? | {gold_answer}",
            "I am looking for the building [{entity}]. What is its address? | {gold_answer}",
            "What is the location of the [{entity}] building? | {gold_answer}",
            "Where is [{entity}] situated? | {gold_answer}",
            "At what address is the building [{entity}] registered? | {gold_answer}",
            "Which street and number is the building [{entity}] located at? | {gold_answer}",
        ]

        records = self.graph_db.execute("MATCH (n:Building) RETURN n")

        for item in records:
            if "Street" in item["n"]:
                questions.append(random.choice(templates).format(
                    entity=item['n']['Name'],
                    gold_answer=item['n']['Street']
                ))

        return questions

    def property_question9(self) -> list[str]:
        questions = []

        templates = [
            "At what height is the network socket [{entity}] located? | {gold_answer}",
            "How high is the network socket [{entity}] hanging? | {gold_answer}",
            "At what height is the network socket [{entity}] mounted? | {gold_answer}",
            "How high above the floor is the network socket [{entity}]? | {gold_answer}",
            "What is the mounting height of the network socket [{entity}]? | {gold_answer}",
            "At which height can I find the network socket [{entity}]? | {gold_answer}",
            "How high up is the network socket [{entity}] installed? | {gold_answer}",
            "What height is the network socket [{entity}] installed at? | {gold_answer}",
            "At what elevation is the network socket [{entity}] positioned? | {gold_answer}",
            "How far from the floor is the network socket [{entity}] mounted? | {gold_answer}",
            "Can you tell me the installation height of the network socket [{entity}]? | {gold_answer}",
            "At what wall height is the network socket [{entity}] fixed? | {gold_answer}",
            "What is the recorded height of the network socket [{entity}]? | {gold_answer}",
            "How high on the wall is the network socket [{entity}] located? | {gold_answer}",
        ]

        records = self.graph_db.execute("MATCH (n:NetworkSocket) RETURN n")

        for item in records:
            if "Height_in_cm" in item["n"]:
                questions.append(random.choice(templates).format(
                    entity=item['n']['Name'],
                    gold_answer=f"{item['n']['Height_in_cm']}{'' if self.gnn_training else ' cm'}"
                ))

        return questions

    def property_question10(self) -> list[str]:
        questions = []

        templates = [
            "What's the height of the door of room [{entity}]? | {gold_answer}",
            "How high is the door in room [{entity}]? | {gold_answer}",
            "In need to replace the door in room [{entity}]. How high does the new door need to be? | {gold_answer}",
        ]

        records = self.graph_db.execute("MATCH (n:Door) RETURN n")

        for item in records:
            questions.append(random.choice(templates).format(
                entity=item['n']['Room'],
                gold_answer=item['n']['Height_in_cm']
            ))

        return questions

    def property_question11(self) -> list[str]:
        questions = []

        templates = [
            "Which network sockets are still available in room [{entity}]? | {gold_answer}",
            "Are there any available network sockets ports in room [{entity}]? | {gold_answer}",
            "Which network sockets in room [{entity}] have free ports? | {gold_answer}",
            "Are there free network socket ports in room [{entity}]? | {gold_answer}",
            "Which network ports in room [{entity}] are still available? | {gold_answer}",
            "I need a free network socket port in room [{entity}]. Which ones have available front ports? | {gold_answer}",
            "Can you tell me which network sockets have free front ports in room [{entity}]? | {gold_answer}",
            "Is there a free network socket port available in room [{entity}]? | {gold_answer}",
            "Which network sockets in room [{entity}] can I use? | {gold_answer}",
        ]

        records = self.graph_db.execute("MATCH (n:NetworkSocket) WHERE n.Occupied_front_ports < n.Front_ports RETURN n")

        room_dict = {}

        for item in records:
            if "Room" in item["n"]:
                if item["n"]["Room"] in room_dict:
                    room_dict[item["n"]["Room"]].append(item["n"]["Name"])
                else:
                    room_dict[item["n"]["Room"]] = [item["n"]["Name"]]

        for key, value in room_dict.items():
            sockets = list(set(value))
            if len(sockets) > 0:
                questions.append(random.choice(templates).format(
                    entity=key,
                    gold_answer=';'.join(sockets)
                ))

        return questions

    def property_question12(self) -> list[str]:
        questions = []

        for device_type in ["PC", "Printer", "Phone", "Loudspeaker", "Telefax", "Camera"]:
            templates = [
                f"Which employee does the {device_type.lower()} [{{entity}}] belong to? | {{gold_answer}}",
                f"Tell me which employee the {device_type.lower()} [{{entity}}] is assigned to. | {{gold_answer}}",
                f"Which employee is responsible for the {device_type.lower()} [{{entity}}]? | {{gold_answer}}",
                f"Who does the {device_type.lower()} [{{entity}}] belong to? | {{gold_answer}}",
                f"Who is the {device_type.lower()} [{{entity}}] assigned to? | {{gold_answer}}",
                f"Who is the owner of the {device_type.lower()} [{{entity}}]? | {{gold_answer}}",
                f"Who uses the {device_type.lower()} [{{entity}}]? | {{gold_answer}}",
                f"To which employee is the {device_type.lower()} [{{entity}}] allocated? | {{gold_answer}}",
                f"Can you tell me who the {device_type.lower()} [{{entity}}] is assigned to? | {{gold_answer}}",
                f"Which person is the {device_type.lower()} [{{entity}}] registered to? | {{gold_answer}}",
                f"Who is listed as the user of the {device_type.lower()} [{{entity}}]? | {{gold_answer}}",
                f"Which staff member is the {device_type.lower()} [{{entity}}] associated with? | {{gold_answer}}",
                f"Who has been assigned the {device_type.lower()} [{{entity}}]? | {{gold_answer}}",
                f"Which employee has the {device_type.lower()} [{{entity}}] assigned to them? | {{gold_answer}}",
            ]

            records = self.graph_db.execute(f"MATCH (n:{device_type}) RETURN n")

            for item in records:
                questions.append(random.choice(templates).format(
                    entity=item["n"]["Name"],
                    gold_answer=item["n"]["Employee"]
                ))

        return questions

    def property_question13(self) -> list[str]:
        questions = []

        for device_type in ["PC", "Printer", "Phone", "Loudspeaker", "Telefax", "Camera"]:
            templates = [
                f"Where do I find the {device_type.lower()} [{{entity}}]? | {{gold_answer}}",
                f"In which room is the {device_type.lower()} [{{entity}}] located? | {{gold_answer}}",
                f"In which room do I find the {device_type.lower()} [{{entity}}]? | {{gold_answer}}",
                f"Where is the {device_type.lower()} [{{entity}}] located? | {{gold_answer}}",
                f"Where can I find the {device_type.lower()} [{{entity}}]? | {{gold_answer}}",
                f"Which room contains the {device_type.lower()} [{{entity}}]? | {{gold_answer}}",
                f"What room is the {device_type.lower()} [{{entity}}] in? | {{gold_answer}}",
                f"Where is the {device_type.lower()} [{{entity}}] situated? | {{gold_answer}}",
                f"Can you tell me where the {device_type.lower()} [{{entity}}] is located? | {{gold_answer}}",
                f"In what room can I find the {device_type.lower()} [{{entity}}]? | {{gold_answer}}",
                f"Which room houses the {device_type.lower()} [{{entity}}]? | {{gold_answer}}",
                f"I am looking for the {device_type.lower()} [{{entity}}]. Where is it? | {{gold_answer}}",
                f"Where exactly is the {device_type.lower()} [{{entity}}] placed? | {{gold_answer}}",
                f"In which room has the {device_type.lower()} [{{entity}}] been installed? | {{gold_answer}}",
            ]

            records = self.graph_db.execute(f"MATCH (n:{device_type}) RETURN n")

            for item in records:
                questions.append(random.choice(templates).format(
                    entity=item["n"]["Name"],
                    gold_answer=item["n"]["Room"]
                ))

        return questions

    def property_question14(self) -> list[str]:
        questions = []

        templates = [
            "What's the power consumption of the printer [{entity}]? | {gold_answer}",
            "How much power does printer [{entity}] use? | {gold_answer}",
            "How much electricity does printer [{entity}] use? | {gold_answer}",
            "What is the power consumption of the printer [{entity}]? | {gold_answer}",
            "How many watts does the printer [{entity}] consume? | {gold_answer}",
            "What is the energy consumption of the printer [{entity}]? | {gold_answer}",
            "How much wattage does the printer [{entity}] require? | {gold_answer}",
            "What is the recorded power usage of the printer [{entity}]? | {gold_answer}",
            "How energy-intensive is the printer [{entity}]? | {gold_answer}",
            "How much electrical power does the printer [{entity}] draw? | {gold_answer}",
            "What are the power requirements of the printer [{entity}]? | {gold_answer}",
            "How much energy does the printer [{entity}] consume? | {gold_answer}",
            "What is the wattage of the printer [{entity}]? | {gold_answer}",
            "Can you tell me the power consumption of the printer [{entity}]? | {gold_answer}",
        ]

        records = self.graph_db.execute("MATCH (n:Printer) RETURN n")

        for item in records:
            questions.append(random.choice(templates).format(
                entity=item["n"]["Name"],
                gold_answer=item["n"]["Power_consumption_in_W"]
            ))

        return questions

    def property_question15(self) -> list[str]:
        questions = []

        templates = [
            "How can I reach [{entity}]? | {gold_answer}",
            "What's the phone number of [{entity}]? | {gold_answer}",
            "I am looking for employee [{entity}]. Which number do I need to call? | {gold_answer}",
            "What is the phone number of [{entity}]? | {gold_answer}",
            "How do I contact [{entity}] by phone? | {gold_answer}",
            "What number can I call to reach [{entity}]? | {gold_answer}",
            "Can you give me the phone number of [{entity}]? | {gold_answer}",
            "Under which number can I reach [{entity}]? | {gold_answer}",
            "What is the contact number for [{entity}]? | {gold_answer}",
            "How do I get in touch with [{entity}] by phone? | {gold_answer}",
            "Which phone number is listed for [{entity}]? | {gold_answer}",
            "I need to call [{entity}]. What is their number? | {gold_answer}",
            "What telephone number is assigned to [{entity}]? | {gold_answer}",
            "Can you tell me how to reach [{entity}] by phone? | {gold_answer}",
        ]

        records = self.graph_db.execute("MATCH (n:Employee) RETURN n")

        for item in records:
            questions.append(random.choice(templates).format(
                entity=item["n"]["Name"],
                gold_answer=item["n"]["Phone_number"]
            ))

        return questions

    def property_question16(self) -> list[str]:
        questions = []

        templates = [
            "How much does the PC [{entity}] weigh? | {gold_answer}",
            "What's the weight of [{entity}]? | {gold_answer}",
            "I want to transport the PC [{entity}]. How much does it weigh? | {gold_answer}",
            "What is the weight of the PC [{entity}]? | {gold_answer}",
            "How heavy is the PC [{entity}]? | {gold_answer}",
            "What does the PC [{entity}] weigh? | {gold_answer}",
            "Can you tell me the weight of the PC [{entity}]? | {gold_answer}",
            "What is the recorded weight of the PC [{entity}]? | {gold_answer}",
            "How many kilograms does the PC [{entity}] weigh? | {gold_answer}",
            "What is the mass of the PC [{entity}]? | {gold_answer}",
            "I need to move the PC [{entity}]. What is its weight? | {gold_answer}",
            "How much does [{entity}] weigh? | {gold_answer}",
            "What weight is specified for the PC [{entity}]? | {gold_answer}",
            "How heavy is [{entity}]? | {gold_answer}",
        ]

        records = self.graph_db.execute("MATCH (n:PC) RETURN n")

        for item in records:
            questions.append(random.choice(templates).format(
                entity=item["n"]["Name"],
                gold_answer=item["n"]["Mass_in_kg"]
            ))

        return questions

    def property_question17(self) -> list[str]:
        questions = []

        templates = [
            "Which department does [{entity}] belong to? | {gold_answer}",
            "What's the organizational unit of employee [{entity}]? | {gold_answer}",
            "Which department does [{entity}] currently work in? | {gold_answer}",
            "What department is [{entity}] assigned to? | {gold_answer}",
            "Which team does [{entity}] belong to? | {gold_answer}",
            "What is the department of [{entity}]? | {gold_answer}",
            "In which department can I find [{entity}]? | {gold_answer}",
            "Which organizational unit is [{entity}] part of? | {gold_answer}",
            "What division does [{entity}] work in? | {gold_answer}",
            "Can you tell me which department [{entity}] is in? | {gold_answer}",
            "Which department is [{entity}] a member of? | {gold_answer}",
            "To which department does employee [{entity}] belong? | {gold_answer}",
            "Where in the organization does [{entity}] work? | {gold_answer}",
            "Which business unit is [{entity}] affiliated with? | {gold_answer}",
        ]

        records = self.graph_db.execute("MATCH (n:Employee) RETURN n")

        for item in records:
            questions.append(random.choice(templates).format(
                entity=item["n"]["Name"],
                gold_answer=item["n"]["Department"]
            ))

        return questions

    def property_question18(self) -> list[str]:
        questions = []

        templates = [
            "How many rear ports does the socket [{entity}] have? | {gold_answer}",
            "How many cables can I connect to the rear of network socket [{entity}] in total? | {gold_answer}",
            "I am interested in the total number of rear ports of network socket [{entity}]. | {gold_answer}",
            "What is the total number of rear ports on the network socket [{entity}]? | {gold_answer}",
            "How many ports are on the back of the network socket [{entity}]? | {gold_answer}",
            "How many rear connections does the network socket [{entity}] have? | {gold_answer}",
            "What is the rear port count of the network socket [{entity}]? | {gold_answer}",
            "How many back-side ports does the network socket [{entity}] offer? | {gold_answer}",
            "Can you tell me how many rear ports the network socket [{entity}] has? | {gold_answer}",
            "How many cables can be plugged into the back of network socket [{entity}]? | {gold_answer}",
            "What number of rear ports is specified for the network socket [{entity}]? | {gold_answer}",
            "How many rear-facing ports does the network socket [{entity}] provide? | {gold_answer}",
            "I need to know the number of rear ports on the network socket [{entity}]. | {gold_answer}",
            "What is the recorded number of rear ports for the network socket [{entity}]? | {gold_answer}",
        ]

        records = self.graph_db.execute("MATCH (n:NetworkSocket) RETURN n")

        for item in records:
            questions.append(random.choice(templates).format(
                entity=item["n"]["Name"],
                gold_answer=item["n"]["Rear_ports"]
            ))

        return questions

    def property_question19(self) -> list[str]:
        questions = []

        templates = [
            "Does the socket [{entity}] have unoccupied front ports? | {gold_answer}",
            "Can I connect more cables to the front of network socket [{entity}]? | {gold_answer}",
            "Are there any free front ports on socket [{entity}]? | {gold_answer}",
            "Are there available front ports on the network socket [{entity}]? | {gold_answer}",
            "Does the network socket [{entity}] have any free front ports? | {gold_answer}",
            "Is there a free front port available on the socket [{entity}]? | {gold_answer}",
            "Can I plug a cable into the front of network socket [{entity}]? | {gold_answer}",
            "Are any front ports on the socket [{entity}] currently unused? | {gold_answer}",
            "Does the socket [{entity}] still have open front ports? | {gold_answer}",
            "I need a free front port on socket [{entity}]. Are any available? | {gold_answer}",
            "Which front ports of the network socket [{entity}] are not in use? | {gold_answer}",
            "Can you tell me if there are free front ports on the network socket [{entity}]? | {gold_answer}",
        ]

        records = self.graph_db.execute("MATCH (n:NetworkSocket) RETURN n")

        for item in records:
            if item["n"]["Occupied_front_ports"] < item["n"]["Front_ports"]:
                answer = "Yes"
            else:
                answer = "No"

            questions.append(random.choice(templates).format(
                entity=item["n"]["Name"],
                gold_answer=answer
            ))

        return questions

    def property_question20(self) -> list[str]:
        questions = []

        templates = [
            "In which room is the switch connected to the outlet labeled [{entity}]? | {gold_answer}",
            "Where can I find the switch that the cable from socket [{entity}] leads to? | {gold_answer}",
            "Where is the switch that is connected to the network socket [{entity}]? | {gold_answer}",
            "In which room is the switch linked to socket [{entity}] located? | {gold_answer}",
            "Where does the cable from network socket [{entity}] lead to? | {gold_answer}",
            "Which room contains the switch that socket [{entity}] is connected to? | {gold_answer}",
            "Where is the switch that network socket [{entity}] is patched to? | {gold_answer}",
            "Can you tell me where the switch connected to socket [{entity}] is located? | {gold_answer}",
            "Where is the network switch that the outlet [{entity}] is connected to? | {gold_answer}",
            "Which room houses the switch that is linked to socket [{entity}]? | {gold_answer}",
            "I am tracing the cable from socket [{entity}]. Where does it lead to? | {gold_answer}",
            "What is the location of the switch connected to network socket [{entity}]? | {gold_answer}",
            "Where is the switch that receives the connection from socket [{entity}]? | {gold_answer}",
        ]

        records = self.graph_db.execute("MATCH (n:NetworkSocket)-[*1..3]-(m:Switch) RETURN n, m")

        for item in records:
            questions.append(random.choice(templates).format(
                entity=item["n"]["Name"],
                gold_answer=item["m"]["Room"]
            ))

        return questions

    def property_question21(self) -> list[str]:
        questions = []

        templates = [
            "Which socket is the PC of [{entity}] connected to? | {gold_answer}",
            "Which socket does the connection from [{entity}]'s PC go through? | {gold_answer}",
            "Which network socket is [{entity}]'s PC connected to the network through? | {gold_answer}",
            "Which network socket is the PC of [{entity}] plugged into? | {gold_answer}",
            "To which network socket is [{entity}]'s PC connected? | {gold_answer}",
            "Which outlet is [{entity}]'s PC connected to? | {gold_answer}",
            "Through which network socket does [{entity}]'s PC access the network? | {gold_answer}",
            "Which network port is used by [{entity}]'s PC? | {gold_answer}",
            "Can you tell me which socket [{entity}]'s PC is connected to? | {gold_answer}",
            "What network socket does the PC of [{entity}] use? | {gold_answer}",
            "Which socket provides the network connection for [{entity}]'s PC? | {gold_answer}",
            "I need to find the network socket of [{entity}]'s PC. Which one is it? | {gold_answer}",
            "Which network outlet is assigned to the PC of [{entity}]? | {gold_answer}",
            "What is the network socket that [{entity}]'s PC is patched into? | {gold_answer}",
        ]

        records = self.graph_db.execute("MATCH (n:PC)-[r]-(m:NetworkSocket) RETURN n, m")

        employees = {}

        for item in records:
            if not item["n"]["Employee"] in employees:
                employees[item["n"]["Employee"]] = [item["m"]["Name"]]
            else:
                employees[item["n"]["Employee"]].append(item["m"]["Name"])

        for key, value in employees.items():
            questions.append(random.choice(templates).format(
                entity=key,
                gold_answer=";".join(value)
            ))

        return questions

    def connectivity_question1(self) -> list[str]:
        questions = []

        templates = [
            "Which switch does the connection from network socket [{entity}] lead to? | {gold_answer}",
            "Which switch is the network socket [{entity}] connected to? | {gold_answer}",
            "Which switch can I access via the socket [{entity}]? | {gold_answer}",
            "To which switch is the network socket [{entity}] patched? | {gold_answer}",
            "Which switch is linked to the network socket [{entity}]? | {gold_answer}",
            "Which network switch does socket [{entity}] connect to? | {gold_answer}",
            "What switch is the network socket [{entity}] wired to? | {gold_answer}",
            "Can you tell me which switch the network socket [{entity}] is connected to? | {gold_answer}",
            "Which switch receives the connection from network socket [{entity}]? | {gold_answer}",
            "Through which switch does the network socket [{entity}] operate? | {gold_answer}",
            "Which switch is on the other end of the cable from network socket [{entity}]? | {gold_answer}",
            "I need to find the switch for network socket [{entity}]. Which one is it? | {gold_answer}",
            "What is the switch that network socket [{entity}] is connected to? | {gold_answer}",
            "Which switch handles the connection of network socket [{entity}]? | {gold_answer}",
        ]

        if self.gnn_training:
            templates.append("Is the network socket [{entity}] connected all the way to the switch? | {gold_answer}")

        records = self.graph_db.execute("MATCH (n:NetworkSocket) RETURN n")

        for item in records:
            switches = self.graph_db.execute(f"MATCH (n:NetworkSocket {{identifier:'{item['n']['identifier']}'}})-[*1..2]-(m:Switch) RETURN m")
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
            "Which network socket is the printer [{entity}] connected to? | {gold_answer}",
            "Which socket does the connection from the printer [{entity}] go through? | {gold_answer}",
            "Which network socket does the cable from printer [{entity}] connect to? | {gold_answer}",
            "To which network socket is the printer [{entity}] connected? | {gold_answer}",
            "Which network outlet is the printer [{entity}] plugged into? | {gold_answer}",
            "Through which network socket does the printer [{entity}] access the network? | {gold_answer}",
            "Which socket is used by the printer [{entity}] for its network connection? | {gold_answer}",
            "Can you tell me which network socket the printer [{entity}] is connected to? | {gold_answer}",
            "What network socket does the printer [{entity}] use? | {gold_answer}",
            "Which network port is the printer [{entity}] patched into? | {gold_answer}",
            "Which socket provides the network connection for the printer [{entity}]? | {gold_answer}",
            "I need to find the network socket of the printer [{entity}]. Which one is it? | {gold_answer}",
            "Which network socket is assigned to the printer [{entity}]? | {gold_answer}",
            "What is the network socket that the printer [{entity}] is wired to? | {gold_answer}",
        ]

        records = self.graph_db.execute("MATCH (n:Printer) RETURN n")

        for item in records:
            query = f"MATCH (n {{identifier: '{item['n']['identifier']}'}})-[r]->(m:NetworkSocket) RETURN m"

            sockets = self.graph_db.execute(query)
            sockets = list(set([dose["m"]["Name"] for dose in sockets]))

            if len(sockets) > 0:
                questions.append(random.choice(templates).format(
                    entity=item['n']['Name'],
                    gold_answer=';'.join(sockets)
                ))

        return questions

    def connectivity_question3(self) -> list[str]:
        questions = []

        templates = [
            "Which phones are connected to the switch [{entity}]? | {gold_answer}",
            "Are any phones connected to the switch [{entity}]? | {gold_answer}",
            "Which phones can I reach from the switch [{entity}]? | {gold_answer}",
            "What phones are linked to the switch [{entity}]? | {gold_answer}",
            "Which phones are patched into the switch [{entity}]? | {gold_answer}",
            "Which phones does the switch [{entity}] serve? | {gold_answer}",
            "Can you tell me which phones are connected to the switch [{entity}]? | {gold_answer}",
            "How many and which phones are connected to the switch [{entity}]? | {gold_answer}",
            "Which phones are wired to the switch [{entity}]? | {gold_answer}",
            "What phones are accessible through the switch [{entity}]? | {gold_answer}",
            "Which phones does the switch [{entity}] have connected to it? | {gold_answer}",
            "I need to know which phones are connected to the switch [{entity}]. | {gold_answer}",
            "Which phones are part of the network via switch [{entity}]? | {gold_answer}",
            "Through which phones can the switch [{entity}] be reached? | {gold_answer}",
        ]

        records = self.graph_db.execute("MATCH (n:Switch)-[*1..3]-(m:Phone) RETURN n")

        records = list(set([item["n"]["Name"] for item in records]))

        for item in records:
            query = f"MATCH (n:Switch {{Name: '{item}'}})-[*1..3]-(m:Phone) RETURN n, m"

            phones = self.graph_db.execute(query)
            phones = list(set([Phone["m"]["Name"] for Phone in phones]))

            if len(phones) > 0:
                questions.append(random.choice(templates).format(
                    entity=item,
                    gold_answer=';'.join(phones)
                ))

        return questions

    def connectivity_question4(self) -> list[str]:
        questions = []

        templates = [
            "Which patch panel does the connection from socket [{entity}] go through? | {gold_answer}",
            "Which patch panel is the network socket [{entity}] connected to? | {gold_answer}",
            "Which patch panel does network socket [{entity}] connect to? | {gold_answer}",
            "To which patch panel is the network socket [{entity}] patched? | {gold_answer}",
            "Which patch panel is linked to the network socket [{entity}]? | {gold_answer}",
            "What patch panel does the cable from socket [{entity}] lead to? | {gold_answer}",
            "Can you tell me which patch panel the network socket [{entity}] is connected to? | {gold_answer}",
            "Which patch panel receives the connection from network socket [{entity}]? | {gold_answer}",
            "Through which patch panel does the network socket [{entity}] operate? | {gold_answer}",
            "Which patch panel is on the other end of the cable from socket [{entity}]? | {gold_answer}",
            "What is the patch panel that network socket [{entity}] is wired to? | {gold_answer}",
            "I need to find the patch panel for network socket [{entity}]. Which one is it? | {gold_answer}",
            "Which patch panel handles the connection of network socket [{entity}]? | {gold_answer}",
        ]

        records = self.graph_db.execute("MATCH (n:NetworkSocket)-[r]-(m:PatchPanel) RETURN n, m")
        for item in records:
            questions.append(random.choice(templates).format(
                entity=item['n']['Name'],
                gold_answer=item['m']['Name']
            ))

        return questions

    def connectivity_question5(self) -> list[str]:
        questions = []

        templates = [
            "Which switch is the PC [{entity}] connected to? | {gold_answer}",
            "Which switch does the connection from PC [{entity}] go through? | {gold_answer}",
            "Which switch does the Ethernet cable from PC [{entity}] connect to? | {gold_answer}",
            "To which switch is the PC [{entity}] connected? | {gold_answer}",
            "Which switch is the PC [{entity}] patched into? | {gold_answer}",
            "Which network switch does the PC [{entity}] use? | {gold_answer}",
            "What switch is the PC [{entity}] wired to? | {gold_answer}",
            "Can you tell me which switch the PC [{entity}] is connected to? | {gold_answer}",
            "Which switch receives the connection from the PC [{entity}]? | {gold_answer}",
            "Through which switch does the PC [{entity}] access the network? | {gold_answer}",
            "Which switch is on the other end of the cable from PC [{entity}]? | {gold_answer}",
            "I need to find the switch for the PC [{entity}]. Which one is it? | {gold_answer}",
            "What is the switch that the PC [{entity}] is connected to? | {gold_answer}",
            "Which switch handles the network connection of the PC [{entity}]? | {gold_answer}",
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
            "Which devices are affected by an outage of patch panel [{entity}]? | {gold_answer}",
            "Which devices lose their connection if the patch panel [{entity}] fails? | {gold_answer}",
            "Which devices are connected to the network via the [{entity}] patch panel? | {gold_answer}",
            "Which devices depend on the patch panel [{entity}] for their network connection? | {gold_answer}",
            "What devices are patched through the patch panel [{entity}]? | {gold_answer}",
            "Which devices would go offline if the patch panel [{entity}] stopped working? | {gold_answer}",
            "Which devices are linked to the network through patch panel [{entity}]? | {gold_answer}",
            "Can you tell me which devices are connected via the patch panel [{entity}]? | {gold_answer}",
            "Which devices use the patch panel [{entity}] for their network connectivity? | {gold_answer}",
            "Which devices would be affected if I disconnect the patch panel [{entity}]? | {gold_answer}",
            "I need to know which devices run through the patch panel [{entity}]. | {gold_answer}",
            "Which devices are routed through the patch panel [{entity}]? | {gold_answer}",
        ]

        records = self.graph_db.execute("MATCH (n:PatchPanel) RETURN n")
        records = list(set([item["n"]["Name"] for item in records]))

        for item in records:
            devices = self.graph_db.execute(
                f"MATCH (n:PatchPanel {{Name: '{item}'}})-[*1..3]-(m:PC|Printer|Phone|Loudspeaker|Telefax) RETURN m")

            if self.gnn_training:
                devices = list(set([device['m']['Name'] for device in devices]))
            else:
                devices = list(set([f"{device['m']['Component_type']} {device['m']['Name']}" for device in devices]))

            if len(devices) > 0:
                questions.append(random.choice(templates).format(
                    entity=item,
                    gold_answer=';'.join(devices)
                ))

        return questions

    def connectivity_question7(self) -> list[str]:
        questions = []

        templates = [
            "Which devices are affected by the failure of switch [{entity}]? | {gold_answer}",
            "Which devices lose their connection if the switch [{entity}] fails? | {gold_answer}",
            "Which devices are connected to the network via the switch [{entity}]? | {gold_answer}",
            "Which devices depend on the switch [{entity}] for their network connection? | {gold_answer}",
            "What devices are connected through the switch [{entity}]? | {gold_answer}",
            "Which devices would go offline if the switch [{entity}] stopped working? | {gold_answer}",
            "Which devices are linked to the network through switch [{entity}]? | {gold_answer}",
            "Can you tell me which devices are connected via the switch [{entity}]? | {gold_answer}",
            "Which devices use the switch [{entity}] for their network connectivity? | {gold_answer}",
            "Which devices would be affected if I disconnect the switch [{entity}]? | {gold_answer}",
            "I need to know which devices run through the switch [{entity}]. | {gold_answer}",
            "Which devices are routed through the switch [{entity}]? | {gold_answer}",
        ]

        records = self.graph_db.execute("MATCH (n:Switch) RETURN n")
        records = list(set([item["n"]["Name"] for item in records]))

        for item in records:
            devices = self.graph_db.execute(
                f"MATCH (n:Switch {{Name: '{item}'}})-[*1..3]-(m:PC|Printer|Phone|Loudspeaker|Telefax) RETURN m")

            if self.gnn_training:
                devices = list(set([device['m']['Name'] for device in devices]))
            else:
                devices = list(set([f"{device['m']['Component_type']} {device['m']['Name']}" for device in devices]))

            if len(devices) > 0:
                questions.append(random.choice(templates).format(
                    entity=item,
                    gold_answer=';'.join(devices)
                ))

        return questions

    def connectivity_question8(self) -> list[str]:
        questions = []

        templates = [
            "Which devices lose their connection when the network socket [{entity}] is disconnected? | {gold_answer}",
            "Which devices are affected by an outage of the network socket [{entity}]? | {gold_answer}",
            "Which devices lose their connection if the [{entity}] socket fails? | {gold_answer}",
            "Which devices are connected to the network via the network socket [{entity}]? | {gold_answer}",
            "Which devices depend on the network socket [{entity}] for their network connection? | {gold_answer}",
            "What devices are connected through the network socket [{entity}]? | {gold_answer}",
            "Which devices would go offline if the network socket [{entity}] stopped working? | {gold_answer}",
            "Which devices are linked to the network through socket [{entity}]? | {gold_answer}",
            "Can you tell me which devices are connected via the network socket [{entity}]? | {gold_answer}",
            "Which devices use the network socket [{entity}] for their network connectivity? | {gold_answer}",
            "Which devices would be affected if I unplug the network socket [{entity}]? | {gold_answer}",
            "I need to know which devices run through the network socket [{entity}]. | {gold_answer}",
            "Which devices are routed through the network socket [{entity}]? | {gold_answer}",
        ]

        records = self.graph_db.execute("MATCH (n:NetworkSocket) RETURN n")
        records = list(set([item["n"]["Name"] for item in records]))

        for item in records:
            devices = self.graph_db.execute(
                f"MATCH (n:NetworkSocket {{Name: '{item}'}})-[r]-(m:PC|Printer|Phone|Loudspeaker|Telefax|Camera) RETURN m")

            if self.gnn_training:
                devices = list(set([device['m']['Name'] for device in devices]))
            else:
                devices = list(set([f"{device['m']['Component_type']} {device['m']['Name']}" for device in devices]))

            if len(devices) > 0:
                questions.append(random.choice(templates).format(
                    entity=item,
                    gold_answer=';'.join(devices)
                ))

        return questions

    def connectivity_question9(self) -> list[str]:
        questions = []

        templates = [
            "Which patch panels would be affected by a faulty switch [{entity}]? | {gold_answer}",
            "Which patch panels are connected to the switch [{entity}]? | {gold_answer}",
            "Which patch panels lose their connection if the switch [{entity}] fails? | {gold_answer}",
            "Which patch panels depend on the switch [{entity}]? | {gold_answer}",
            "What patch panels are linked to the switch [{entity}]? | {gold_answer}",
            "Which patch panels would go offline if the switch [{entity}] stopped working? | {gold_answer}",
            "Can you tell me which patch panels are connected to the switch [{entity}]? | {gold_answer}",
            "Which patch panels are patched into the switch [{entity}]? | {gold_answer}",
            "What patch panels would be affected if the switch [{entity}] fails? | {gold_answer}",
            "Which patch panels are routed through the switch [{entity}]? | {gold_answer}",
            "Which patch panels use the switch [{entity}] for their network connectivity? | {gold_answer}",
            "I need to know which patch panels are connected to the switch [{entity}]. | {gold_answer}",
            "Which patch panels are on the other end of the switch [{entity}]? | {gold_answer}",
            "Which patch panels would lose network access if the switch [{entity}] were disconnected? | {gold_answer}",
        ]

        records = self.graph_db.execute("MATCH (n:Switch) RETURN n")
        records = list(set([item["n"]["Name"] for item in records]))

        for item in records:
            patch_panels = self.graph_db.execute(f"MATCH (n:Switch {{Name: '{item}'}})-[*1..3]-(m:PatchPanel) RETURN m")
            patch_panels = list(set([patch_panel["m"]["Name"] for patch_panel in patch_panels]))

            if len(patch_panels) > 0:
                questions.append(random.choice(templates).format(
                    entity=item,
                    gold_answer=';'.join(patch_panels)
                ))

        return questions

    def connectivity_question10(self) -> list[str]:
        questions = []

        templates = [
            "Which PCs are connected to each other via the patch panel [{entity}]? | {gold_answer}",
            "Which PCs are connected to the patch panel [{entity}]? | {gold_answer}",
            "Which PCs would be affected by a failure of patch panel [{entity}]? | {gold_answer}",
            "Which PCs are routed through the patch panel [{entity}]? | {gold_answer}",
            "What PCs are linked to the patch panel [{entity}]? | {gold_answer}",
            "Which PCs depend on the patch panel [{entity}] for their network connection? | {gold_answer}",
            "Which PCs would lose their connection if the patch panel [{entity}] fails? | {gold_answer}",
            "Can you tell me which PCs are connected via the patch panel [{entity}]? | {gold_answer}",
            "Which PCs are patched through the patch panel [{entity}]? | {gold_answer}",
            "What computers are connected to the patch panel [{entity}]? | {gold_answer}",
            "Which PCs would go offline if the patch panel [{entity}] stopped working? | {gold_answer}",
            "I need to know which PCs are connected to the patch panel [{entity}]. | {gold_answer}",
            "Which PCs use the patch panel [{entity}] for their network connectivity? | {gold_answer}",
            "Which PCs would be affected if I disconnect the patch panel [{entity}]? | {gold_answer}",
        ]

        records = self.graph_db.execute("MATCH (n:PatchPanel) RETURN n")
        records = list(set([item["n"]["Name"] for item in records]))

        for item in records:
            pcs = self.graph_db.execute(f"MATCH (n:PC)-[*1..3]-(m:PatchPanel {{Name: '{item}'}}) RETURN n")
            if self.gnn_training:
                pcs = list(set([pc["n"]["Name"] for pc in pcs]))
            else:
                pcs = list(set([f'PC {pc["n"]["Name"]}' for pc in pcs]))

            if len(pcs) > 1:
                questions.append(random.choice(templates).format(
                    entity=item,
                    gold_answer=';'.join(pcs)
                ))

        return questions

    def connectivity_question11(self) -> list[str]:
        questions = []

        templates = [
            "What redundant paths exist between switches [{entity1}] and {entity2}? | {gold_answer}",
            "How are the switches [{entity1}] and {entity2} connected to each other? | {gold_answer}",
            "Which connection do I use to go from switch [{entity1}] to switch {entity2}? | {gold_answer}",
            "How is switch [{entity1}] linked to switch {entity2}? | {gold_answer}",
            "What is the connection between switch [{entity1}] and switch {entity2}? | {gold_answer}",
            "Which paths connect switch [{entity1}] to switch {entity2}? | {gold_answer}",
            "How do switch [{entity1}] and switch {entity2} communicate with each other? | {gold_answer}",
            "Which links exist between switch [{entity1}] and switch {entity2}? | {gold_answer}",
            "Can you tell me how switch [{entity1}] and switch {entity2} are connected? | {gold_answer}",
            "What network paths are available between switch [{entity1}] and switch {entity2}? | {gold_answer}",
            "Through which connections are switch [{entity1}] and switch {entity2} linked? | {gold_answer}",
            "I need to know how switch [{entity1}] connects to switch {entity2}. | {gold_answer}",
            "Which uplinks connect switch [{entity1}] to switch {entity2}? | {gold_answer}",
            "What is the network path from switch [{entity1}] to switch {entity2}? | {gold_answer}",
        ]

        if self.gnn_training:
            records = self.graph_db.execute("MATCH (n:Switch)-[*1..4]-(m:Switch) RETURN n, m")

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
                path = " -> ".join([f"{pathNode['Component_type']} {pathNode['Name']}" for pathNode in item["pathNodes"]])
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
            "Which devices communicate via the patch panel [{entity}]? | {gold_answer}",
            "Which devices are connected to the patch panel [{entity}]? | {gold_answer}",
            "Which devices lose their connection if the patch panel [{entity}] fails? | {gold_answer}",
            "Which devices are routed through the patch panel [{entity}]? | {gold_answer}",
            "What devices are linked to the patch panel [{entity}]? | {gold_answer}",
            "Which devices depend on the patch panel [{entity}] for their network connection? | {gold_answer}",
            "Which devices would go offline if the patch panel [{entity}] stopped working? | {gold_answer}",
            "Can you tell me which devices are connected to the patch panel [{entity}]? | {gold_answer}",
            "Which devices are patched through the patch panel [{entity}]? | {gold_answer}",
            "Which devices use the patch panel [{entity}] for their network connectivity? | {gold_answer}",
            "Which devices would be affected if the patch panel [{entity}] were disconnected? | {gold_answer}",
            "I need to know which devices are connected to the patch panel [{entity}]. | {gold_answer}",
            "Which devices have their network connection running through the patch panel [{entity}]? | {gold_answer}",
        ]

        records = self.graph_db.execute("MATCH (n:PatchPanel) RETURN n")
        records = list(set([item["n"]["Name"] for item in records]))

        for item in records:
            devices = self.graph_db.execute(
                f"MATCH (n:PC|Printer|Phone|Camera|Loudspeaker|Telefax)-[*1..3]-(m:PatchPanel {{Name: '{item}'}}) RETURN n")

            if self.gnn_training:
                devices = list(set([device['n']['Name'] for device in devices]))
            else:
                devices = list(set([f"{device['n']['Component_type']} {device['n']['Name']}" for device in devices]))

            if len(devices) > 1:
                questions.append(random.choice(templates).format(
                    entity=item,
                    gold_answer=';'.join(devices)
                ))

        return questions

    def connectivity_question13(self) -> list[str]:
        questions = []

        templates = [
            "What connection links PC [{entity1}] to PC {entity2}? | {gold_answer}",
            "Tell me the signal path from PC [{entity1}] to PC {entity2}. | {gold_answer}",
            "Is there a signal path from PC [{entity1}] to PC {entity2}? | {gold_answer}",
            "How are PC [{entity1}] and PC {entity2} connected to each other? | {gold_answer}",
            "Which network path connects PC [{entity1}] to PC {entity2}? | {gold_answer}",
            "What is the connection between PC [{entity1}] and PC {entity2}? | {gold_answer}",
            "Through which components does the connection from PC [{entity1}] to PC {entity2} run? | {gold_answer}",
            "How does the signal travel from PC [{entity1}] to PC {entity2}? | {gold_answer}",
            "Can you tell me how PC [{entity1}] and PC {entity2} are connected? | {gold_answer}",
            "Which route does the network traffic take from PC [{entity1}] to PC {entity2}? | {gold_answer}",
            "What network components lie between PC [{entity1}] and PC {entity2}? | {gold_answer}",
            "I need to trace the connection from PC [{entity1}] to PC {entity2}. What is the path? | {gold_answer}",
            "Which links are involved in the connection between PC [{entity1}] and PC {entity2}? | {gold_answer}",
            "What is the network path from PC [{entity1}] to PC {entity2}? | {gold_answer}",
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
                path = " -> ".join([f"{pathNode['Component_type']} {pathNode['Name']}" for pathNode in item["pathNodes"]])
                pc1 = item["pathNodes"][0]["Name"]
                pc2 = item["pathNodes"][-1]["Name"]

                questions.append(random.choice(templates).format(entity1=pc1, entity2=pc2, gold_answer=path))

        return questions

    def connectivity_question14(self) -> list[str]:
        questions = []

        templates = [
            "Which cameras is the PC [{entity}] connected to? | {gold_answer}",
            "Which cameras can I reach from PC [{entity}]? | {gold_answer}",
            "Does the PC [{entity}] have connections to any cameras? | {gold_answer}",
            "What cameras are linked to the PC [{entity}]? | {gold_answer}",
            "Which cameras are accessible from the PC [{entity}]? | {gold_answer}",
            "To which cameras is the PC [{entity}] connected? | {gold_answer}",
            "Can you tell me which cameras the PC [{entity}] is connected to? | {gold_answer}",
            "Which cameras does the PC [{entity}] have access to? | {gold_answer}",
            "Are any cameras connected to the PC [{entity}]? | {gold_answer}",
            "What cameras can be accessed through the PC [{entity}]? | {gold_answer}",
            "I need to know which cameras are connected to the PC [{entity}]. | {gold_answer}",
            "Which cameras communicate with the PC [{entity}]? | {gold_answer}",
            "How many and which cameras are connected to the PC [{entity}]? | {gold_answer}",
        ]

        records = self.graph_db.execute("MATCH (n:PC)-[*1..4]-(m:Camera) RETURN n, m")

        records = list(set([item["n"]["Name"] for item in records]))

        for item in records:
            query = f"MATCH (n:PC {{Name: '{item}'}})-[*1..3]-(m:Camera) RETURN n, m"

            cameras = self.graph_db.execute(query)

            if self.gnn_training:
                cameras = list(set([camera["m"]["Name"] for camera in cameras]))
            else:
                cameras = list(set([f'Camera {camera["m"]["Name"]}' for camera in cameras]))

            if len(cameras) > 0:
                questions.append(random.choice(templates).format(
                    entity=item,
                    gold_answer=';'.join(cameras)
                ))

        return questions

    def connectivity_question15(self) -> list[str]:
        questions = []

        templates = [
            "Which phones is the PC [{entity}] connected to? | {gold_answer}",
            "Which phones can I reach from PC [{entity}]? | {gold_answer}",
            "Does the PC [{entity}] have connections to any phones? | {gold_answer}",
            "What phones are linked to the PC [{entity}]? | {gold_answer}",
            "Which phones are accessible from the PC [{entity}]? | {gold_answer}",
            "To which phones is the PC [{entity}] connected? | {gold_answer}",
            "Can you tell me which phones the PC [{entity}] is connected to? | {gold_answer}",
            "Which phones does the PC [{entity}] have access to? | {gold_answer}",
            "Are any phones connected to the PC [{entity}]? | {gold_answer}",
            "What phones can be accessed through the PC [{entity}]? | {gold_answer}",
            "I need to know which phones are connected to the PC [{entity}]. | {gold_answer}",
            "Which phones communicate with the PC [{entity}]? | {gold_answer}",
            "How many and which phones are connected to the PC [{entity}]? | {gold_answer}",
        ]

        records = self.graph_db.execute("MATCH (n:PC)-[*1..4]-(m:Phone) RETURN n, m")

        records = list(set([item["n"]["Name"] for item in records]))

        for item in records:
            query = f"MATCH (n:PC {{Name: '{item}'}})-[*1..3]-(m:Phone) RETURN n, m"

            phones = self.graph_db.execute(query)
            if self.gnn_training:
                phones = list(set([phone["m"]["Name"] for phone in phones]))
            else:
                phones = list(set([f'Phone {phone["m"]["Name"]}' for phone in phones]))

            if len(phones) > 0:
                questions.append(random.choice(templates).format(
                    entity=item,
                    gold_answer=';'.join(phones)
                ))

        return questions

    def connectivity_question16(self) -> list[str]:
        questions = []

        templates = [
            "Which PCs are connected to the switch [{entity}]? | {gold_answer}",
            "Are any PCs connected to the switch [{entity}]? | {gold_answer}",
            "Which PCs can I reach from the switch [{entity}]? | {gold_answer}",
            "What PCs are linked to the switch [{entity}]? | {gold_answer}",
            "Which PCs are accessible from the switch [{entity}]? | {gold_answer}",
            "To which PCs is the switch [{entity}] connected? | {gold_answer}",
            "Can you tell me which PCs are connected to the switch [{entity}]? | {gold_answer}",
            "Which PCs does the switch [{entity}] have access to? | {gold_answer}",
            "What computers are connected to the switch [{entity}]? | {gold_answer}",
            "Which PCs are patched into the switch [{entity}]? | {gold_answer}",
            "I need to know which PCs are connected to the switch [{entity}]. | {gold_answer}",
            "Which PCs communicate via the switch [{entity}]? | {gold_answer}",
            "How many and which PCs are connected to the switch [{entity}]? | {gold_answer}",
        ]

        records = self.graph_db.execute("MATCH (n:Switch)-[*1..3]-(m:PC) RETURN n")

        records = list(set([item["n"]["Name"] for item in records]))

        for item in records:
            query = f"MATCH (n:Switch {{Name: '{item}'}})-[*1..3]-(m:PC) RETURN n, m"

            phones = self.graph_db.execute(query)
            phones = list(set([Phone["m"]["Name"] for Phone in phones]))

            if len(phones) > 0:
                questions.append(random.choice(templates).format(
                    entity=item,
                    gold_answer=';'.join(phones)
                ))

        return questions

    def connectivity_question17(self) -> list[str]:
        questions = []

        templates = [
            "What connection links PC [{entity1}] to printer {entity2}? | {gold_answer}",
            "Tell me the signal path from PC [{entity1}] to printer {entity2}. | {gold_answer}",
            "Is there a signal path from PC [{entity1}] to printer {entity2}? | {gold_answer}",
            "How are PC [{entity1}] and printer {entity2} connected to each other? | {gold_answer}",
            "Which network path connects PC [{entity1}] to printer {entity2}? | {gold_answer}",
            "What is the connection between PC [{entity1}] and printer {entity2}? | {gold_answer}",
            "Through which components does the connection from PC [{entity1}] to printer {entity2} run? | {gold_answer}",
            "How does the signal travel from PC [{entity1}] to printer {entity2}? | {gold_answer}",
            "Can you tell me how PC [{entity1}] and printer {entity2} are connected? | {gold_answer}",
            "Which route does the network traffic take from PC [{entity1}] to printer {entity2}? | {gold_answer}",
            "What network components lie between PC [{entity1}] and printer {entity2}? | {gold_answer}",
            "I need to trace the connection from PC [{entity1}] to printer {entity2}. What is the path? | {gold_answer}",
            "Which links are involved in the connection between PC [{entity1}] and printer {entity2}? | {gold_answer}",
            "What is the network path from PC [{entity1}] to printer {entity2}? | {gold_answer}",
        ]

        if self.gnn_training:
            records = self.graph_db.execute("MATCH (n:PC)-[*1..4]-(m:Printer) RETURN n, m")

            for item in records:
                pc1 = item["n"]["Name"]
                pc2 = item["m"]["Name"]

                if pc1 != pc2:
                    questions.append(random.choice(templates).format(entity1=pc1, entity2=pc2, gold_answer=pc2,))
        else:
            records = self.graph_db.execute("MATCH p=shortestPath((n:PC)-[*1..4]-(m:Printer)) WHERE n.Name <> m.Name RETURN [n in nodes(p)] AS pathNodes")

            for item in records:
                path = " -> ".join([f"{pathNode['Component_type']} {pathNode['Name']}" for pathNode in item["pathNodes"]])
                pc1 = item["pathNodes"][0]["Name"]
                pc2 = item["pathNodes"][-1]["Name"]

                questions.append(random.choice(templates).format(entity1=pc1, entity2=pc2, gold_answer=path))

        return questions

    def connectivity_question18(self) -> list[str]:
        questions = []

        templates = [
            "Which servers are reachable from PC [{entity}]? | {gold_answer}",
            "Which servers can I connect to from PC [{entity}]? | {gold_answer}",
            "I need to know the servers PC [{entity}] can connect to. | {gold_answer}",
            "What servers does the PC [{entity}] have access to? | {gold_answer}",
            "Which servers are accessible from PC [{entity}]? | {gold_answer}",
            "To which servers is the PC [{entity}] connected? | {gold_answer}",
            "Can you tell me which servers PC [{entity}] can reach? | {gold_answer}",
            "Which servers are linked to the PC [{entity}]? | {gold_answer}",
            "What servers can be accessed through the PC [{entity}]? | {gold_answer}",
            "Which servers communicate with the PC [{entity}]? | {gold_answer}",
            "Are any servers connected to the PC [{entity}]? | {gold_answer}",
            "Which servers are associated with the PC [{entity}]? | {gold_answer}",
            "How many and which servers can the PC [{entity}] reach? | {gold_answer}",
            "Which servers does PC [{entity}] have a network connection to? | {gold_answer}",
        ]

        records = self.graph_db.execute("MATCH (n:PC)-[*1..4]-(m:Server) RETURN n, m")

        pcs = {}

        for item in records:
            if item["n"]["Name"] not in pcs:
                pcs[item["n"]["Name"]] = [item["m"]["Name"]]
            else:
                pcs[item["n"]["Name"]].append(item["m"]["Name"])

        for pc, servers in pcs.items():
            if self.gnn_training:
                answer_str = ";".join(servers)
            else:
                answer_str = ";".join(f"Server {x}" for x in servers)

            questions.append(random.choice(templates).format(
                entity=pc,
                gold_answer=answer_str
            ))

        return questions

    def connectivity_question19(self) -> list[str]:
        questions = []

        templates = [
            "Which PCs have a connection to server [{entity}]? | {gold_answer}",
            "Which PCs can connect to server [{entity}]? | {gold_answer}",
            "I need to know the PCs that have a connection to server [{entity}]. | {gold_answer}",
            "Which PCs are connected to the server [{entity}]? | {gold_answer}",
            "What PCs have access to the server [{entity}]? | {gold_answer}",
            "Which PCs can reach the server [{entity}]? | {gold_answer}",
            "Can you tell me which PCs are linked to the server [{entity}]? | {gold_answer}",
            "Which PCs have a network connection to the server [{entity}]? | {gold_answer}",
            "What computers can connect to the server [{entity}]? | {gold_answer}",
            "Which PCs are able to communicate with the server [{entity}]? | {gold_answer}",
            "Are any PCs connected to the server [{entity}]? | {gold_answer}",
            "Which PCs have access to server [{entity}]? | {gold_answer}",
            "How many and which PCs can connect to the server [{entity}]? | {gold_answer}",
            "Which PCs does the server [{entity}] have connections to? | {gold_answer}",
        ]

        records = self.graph_db.execute("MATCH (n:Server)-[*1..4]-(m:PC) RETURN n, m")

        servers = {}

        for item in records:
            if item["n"]["Name"] not in servers:
                servers[item["n"]["Name"]] = [item["m"]["Name"]]
            else:
                servers[item["n"]["Name"]].append(item["m"]["Name"])

        for server, pcs in servers.items():
            if self.gnn_training:
                answer_str = ";".join(pcs)
            else:
                answer_str = ";".join(f"PC {x}" for x in pcs)

            questions.append(random.choice(templates).format(
                entity=server,
                gold_answer=answer_str
            ))

        return questions

    def connectivity_question20(self) -> list[str]:
        questions = []

        templates = [
            "Which printers can I reach from server [{entity}]? | {gold_answer}",
            "Which printers have a connection to the server [{entity}]? | {gold_answer}",
            "Can you tell me which printers I can use when I'm on the server [{entity}]? | {gold_answer}",
            "Which printers are accessible from the server [{entity}]? | {gold_answer}",
            "What printers are linked to the server [{entity}]? | {gold_answer}",
            "Which printers are connected to the server [{entity}]? | {gold_answer}",
            "To which printers does the server [{entity}] have a connection? | {gold_answer}",
            "Which printers can the server [{entity}] communicate with? | {gold_answer}",
            "Are any printers connected to the server [{entity}]? | {gold_answer}",
            "What printers can be accessed through the server [{entity}]? | {gold_answer}",
            "I need to know which printers are reachable from the server [{entity}]. | {gold_answer}",
            "Which printers does the server [{entity}] have access to? | {gold_answer}",
            "How many and which printers can be reached from the server [{entity}]? | {gold_answer}",
        ]

        records = self.graph_db.execute("MATCH (n:Server)-[*1..4]-(m:Printer) RETURN n, m")

        servers = {}

        for item in records:
            if item["n"]["Name"] not in servers:
                servers[item["n"]["Name"]] = [item["m"]["Name"]]
            else:
                servers[item["n"]["Name"]].append(item["m"]["Name"])

        for server, printers in servers.items():
            if self.gnn_training:
                answer_str = ";".join(printers)
            else:
                answer_str = ";".join(f"Printer {x}" for x in printers)

            questions.append(random.choice(templates).format(
                entity=server,
                gold_answer=answer_str
            ))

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