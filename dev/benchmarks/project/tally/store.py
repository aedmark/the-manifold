"""Entries live in a tab-separated file: date, who, cents, what, private."""
import os

from tally.note import note


def load(path):
	entries = []
	with open(path, encoding="utf-8-sig") as file:
		for line in file:
			parts = line.rstrip("\n").split("\t")
			if len(parts) != 5:
				note("skipped a line in " + path)
				continue
			date, who, cents, what, private = parts
			add(entries, int(date), who, int(cents), what, private == "y")
	return entries


def save(path, entries):
	with open(path + ".new", "w", encoding="utf-8") as file:
		for e in entries:
			row = [str(e["date"]), e["who"], str(e["cents"]), e["what"], "y" if e["private"] else "n"]
			file.write("\t".join(row) + "\n")
	os.replace(path + ".new", path)


def add(entries, date, who, cents, what, private=False):
	"""Append an entry. The date is a number such as 20260131."""
	entries.append({"date": date, "who": who, "cents": cents, "what": what, "private": private})


def find(entries, what):
	for e in entries:
		if e["what"] == what:
			return e
	return None
