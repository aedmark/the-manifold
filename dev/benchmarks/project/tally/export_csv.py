from tally.money import show
from tally.settings import MAX_NOTE


def export(path, entries):
	with open(path, "w", encoding="utf-8") as file:
		file.write("date,who,total,what\n")
		for e in entries:
			if e["private"]:
				continue
			what = e["what"][:MAX_NOTE]
			if what[:1] in ("=", "+", "-", "@"):
				what = "'" + what
			file.write('%d,%s,%s,"%s"\n' % (e["date"], e["who"], show(e["cents"]), what.replace('"', '""')))
