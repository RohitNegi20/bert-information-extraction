import html

ENTITY_COLORS = {
    "PERSON": "#C4B5FD",
    "ORGANIZATION": "#BFDBFE",
    "LOCATION": "#BBF7D0",
    "MISCELLANEOUS": "#FED7AA",
    "EMAIL": "#FBCFE8",
    "PHONE": "#A5F3FC",
    "DATE": "#FDE68A",
    "URL": "#DDD6FE",
    "PERCENTAGE": "#FECACA",
    "MONEY": "#A7F3D0"
}

def highlight_entities(text, entities):

    entities = sorted(
        entities,
        key=lambda entity: entity["Start"]
    )

    highlighted = []

    current_position = 0

    for entity in entities:

        start = entity["Start"]
        end = entity["End"]

        if not(
            current_position <= start <end <= len(text)
        ):
            continue

        entity_type = entity["Type"]

        color = ENTITY_COLORS.get(
            entity_type,
            "#E5E7EB"
        )

        highlighted.append(
            html.escape(
                text[current_position:start]
            )
        )

        entity_text = html.escape(text[start:end])

        safe_type = html.escape(entity_type)

        highlighted.append(
            f'<span style="background-color:{color};'
            f'color:#111827;'
            f'padding:3px 6px;'
            f'border-radius:5px;" '
            f'title="{safe_type}">'
            f'{entity_text}'
            f'<sup style="font-size:9px;"> '
            f'{safe_type}</sup>'
            f'</span>'
        )

        current_position = end

    highlighted.append(
        html.escape(text[current_position:])
    )

    return (
        '<div style="line-height:2.8;'
        'white-space:pre-wrap;padding:15px;">'
        + "".join(highlighted)
        + "</div>"
    )