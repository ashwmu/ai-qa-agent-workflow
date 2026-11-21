"""Repo-wide pytest hooks.

Adds a --story option so tests can be run by Jira story, using the
@pytest.mark.story("DEMO-X") marker on each test.

Usage:
    pytest -v                                  # all tests
    pytest -v --story DEMO-4                   # only DEMO-4's tests
    pytest -v --story DEMO-4 --story DEMO-6    # several stories

This file must stay at the repo root (next to pytest.ini): pytest only
reads new command-line options from conftest.py files it loads at startup.
"""


def pytest_addoption(parser):
    """Register the --story command-line option.

    pytest calls this hook at startup and passes in `parser`,
    the object that holds all command-line options.
    """
    parser.addoption(
        "--story",
        action="append",  # each --story adds one value, so it can be repeated
        default=[],       # no --story given: an empty list, meaning run everything
        help="Run only tests for these Jira stories, e.g. --story DEMO-4",
    )


def pytest_collection_modifyitems(config, items):
    """Keep only tests whose story marker matches a --story value.

    pytest calls this hook after it has found all tests and before
    it runs any. It passes in:
        config: settings for this run, including command-line options
        items:  the list of collected tests; pytest runs what's left in it
    """
    stories = config.getoption("--story")
    if not stories:
        return  # no --story given: leave the list alone and run everything

    selected, deselected = [], []
    for item in items:
        # The test's @pytest.mark.story("DEMO-X") marker, or None if untagged
        marker = item.get_closest_marker("story")
        # marker.args holds the marker's values, e.g. ("DEMO-4",)
        if marker and marker.args and marker.args[0] in stories:
            selected.append(item)
        else:
            deselected.append(item)  # untagged tests are left out too

    # Report filtered-out tests, so the summary shows "N deselected"
    config.hook.pytest_deselected(items=deselected)

    # Replace the contents of pytest's own list (in place), so pytest
    # runs only the selected tests. `items = selected` would have no effect.
    items[:] = selected