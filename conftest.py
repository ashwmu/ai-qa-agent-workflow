# conftest.py (repo root)


def pytest_addoption(parser):
    parser.addoption(
        "--story",
        action="append",
        default=[],
        help="Run only tests for these Jira stories, e.g. --story DEMO-4",
    )


def pytest_collection_modifyitems(config, items):
    stories = config.getoption("--story")
    if not stories:
        return  # no --story given: run everything

    selected, deselected = [], []
    for item in items:
        marker = item.get_closest_marker("story")
        if marker and marker.args and marker.args[0] in stories:
            selected.append(item)
        else:
            deselected.append(item)

    config.hook.pytest_deselected(items=deselected)
    items[:] = selected