from setuptools import setup, find_packages

setup(
    name="travel_partner",
    version="0.1",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
)
