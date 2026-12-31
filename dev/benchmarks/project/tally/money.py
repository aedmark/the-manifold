"""Amounts are whole cents, held as int."""


def parse(text):
	sign = -1 if text.startswith("-") else 1
	whole, _, part = text.lstrip("-").partition(".")
	return sign * (int(whole or 0) * 100 + int((part + "00")[:2]))


def show(cents):
	sign = "-" if cents < 0 else ""
	return "%s%d.%02d" % (sign, abs(cents) // 100, abs(cents) % 100)
