import spacy

from functools import lru_cache


@lru_cache(maxsize=1)
def load_spacy_model():

    return spacy.load("en_core_web_sm")


def find_entity(token, entities):

    for entity in entities:

        if (
            entity["Start"] <= token.idx
            < entity["End"]
        ):

            return entity

    return None


def get_subjects(verb):

    subjects = [
        child
        for child in verb.children
        if child.dep_ == "nsubj"
    ]

    # Handle coordinated verbs.
    if not subjects and verb.dep_ == "conj":

        subjects = [
            child
            for child in verb.head.children
            if child.dep_ == "nsubj"
        ]

    return subjects


def extract_relationships(text, entities):

    nlp = load_spacy_model()

    doc = nlp(text)

    relationships = []

    seen = set()

    for sentence in doc.sents:

        for verb in sentence:

            if verb.pos_ != "VERB":
                continue

            # Avoid generating positive relations
            # from explicitly negated verbs.
            if any(
                child.dep_ == "neg"
                for child in verb.children
            ):
                continue

            subjects = get_subjects(verb)

            objects = []

            for child in verb.children:

                if child.dep_ in ("dobj", "obj"):

                    objects.append(
                        (verb.lemma_, child)
                    )

                elif child.dep_ == "prep":

                    for obj in child.children:

                        if obj.dep_ == "pobj":

                            relation = (
                                verb.lemma_
                                + " "
                                + child.text
                            )

                            objects.append(
                                (relation, obj)
                            )

            for subject in subjects:

                subject_entity = find_entity(
                    subject,
                    entities
                )

                if subject_entity is None:
                    continue

                for relation, obj in objects:

                    object_entity = find_entity(
                        obj,
                        entities
                    )

                    if object_entity is None:
                        continue

                    key = (
                        subject_entity["Entity"],
                        relation,
                        object_entity["Entity"]
                    )

                    if key in seen:
                        continue

                    seen.add(key)

                    relationships.append({
                        "Subject": key[0],
                        "Relationship": key[1],
                        "Object": key[2],
                        "Subject_Type": (
                            subject_entity["Type"]
                        ),
                        "Object_Type": (
                            object_entity["Type"]
                        ),
                        "Evidence": sentence.text
                    })

    return relationships