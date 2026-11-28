#!/usr/bin/env python3
"""Entrypoint: render the 27 November 2026 world-news front page.

Usage: python3 main.py
Writes entry.png next to this file and prints its size and sha256.
The entry must stay under the 1 MiB limit; main.py warns if it does not.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from generate_news_image import main as render_main

if __name__ == "__main__":
    render_main()
