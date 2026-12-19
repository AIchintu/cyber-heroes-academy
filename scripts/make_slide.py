#!/usr/bin/env python3
"""Builds today's (or POST_DAY's) slide into posts/ so it can be committed."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import post_daily as p

if __name__ == "__main__":
    row = p.pick_row()
    if not row:
        print("No topic scheduled for today.")
        sys.exit(0)
    print("Slide:", p.build_slide(row))
