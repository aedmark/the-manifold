import getopt
import os
import sys

from tally import export_csv, export_json, report, store
from tally.note import note
from tally.settings import DATA_DIR, EXPORT_DIR, MAX_ROWS


def main(argv):
	if os.geteuid() == 0:
		sys.exit("tally: not as root")
	options, words = getopt.getopt(argv, "f:", ["csv", "json", "list"])
	options = dict(options)
	entries = store.load(options.get("-f", DATA_DIR + "/entries.tsv"))
	if not entries:
		note("no entries yet")
	if len(entries) > MAX_ROWS:
		note("only the newest %d entries are counted" % MAX_ROWS)
	if "--csv" in options:
		export_csv.export(EXPORT_DIR + "/entries.csv", entries)
	elif "--json" in options:
		export_json.export(EXPORT_DIR + "/entries.json", entries)
	elif "--list" in options:
		sys.stdout.write(report.listing(entries))
	else:
		sys.stdout.write(report.build(entries))


if __name__ == "__main__":
	main(sys.argv[1:])
