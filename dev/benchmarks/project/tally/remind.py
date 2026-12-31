import time

from tally.settings import REMIND_DAYS, REMIND_HOUR


def due(days_open, hour):
	return days_open >= REMIND_DAYS and hour == REMIND_HOUR


def send(people, post):
	for who in people:
		post(who, "You have open entries.")
		time.sleep(0.2)
