import random
import string
import uuid
import json
import re
import math

from config import Config


def random_string(length=12):
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=length))

class SyntheticDataGenerator:
    def __init__(self, config: Config):
        self.output_path = config.DATA_PATH

    def run(self):
        buildings = [{
            "Id": str(uuid.uuid4()),
            "Component type": "Building",
            "Name": random_string(8),
            "Location": "Berlin",
            "Street": f"{random_string(8)} Str. {random.randint(1, 100)}",
            "Floors": random.randint(1, 4)
        }]

        room_labels = [f"R {i:03d}" for i in range(250)]

        rooms = [{
            "Id": str(uuid.uuid4()),
            "Component type": "Room",
            "Name": room,
            "Type of use": random.choice(
                ["Office", "Unknown", "Sanitary room", "Hall", "Kitchen", "Stairway", "Installations room"]),
            "Floor": math.floor(int(re.search(r"\d+", room).group()) / 100),
            "Area in square meters": round(random.uniform(10, 200), 3),
            "Building": random.choice(buildings)["Name"]
        } for room in room_labels]

        switches = [{
            "Id": str(uuid.uuid4()),
            "Component type": "Switch",
            "Name": random_string(12),
            "Room": random.choice(room_labels)
        } for _ in range(80)]

        patch_panels = [{
            "Id": str(uuid.uuid4()),
            "Component type": "PatchPanel",
            "Name": random_string(14),
            "Room": random.choice(room_labels)
        } for _ in range(150)]

        sockets = [{
            "Id": str(uuid.uuid4()),
            "Component type": "NetworkSocket",
            "Name": random_string(8), # G102-E2-15-D05/06
            "Height in cm": round(random.uniform(10, 200), 2),
            "Room": random.choice(room_labels)
        } for _ in range(400)]

        devices = [{
            "Id": str(uuid.uuid4()),
            "Component type": random.choice([
                "PC", "Server", "Printer", "Phone", "Telefax", "Loudspeaker", "Camera"
            ]),
            "Name": random_string(6)
        } for _ in range(600)]

        employees = [{
            "Id": str(uuid.uuid4()),
            "Component type": "Employee",
            "Last name": random.choice([
                "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
                "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson",
                "Thomas", "Taylor", "Moore", "Jackson", "Martin", "Lee", "Perez", "Thompson",
                "White", "Harris", "Sanchez", "Clark", "Ramirez", "Lewis", "Robinson", "Walker",
                "Young", "Allen", "King", "Wright", "Scott", "Torres", "Nguyen", "Hill", "Flores",
                "Green", "Adams", "Nelson", "Baker", "Hall", "Rivera", "Campbell", "Mitchell",
                "Carter", "Roberts", "Phillips", "Evans", "Turner", "Torres", "Parker", "Collins",
                "Edwards", "Stewart", "Flores", "Morris", "Nguyen", "Murphy", "Cook", "Rogers",
                "Morgan", "Peterson", "Cooper", "Reed", "Bailey", "Bell", "Gomez", "Kelly",
                "Howard", "Ward", "Cox", "Diaz"
            ]),
            "First name": random.choice([
                "James", "Mary", "John", "Patricia", "Robert", "Jennifer", "Michael", "Linda",
                "William", "Barbara", "David", "Elizabeth", "Richard", "Susan", "Joseph", "Jessica",
                "Thomas", "Sarah", "Charles", "Karen", "Christopher", "Lisa", "Daniel", "Nancy",
                "Matthew", "Betty", "Anthony", "Margaret", "Mark", "Sandra", "Donald", "Ashley",
                "Steven", "Dorothy", "Paul", "Kimberly", "Andrew", "Emily", "Joshua", "Donna",
                "Kenneth", "Michelle", "Kevin", "Carol", "Brian", "Amanda", "George", "Melissa",
                "Timothy", "Deborah", "Ronald", "Stephanie", "Edward", "Rebecca", "Jason", "Sharon",
                "Jeffrey", "Laura", "Ryan", "Cynthia", "Jacob", "Kathleen", "Gary", "Amy",
                "Nicholas", "Angela", "Eric", "Shirley", "Jonathan", "Anna", "Stephen", "Brenda",
                "Larry", "Emma", "Justin", "Helen"
            ]),
            "Department": random.choice([
                "Human Resources", "Finance", "Marketing", "Engineering", "Sales", "Legal", "Operations",
                "Customer Support", "Research & Development", "Information Technology", "Supply Chain",
                "Product Management", "Public Relations", "Compliance", "Business Development"
            ]),
            "Gender": random.choice(["m", "w", "d"]),
            "Phone number": f"({random.randint(200, 999)}) {random.randint(200, 999)}-{random.randint(1000, 9999)}"
        } for _ in range(200)]

        cost_centers = {
            "Human Resources": "CC-1100",
            "Finance": "CC-1200",
            "Marketing": "CC-1300",
            "Engineering": "CC-1400",
            "Sales": "CC-1500",
            "Legal": "CC-1600",
            "Operations": "CC-1700",
            "Customer Support": "CC-1800",
            "Research & Development": "CC-1900",
            "Information Technology": "CC-2000",
            "Supply Chain": "CC-2100",
            "Product Management": "CC-2200",
            "Public Relations": "CC-2300",
            "Compliance": "CC-2400",
            "Business Development": "CC-2500"
        }

        for employee in employees:
            employee["Cost center"] = cost_centers[employee["Department"]]
            employee["Email"] = f"{employee['First name']}.{employee['Last name']}@veridan.com"
            employee["Name"] = f"{employee['First name']} {employee['Last name']}"

        """
        doors = [{
            "Id": str(uuid.uuid4()),
            "Component type": "Door",
            "Name": random_string(12),
            "Height in cm": random.choice([178, 183, 185, 190, 193, 198, 200, 203, 210, 213, 215, 220, 230, 240, 250]),
            "Room": room
        } for room in room_labels]
        """

        pc_host_ip = 1
        server_host_ip = 1

        # set device properties
        for device in devices:
            if device["Component type"] == "PC":
                device["Mass in kg"] = random.randint(2, 20)
                device["Resolution"] = random.choice(["1920x1080", "1280x720", "1366x768", "1600x900", "2560x1440"])
                device["IP address"] = f"10.10.1.{pc_host_ip}"
                pc_host_ip += 1
            elif device["Component type"] == "Server":
                device["IP address"] = f"10.10.1.{server_host_ip}"
                server_host_ip += 1
            elif device["Component type"] == "Printer":
                device["Format"] = random.choice([
                    "A2", "A3", "A4", "A5", "A6", "A3, A4, B3", "A4, B4", "B5", "B6", "Letter", "Legal",
                    "4x6", "5x7", "8x10", "10x12", "10x15", "Square 5x5", "Panoramic 12x36"
                ])
                device["Power consumption in W"] = random.randint(40, 1600)
                device["Languages"] = random.choice(["PCL6, PS", "UFRII-LT, PCL5e/6, PS", "PCL3", "PCL5e, PCL6, PS"])
                device["Maximum resolution"] = random.choice(["600", "1200", "2400, 600"])
                device["RAM in MByte"] = random.choice([16.0, 128.0, 512.0, 384.0, 48.0, 32.0])
                device["Type"] = random.choice(["Color laser", "Laser", "Color ink"])
                device["Mass in kg"] = random.randint(5, 40)
            elif device["Component type"] == "Phone":
                device["Data"] = random.choice(["y", "n"])
                device["Signal"] = "d"
                device["Loudspeaker"] = random.choice(["y", "n"])
            elif device["Component type"] == "Loudspeaker":
                device["Nominal capacity"] = random.randint(1, 10)
                device["Sound pressure level"] = random.randint(20, 100)
                device["Impedance"] = 1667.0
            elif device["Component type"] == "Camera":
                device["Pixel y"] = random.choice([1080, 720, 768, 900, 1440])
                device["Pixel x"] = random.choice([1920, 1280, 1366, 1600, 2560])
                device["Focal distance from"] = random.randint(1, 5)
                device["Focal distance to"] = random.randint(10, 100)
                device["Pan from"] = -180.0
                device["Pan to"] = 180.0
                device["Tilt from"] = random.randint(-20, 20)
                device["Tilt to"] = random.randint(20, 200)
                device["Alpha minimum"] = random.randint(1, 25)
                device["Alpha maximum"] = random.randint(25, 200)
                device["Chip x"] = random.randint(1, 10)
                device["Chip y"] = random.randint(1, 10)

            device["Employee"] = random.choice(employees)["Name"]
            device["Cost center"] = [x for x in employees if x["Name"] == device["Employee"]][0]["Cost center"]

        connections = []

        # 90% of patchpanel have a connection to a switch
        for panel in patch_panels[:int(len(patch_panels) * 0.9)]:
            connections.append([panel["Id"], random.choice(switches)["Id"]])

        # 10% of patchpanel are connected to two switches
        for panel in patch_panels[:int(len(patch_panels) * 0.1)]:
            connections.append([panel["Id"], random.choice(switches)["Id"]])

        # 90% of sockets have a connection to a patch panel
        for socket in sockets[:int(len(sockets) * 0.9)]:
            connections.append([socket["Id"], random.choice(patch_panels)["Id"]])

        # 90% of devices have a connection to a socket
        for device in devices[:int(len(devices) * 0.9)]:
            connections.append([device["Id"], random.choice(sockets)["Id"]])

        # Update socket port connectivity
        updated_sockets = []

        for socket in sockets:
            panel_connections = len([x for x in connections if x[0] == socket["Id"]])
            socket["Rear ports"] = max(2, panel_connections)
            socket["Occupied rear ports"] = panel_connections

            device_connections = len([x for x in connections if x[1] == socket["Id"]])
            socket["Front ports"] = max(2, device_connections)
            socket["Occupied front ports"] = device_connections
            socket["Free user ports"] = socket["Front ports"] != socket["Occupied front ports"]

            updated_sockets.append(socket)

        sockets = updated_sockets

        # Update device room based on connected socket
        updated_devices = []

        for device in devices:
            socket = [x[1] for x in connections if x[0] == device["Id"]]

            if len(socket) > 0:
                device["Room"] = [x for x in sockets if x["Id"] == socket[0]][0]["Room"]
            else:
                device["Room"] = random.choice(room_labels)

            updated_devices.append(device)

        devices = updated_devices

        node_data = switches + patch_panels + sockets + devices + rooms + buildings + employees# + doors

        print(f"Generated {len(node_data)} items.")
        print(f"Generated {len(connections)} connections.")

        with open(f"{self.output_path}/node_data.json", "w", encoding="utf-8") as f:
            json.dump(node_data, f, indent=4)

        with open(f"{self.output_path}/edge_data.json", "w", encoding="utf-8") as f:
            json.dump(connections, f, indent=4)



if __name__ == "__main__":
    cfg = Config(
        data_path="./synthetic_data/generated",
        neo4j_yaml="config/default.neo4j.yaml"
    )

    SyntheticDataGenerator(
        config=cfg
    ).run()
