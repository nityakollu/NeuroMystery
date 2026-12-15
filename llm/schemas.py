
ACTION_FIELDS = {
    "look": (),
    "search": (),
    "move": ("room",),
    "question": ("character", "topic"),
    "confront": ("character", "evidence"),
    "solve": ("theory",),
    "unknown": ()
}


def validate_action(action, allowed_facts=None):
    """Validate and normalize an action before engine execution."""

    if not isinstance(action, dict):
        raise ValueError("Action must be a dictionary")

    name = action.get("action")

    if not isinstance(name, str) or name not in ACTION_FIELDS:
        raise ValueError("Unsupported action")

    required_fields = ACTION_FIELDS[name]
    expected_fields = {"action", *required_fields}

    if set(action) != expected_fields:
        raise ValueError("Missing or unexpected action fields")

    normalized = {"action": name}

    for field in required_fields:
        value = action[field]

        if field == "theory":
            if not isinstance(value, dict):
                raise ValueError("Theory must be a dictionary")

            theory = {}

            for fact, assertion in value.items():
                if not isinstance(fact, str) or not fact.strip():
                    raise ValueError("Invalid fact identifier")

                if type(assertion) is not bool:
                    raise ValueError("Fact assertions must be boolean")

                if allowed_facts is not None and fact not in allowed_facts:
                    raise ValueError("Unsupported theory fact")

                theory[fact] = assertion

            normalized[field] = theory

        else:
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"Invalid {field}")

            normalized[field] = value.strip().lower()

    return normalized
