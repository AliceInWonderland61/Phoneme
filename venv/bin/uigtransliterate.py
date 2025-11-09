#!/Users/evp429/Desktop/HackResearch2025/venv/bin/python3

import fileinput
import epitran

epi = epitran.Epitran('uig-Arab')
for line in fileinput.input():
    s = epi.transliterate(line.strip())
    print(s)
