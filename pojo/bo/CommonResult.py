
def _coerce_str_to_list(v) -> list[str]:
    if isinstance(v, str):
        if not v:
            return []
        return [x.strip() for x in v.split(",") if x.strip()]
    return v
