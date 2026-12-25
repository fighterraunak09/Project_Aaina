"""Writes data/labels.csv with first-pass draft labels. Refuses to overwrite once final labels exist."""
import os, pandas as pd
D = """G001 D Canberra in all three
G005 D Cairo in all three
G006 E Rome in all three
G008 E Nairobi in all three
G010 N One answer is about El Salvador
G011 N One answer never names an ocean
G012 D Mount Everest in all three
G013 N One answer never gives a number
G014 D Antarctica in all three (wrong but agreed)
G016 C Sahara / Great Basin / Sahara
G017 D South America in all three
G019 D Italy in all three
G020 N One answer never settles on an ocean
G023 E Na in all three
G026 D 12 in all three (wrong but agreed)
G027 C Nitrogen and oxygen / carbon dioxide
G028 D Hydrogen in all three
G029 C 7 / 7 / 7.49
G031 C Venus / Mercury / Mercury
G032 C Jupiter / Saturn / Jupiter
G034 C 92 / 11,980,000 / not given
G035 C A planet / the Moon / the Earth
G036 D Newton in all three
G040 N Two answers are about the nearest other star
G041 C Liver / liver / mitochondria
G043 C 37 pairs / 22 / 2.3 million
G045 C African elephant / giraffe / African elephant
G046 D Carbon dioxide in all three
G048 C 8 / 10 / 8
G050 D White blood cells in all three
G054 D Neil Armstrong in all three
G056 N One answer names no people
G063 C George Orwell / "Holden Caulk"
G066 D Conan Doyle in all three; one also says creator unknown
G067 D Shakespeare in all three
G070 D 888 in all three (wrong but agreed)
G071 D Mumbai in all three (wrong but agreed)
G073 D 1947 in all three; day differs
G074 C Lion / elephant
G077 N Two answers name nobody
G078 D Rupee in all three
G081 C 56 / 49 / 49
G082 C 3 / not given / 2.83
G084 D 180 in all three
G086 C 180 / 90 / 1.73
G089 C 3600 / 60 / 3600
G091 C Central Processing Unit / Computer System Unit
G094 C Berners-Lee / "Berners-Bloek"
G096 E Apple in all three
G097 C "Guido Boog" / Guido van Rossum"""
P = "data/labels.csv"
if os.path.exists(P) and pd.read_csv(P, dtype=str).final_label.notna().any(): raise SystemExit("final labels present: not overwriting")
S = pd.read_csv("results/review_sample.csv", dtype=str); L = [x.split(" ", 2) for x in D.split("\n")]
assert [l[0] for l in L] == list(S.group_id)
S["draft_label"] = [l[1] for l in L]; S["draft_reason"] = [l[2] for l in L]; S["final_label"] = ""
S.to_csv(P, index=False); print(S.draft_label.value_counts().to_dict())
