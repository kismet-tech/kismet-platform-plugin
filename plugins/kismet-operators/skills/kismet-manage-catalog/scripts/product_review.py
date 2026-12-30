"""Summarize one scoped skills read for a local draft. No network, writes or tool calls."""
import json
import sys


def review(product, task="enrich"):
    if product["kind"] != "bookableProduct" or task not in ("enrich", "audit", "compare"):
        raise ValueError("Unsupported product or task")
    result = {k: product[k] for k in ("productId", "revision", "productType", "label")}
    if not all(isinstance(v, str) and v.strip() for v in result.values()):
        raise ValueError("Missing product identity")
    result.update(task=task, mode="private_draft", packs=[], facts=[], questions=[], unknown=[])
    seen, fields = set(), {}
    for pack in product["packs"]:
        namespace = pack["namespace"]
        if not namespace or namespace in seen or not pack["version"]:
            raise ValueError("Ambiguous pack")
        seen.add(namespace)
        result["packs"].append({k: pack[k] for k in ("slug", "namespace", "version")})
        for skill in pack["skills"]:
            if skill["task"] != task:
                continue
            for spec in skill["fields"]:
                key = spec["identifier"]
                if key.split(".")[:-1] != [namespace]:
                    raise ValueError("Field outside selected pack")
                fact = {k: spec[k] for k in ("identifier", "label", "value", "unit", "type")}
                question = spec.get("question")
                if key in fields:
                    previous, prompt = fields[key]
                    # JSON comparison keeps false distinct from 0, including inside lists.
                    if json.dumps(previous, sort_keys=True) != json.dumps(fact, sort_keys=True):
                        raise ValueError("Conflicting field definitions")
                    if prompt and question and prompt != question:
                        raise ValueError("Conflicting field questions")
                    question = prompt or question
                fields[key] = (fact, question)
    for key, (fact, question) in fields.items():
        if fact["value"] is not None:
            result["facts"].append(fact)
        elif question:
            result["questions"].append({"identifier": key, "question": question})
        else:
            result["unknown"].append(key)
    return result


if __name__ == "__main__":
    print(json.dumps(review(json.load(sys.stdin), *sys.argv[1:]), ensure_ascii=False, indent=2))
