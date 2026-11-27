import torch 

from pathlib import Path

from functools import lru_cache

from transformers import pipeline

from modules.regex_extractor import (
    extract_regex_information
)



MODEL_PATH = str(
    Path(__file__).resolve().parent
    / "models"
    / "bert_ner"        
)

ENTITY_MAPPING ={
    "PER": "PERSON",
    "ORG": "ORGANIZATION",
    "LOC": "LOCATION",
    "MISC": "MISCELLANEOUS"
}

@lru_cache(maxsize=1)
def load_ner_model():

    return pipeline(
        "token-classification",
        model=MODEL_PATH,
        tokenizer=MODEL_PATH,
        aggregation_strategy="first",
        stride=64,
        device=0 if torch.cuda.is_available() else -1
    )



def extract_bert_entities(text):

    ner_pipeline = load_ner_model()

    predictions = ner_pipeline(text)

    entities = []

    for prediction in predictions:

        start = prediction["start"]
        end = prediction["end"]

        entities.append({
            "Entity": text[start:end],
            "Type": ENTITY_MAPPING.get(
                prediction["entity_group"],
                "MISCELLANEOUS"
            ),
            "Confidence": round(
                float(prediction["score"]), 4
            ),

            "Start": start,
            "End": end,
            "Source" : "BERT"
        })
    return entities

def resolve_overlaps(entities):

    candidates = sorted(
        entities,
        key=lambda e: (
            e["Source"] !="REGEX",
            -(e["End"] - e["Start"])
        )
    )

    accepted = []

    for entity in candidates:

        overlaps = any(
            entity["Start"] < previous["End"]
            and entity["End"] > previous["Start"]
            for previous in accepted
        )

        if not overlaps:
            accepted.append(entity)

    return sorted(
        accepted,
        key = lambda e: e["Start"]
    )


def extract_information(text):

    bert_entities = extract_bert_entities(text)

    regex_entities = extract_regex_information(text)

    all_entities = resolve_overlaps(
        bert_entities + regex_entities
    )

    structured_data = {
        "PERSON": [],
        "ORGANIZATION":[],
        "LOCATION": [],
        "MISCELLANEOUS": [],
        "EMAIL": [],
        "PHONE": [],
        "DATE" : [],
        "URL" : [],
        "PERCENTAGE" : [],
        "MONEY":[]
    }

    

    for entity in all_entities:

        entity_type = entity["Type"]

        value = entity.get("Normalized", entity["Entity"])
            


        if value not in structured_data[entity_type]:

            structured_data[entity_type].append(
                value
            )

        

    return structured_data, all_entities



   

if __name__ == "__main__":

    import json

    text = input("Enter untructured text")

    structured, entities = extract_information(text)

    print(json.dumps(
        structured,
        indent=4,
        ensure_ascii=False
    ))