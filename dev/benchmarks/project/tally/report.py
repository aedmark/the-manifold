from tally.money import show
from tally.settings import MAX_ROWS


def build(entries):
	entries = entries[-MAX_ROWS:]
	totals = {}
	for e in entries:
		totals[e["who"]] = totals.get(e["who"], 0) + e["cents"]
	lines = ["who total"]
	for who in totals:
		lines.append(who + " " + show(totals[who]))
	return "\n".join(lines) + "\n"


def listing(entries):
	return "".join("%d %s %s %s\n" % (e["date"], e["who"], show(e["cents"]), e["what"]) for e in entries)
