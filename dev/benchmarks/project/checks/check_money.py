import unittest

from tally.money import parse, show


class Money(unittest.TestCase):
	def test_parse(self):
		self.assertEqual(parse("12.5"), 1250)

	def test_parse_negative(self):
		self.assertEqual(parse("-0.05"), -5)

	def test_show(self):
		self.assertEqual(show(1250), "12.50")
