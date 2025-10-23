python_sources(
    name="lib",
    dependencies=[
        "//:pandas",
        "//:pydantic",
    ],
)

python_tests(
    name="tests",
    sources=["tests/*.py"],
    dependencies=[
        ":lib",
        "//:pytest",
    ],
)
