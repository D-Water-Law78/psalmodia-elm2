#!/usr/bin/env python3
"""Copie psalmodia-elm2 : sépare le stockage, les caches et le compteur de ceux de la vraie appli Psalmodia.
Relancé après chaque mise à jour depuis D-Water-Law78/psalmodia (idempotent). S'arrête en erreur
si un repère attendu a disparu : mieux vaut ne pas mettre à jour que toucher aux données de la vraie appli."""
import re, sys
N = 'psalmodia-elm2'

def remplacer(chemin, regles):
    t = open(chemin, encoding='utf-8').read()
    for avant, apres, deja in regles:
        if avant in t:
            t = t.replace(avant, apres)
        elif deja not in t:
            sys.exit(f'{chemin} : repère introuvable « {avant} »')
    open(chemin, 'w', encoding='utf-8').write(t)
    return t

h = remplacer('index.html', [
    ("'psalmodia:", f"'{N}:", f"'{N}:"),
    ("indexedDB.open('psalmodia',", f"indexedDB.open('{N}',", f"indexedDB.open('{N}',"),
    ("const AUDIO_CACHE = 'psalmodia-audio'", f"const AUDIO_CACHE = '{N}-audio'", f"const AUDIO_CACHE = '{N}-audio'"),
])
h2 = re.sub(r"const GC = '[^']*'", "const GC = ''", h)
if h2 == h and "const GC = ''" not in h: sys.exit('index.html : compteur GC introuvable')
open('index.html', 'w', encoding='utf-8').write(h2)

s = open('sw.js', encoding='utf-8').read()
s = re.sub(r"const C = 'psalmodia-(?!elm2-)", f"const C = '{N}-", s)
s = s.replace("const KEEP = 'psalmodia-audio'", f"const KEEP = '{N}-audio'")
if f"k.startsWith('{N}-')" not in s:
    s = s.replace("ks.filter(k => k !== C", f"ks.filter(k => k.startsWith('{N}-') && k !== C")
open('sw.js', 'w', encoding='utf-8').write(s)

# Contrôles : plus rien qui touche au stockage de la vraie appli
for motif, f, t in [("'psalmodia:", 'index.html', h2), ("indexedDB.open('psalmodia'", 'index.html', h2),
                    ("'psalmodia-audio'", 'index.html', h2), ("const C = 'psalmodia-", 'sw.js', s.replace(f"'{N}-", '')),
                    ("'psalmodia-audio'", 'sw.js', s)]:
    if motif in t: sys.exit(f'{f} : il reste « {motif} »')
for attendu, t in [(f"const C = '{N}-", s), (f"const KEEP = '{N}-audio'", s), (f"k.startsWith('{N}-')", s), ("const GC = ''", h2)]:
    if attendu not in t: sys.exit(f'manque « {attendu} »')
print('copie elm2 : stockage séparé, OK')
