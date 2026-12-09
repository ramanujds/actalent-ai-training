"""Lets pytest accept the same flags as the scripts. llm.py reads them from the command line."""


def pytest_addoption(parser):
    parser.addoption("--replay", action="store_true", help="use answers recorded earlier")
    parser.addoption("--record", action="store_true", help="save the model's answers for --replay")
    parser.addoption("--model", help="use another model")
    parser.addoption("--temperature", help="0 is the least random")
