import json


def export(path, entries):
	with open(path, "w", encoding="utf-8") as file:
		file.write("[")
		first = True
		for e in entries:
			if e["private"]:
				continue
			file.write(("" if first else ",") + json.dumps({"date": e["date"], "who": e["who"], "cents": e["cents"]}))
			first = False
		file.write("]")
