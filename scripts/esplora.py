#!/usr/bin/env python3
"""Prova a secco di elezioni.py (nulla viene salvato nel repository)."""
import sys
sys.path.insert(0, "scripts")
import elezioni
sys.argv.append("--forza")
elezioni.main()
