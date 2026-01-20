"""
SessionReplay - Setup Script

Install with: pip install -e .
"""

from setuptools import setup
from pathlib import Path

# Read README for long description
readme_path = Path(__file__).parent / "README.md"
long_description = ""
if readme_path.exists():
    with open(readme_path, "r", encoding="utf-8") as f:
        long_description = f.read()

setup(
    name="sessionreplay",
    version="1.0.0",
    author="Team Brain / Forge",
    author_email="logan@metaphy.dev",
    description="Record, replay, and analyze AI agent sessions for debugging and learning",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/DonkRonk17/SessionReplay",
    py_modules=["sessionreplay"],
    python_requires=">=3.8",
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Environment :: Console",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Software Development :: Debuggers",
        "Topic :: Software Development :: Testing",
        "Topic :: System :: Logging",
    ],
    keywords="session, replay, debugging, ai, agent, recording, analysis",
    entry_points={
        'console_scripts': [
            'sessionreplay=sessionreplay:main',
        ],
    },
    license="MIT",
    project_urls={
        "Bug Reports": "https://github.com/DonkRonk17/SessionReplay/issues",
        "Source": "https://github.com/DonkRonk17/SessionReplay",
    },
)
