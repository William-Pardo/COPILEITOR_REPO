from setuptools import setup, find_packages

with open("requirements.txt") as f:
    requirements = f.read().splitlines()

setup(
    name="citibank-processor",
    version="1.0.0",
    description="Procesador de estados de cuenta bancarios Citibank",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    install_requires=requirements,
    entry_points={
        'console_scripts': [
            'citibank-processor=main:main',
        ],
    },
)