from setuptools import setup, find_packages

setup(
    name="telemetry-iot",
    version="1.0.0",
    packages=find_packages(),
    python_requires=">=3.8",
    install_requires=[
        "fastapi",
        "uvicorn",
        "sqlalchemy",
        "pandas",
        "psycopg2-binary",
        "apscheduler",
        "prometheus_client",
    ],
)
