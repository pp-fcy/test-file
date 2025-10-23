python_sources(
    name="lib",
    dependencies=[
        "//shared:lib",
        "//:fastapi",
        "//:pandas",
        "//:uvicorn",
        "//:pydantic",
    ],
)

python_tests(
    name="tests",
    sources=["tests/*.py"],
    dependencies=[
        ":lib",
        "//:pytest",
        "//:pytest-asyncio",
        "//:httpx",
    ],
)

pex_binary(
    name="app",
    entry_point="main.py",
    dependencies=[":lib"],
)
