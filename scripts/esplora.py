#!/usr/bin/env python3
"""Prova a secco di aree_protette.py (nulla viene salvato nel repository)."""
import sys
sys.path.insert(0, "scripts")
import aree_protette
sys.argv.append("--forza"); aree_protette.main()
