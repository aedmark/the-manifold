import os
import tempfile
import unittest

from tally import store


class Store(unittest.TestCase):
	def setUp(self):
		self.path = os.path.join(tempfile.mkdtemp(), "entries.tsv")

	def test_round_trip(self):
		entries = []
		store.add(entries, 20260131, "Ana", 1250, "paint")
		store.save(self.path, entries)
		self.assertEqual(store.load(self.path), entries)

	def test_find(self):
		entries = []
		store.add(entries, 20260131, "Ana", 1250, "paint")
		self.assertEqual(store.find(entries, "paint")["cents"], 1250)
