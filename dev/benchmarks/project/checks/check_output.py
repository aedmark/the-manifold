import os
import tempfile
import unittest

from tally import export_csv, export_json, report, store


class Output(unittest.TestCase):
	def setUp(self):
		self.path = os.path.join(tempfile.mkdtemp(), "out")
		self.entries = []
		store.add(self.entries, 20260131, "Ana", 1250, "paint")
		store.add(self.entries, 20260201, "Ben", 300, "gift", private=True)

	def written(self, exporter):
		exporter.export(self.path, self.entries)
		with open(self.path, encoding="utf-8") as file:
			return file.read()

	def test_csv(self):
		self.assertIn('20260131,Ana,12.50,"paint"', self.written(export_csv))

	def test_json(self):
		self.assertIn('"cents": 1250', self.written(export_json))

	def test_report(self):
		self.assertIn("Ana 12.50", report.build(self.entries))
