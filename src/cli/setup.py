from setuptools import setup, find_packages

setup(
    name="devvault-cli",
    version="1.0.0",
    description="DevVault CLI — Secure secrets management from the command line",
    author="DevVault Team",
    packages=find_packages(),
    python_requires=">=3.11",
    install_requires=[
        "click>=8.1",
        "httpx>=0.27",
        "rich>=13.7",
    ],
    entry_points={
        "console_scripts": [
            "devvault=devvault_cli:main",
        ],
    },
)
