"""
Liest eine Triplet-Datei (subject | relation | object) ein und ersetzt
alle Relationsnamen durch Verb-Varianten, damit das Schema durchgehend
Verben als Relationsnamen hat.

Aufruf:
    python rename_relations.py kb.txt kb_verbs.txt
"""

import sys

# alter Relationsname (wie er aktuell in der txt steht) -> neuer Verb-Name
RELATION_RENAME = {
    # ===== BASIS =====
    "COMPONENT_TYPE": "HAS_COMPONENT_TYPE",

    # ===== PERSON =====
    "FIRST_NAME": "HAS_FIRST_NAME",
    "LAST_NAME": "HAS_LAST_NAME",
    "PHONE_NUMBER": "HAS_PHONE_NUMBER",
    "COST_CENTER": "HAS_COST_CENTER",

    # ===== NETWORK SOCKET / PORTS =====
    "HEIGHT_IN_CM": "HAS_HEIGHT_CM",
    "REAR_PORTS": "HAS_REAR_PORTS",
    "OCCUPIED_REAR_PORTS": "HAS_OCCUPIED_REAR_PORTS",
    "FRONT_PORTS": "HAS_FRONT_PORTS",
    "OCCUPIED_FRONT_PORTS": "HAS_OCCUPIED_FRONT_PORTS",
    "FREE_USER_PORTS": "HAS_FREE_USER_PORTS",

    # ===== ROOM / BUILDING =====
    "TYPE_OF_USE": "HAS_USAGE_TYPE",
    "AREA_IN_SQUARE_METERS": "HAS_AREA_SQM",

    # ===== PRINTER =====
    "POWER_CONSUMPTION_IN_W": "HAS_POWER_CONSUMPTION_W",
    "MAXIMUM_RESOLUTION": "HAS_MAXIMUM_RESOLUTION",
    "RAM_IN_MBYTE": "HAS_RAM_MBYTE",
    "MASS_IN_KG": "HAS_MASS_KG",

    # ===== CAMERA =====
    "PIXEL_X": "HAS_PIXEL_X",
    "PIXEL_Y": "HAS_PIXEL_Y",
    "CHIP_X": "HAS_CHIP_X",
    "CHIP_Y": "HAS_CHIP_Y",
    "FOCAL_DISTANCE_FROM": "HAS_FOCAL_DISTANCE_MIN",
    "FOCAL_DISTANCE_TO": "HAS_FOCAL_DISTANCE_MAX",
    "PAN_FROM": "HAS_PAN_MIN",
    "PAN_TO": "HAS_PAN_MAX",
    "TILT_FROM": "HAS_TILT_MIN",
    "TILT_TO": "HAS_TILT_MAX",
    "ALPHA_MINIMUM": "HAS_ALPHA_MIN",
    "ALPHA_MAXIMUM": "HAS_ALPHA_MAX",

    # ===== LOUDSPEAKER =====
    "SOUND_PRESSURE_LEVEL": "HAS_SOUND_PRESSURE_LEVEL",
    "NOMINAL_CAPACITY": "HAS_NOMINAL_CAPACITY",

    # ===== SERVER / PC =====
    "IP_ADDRESS": "HAS_IP_ADDRESS",

    # ===== BEREITS VERB -> unverändert, nur zur Vollständigkeit gelistet =====
    "IS_IN_ROOM": "IS_IN_ROOM",
    "IS_IN_BUILDING": "IS_IN_BUILDING",
    "IS_ON_FLOOR": "IS_ON_FLOOR",
    "CONNECTED_TO": "CONNECTED_TO",
    "ASSIGNED_TO_EMPLOYEE": "ASSIGNED_TO_EMPLOYEE",
    "BELONGS_TO_DEPARTMENT": "BELONGS_TO_DEPARTMENT",
    "HAS_GENDER": "HAS_GENDER",
    "HAS_EMAIL": "HAS_EMAIL",
    "HAS_LOCATION": "HAS_LOCATION",
    "HAS_STREET": "HAS_STREET",
    "HAS_NUMBER_OF_FLOORS": "HAS_NUMBER_OF_FLOORS",
    "HAS_DEVICE_TYPE": "HAS_DEVICE_TYPE",
    "HAS_RESOLUTION": "HAS_RESOLUTION",
    "HAS_IMPEDANCE": "HAS_IMPEDANCE",
    "HAS_SIGNAL_TYPE": "HAS_SIGNAL_TYPE",
    "HAS_LOUDSPEAKER_FUNCTION": "HAS_LOUDSPEAKER_FUNCTION",
    "SUPPORTS_DATA": "SUPPORTS_DATA",
    "SUPPORTS_FORMAT": "SUPPORTS_FORMAT",
    "SUPPORTS_PRINT_LANGUAGES": "SUPPORTS_PRINT_LANGUAGES",
}


def rename_relations(input_path: str, output_path: str) -> None:
    unknown_relations = set()
    total_lines = 0
    changed_lines = 0

    with open(input_path, "r", encoding="utf-8") as fin, \
         open(output_path, "w", encoding="utf-8") as fout:

        for line in fin:
            line = line.rstrip("\n")
            if not line.strip():
                continue

            total_lines += 1
            parts = [p.strip() for p in line.split("|")]

            if len(parts) != 3:
                # Zeile passt nicht ins subject | relation | object Schema
                fout.write(line + "\n")
                continue

            subject, relation, obj = parts
            new_relation = RELATION_RENAME.get(relation)

            if new_relation is None:
                unknown_relations.add(relation)
                new_relation = relation  # unbekannt -> unverändert übernehmen
            elif new_relation != relation:
                changed_lines += 1

            fout.write(f"{subject} | {new_relation} | {obj}\n")

    print(f"Fertig: {total_lines} Zeilen verarbeitet, {changed_lines} Relationen umbenannt.")
    print(f"Ausgabe: {output_path}")

    if unknown_relations:
        print("\nUnbekannte Relationen (nicht im Mapping, unveraendert uebernommen):")
        for r in sorted(unknown_relations):
            print(f"  - {r}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Verwendung: python rename_relations.py <input.txt> <output.txt>")
        sys.exit(1)

    rename_relations(sys.argv[1], sys.argv[2])