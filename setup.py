from setuptools import setup, find_packages

setup(
    name="clicky-lock",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "evdev>=1.7.0",
        "PyYAML>=6.0",
    ],
    entry_points={
        "console_scripts": [
            "clicky-lock=click_lock.cli:main",
        ],
    },
)
