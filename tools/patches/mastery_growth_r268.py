'''mastery_growth_r268 - R-268 C (Will 2026-12-16, his pick "Extend at same rate"):
mastery levels 41 to 72 of the nine Soulvizier masteries add Strength, Dexterity,
Intelligence, Life and Mana at the level 1 to 40 rate.

WILL'S ORDER: the question (R-268, question 3) asked whether levels 41 to 72 of "the
nine Soulvizier masteries" should add attributes, life and mana; Will picked the
option "Extend at same rate" (the option's description as the orchestrator offered
it: "Keep growing at the level 1 to 40 rate. Example: Warfare would reach 144
Strength and 2880 Life at level 72.").

HUNTING MANA (ND-C4, decided by Will): Hunting characterMana is extended to 288 at
mastery level 72 by Will, 2026-12-17, his pick "Extend to 288 (Recommended)"; 160 at
mastery level 40 is unchanged (his earlier H4 wave capped it at 160 at level 40).
[way back: delete its one SPEC line here and its one line in the gate]

THE STATE BEFORE (build108 arz 6c2f73e1): the nine mastery records (Skill_Mastery,
skillMaxLevel [72], no skillUltimateLevel) carry 35 non-zero FLOAT ladders of 40
values (Nature characterDexterity 39), so the growth stops at level 40.

WHAT THIS MODULE DOES: each of the 35 ladders in SPEC is extended to TARGET = 72
values. Nothing else changes: no other field, no other record, no dtype, no
one-value [0.0] field, no new attribute.

NAMED DEFAULTS of the orchestrator (NOT Will's decisions; way back in brackets):
  ND-C1 rule P: value(40 + k) = value(40) + value(k), k = 1..32, stored as float32.
        It is the straight line on the 24 single-step ladders and repeats the exact
        steps on the 11 patterned ones. [Rule L, v40 + v40/40 x (n - 40): one
        function here and in tools/gate_mastery_growth.py]
  ND-C2 Nature characterDexterity (39 values): levels 1..39 stay byte-equal, level
        40 = 60.0 (the value held today), then rule P (108 at 72). [Repair the
        missing 50 at level 33 instead, which changes levels 33..39]
  ND-C3 scope: only the 35 non-zero flat Str, Dex, Int, Life and Mana ladders, to
        72 (not 80); no new attributes, no percentage modifiers. [a SPEC entry]
  ND-C5 Runemaster and Neidan (max-40 masteries, not among the nine) are not
        extended.

apply() resolves each record through a lower-case name map, fails loud on any
pre-state other than the pinned one, writes with NO dtype (the existing FLOAT
field keeps its type), re-reads every write, and is idempotent (a 72-value field
equal to the rule-P result is skipped). verify() re-checks the final db.

Self test : py tools/patches/mastery_growth_r268.py --selftest <arz>
Negtest   : py tools/patches/mastery_growth_r268.py --negtest <arz>
Standalone gate (G0..G5, with its own negtest): py tools/gate_mastery_growth.py
'''
import struct
import sys

MODULE_NAME = ('R-268 C: mastery levels 41-72 grow attributes, life and mana '
               'at the level 1-40 rate (Will 2026-12-16)')

TARGET = 72
HEAD = 40
DATA_TYPE_FLOAT = 1

# The one odd-length ladder (ND-C2): 39 values today, level 40 held at level 39's.
NATURE_DEX = ('records\\skills\\nature\\drxnaturemastery.dbr', 'characterDexterity')

# The pinned level 1..40 values (1..39 for Nature Dex) of the 35 in-scope ladders,
# read from the build108 arz 6c2f73e1 (float32 values widened to Python floats) and
# cross-checked against local/b109/researcher_c/svc_b108.json at authoring time.
# One (record, field) entry per ladder: taking one out again is one entry.
SPEC = {
    'records\\skills\\warfare\\drxwarfaremastery.dbr': {
        'characterStrength': [
            2.0, 4.0, 6.0, 8.0, 10.0,
            12.0, 14.0, 16.0, 18.0, 20.0,
            22.0, 24.0, 26.0, 28.0, 30.0,
            32.0, 34.0, 36.0, 38.0, 40.0,
            42.0, 44.0, 46.0, 48.0, 50.0,
            52.0, 54.0, 56.0, 58.0, 60.0,
            62.0, 64.0, 66.0, 68.0, 70.0,
            72.0, 74.0, 76.0, 78.0, 80.0,
        ],
        'characterDexterity': [
            2.0, 4.0, 6.0, 8.0, 10.0,
            12.0, 14.0, 16.0, 18.0, 20.0,
            22.0, 24.0, 26.0, 28.0, 30.0,
            32.0, 34.0, 36.0, 38.0, 40.0,
            42.0, 44.0, 46.0, 48.0, 50.0,
            52.0, 54.0, 56.0, 58.0, 60.0,
            62.0, 64.0, 66.0, 68.0, 70.0,
            72.0, 74.0, 76.0, 78.0, 80.0,
        ],
        'characterLife': [
            40.0, 80.0, 120.0, 160.0, 200.0,
            240.0, 280.0, 320.0, 360.0, 400.0,
            440.0, 480.0, 520.0, 560.0, 600.0,
            640.0, 680.0, 720.0, 760.0, 800.0,
            840.0, 880.0, 920.0, 960.0, 1000.0,
            1040.0, 1080.0, 1120.0, 1160.0, 1200.0,
            1240.0, 1280.0, 1320.0, 1360.0, 1400.0,
            1440.0, 1480.0, 1520.0, 1560.0, 1600.0,
        ],
    },
    'records\\skills\\defensive\\drxdefensivemastery.dbr': {
        'characterStrength': [
            2.0, 4.0, 6.0, 8.0, 10.0,
            12.0, 14.0, 16.0, 18.0, 20.0,
            22.0, 24.0, 26.0, 28.0, 30.0,
            32.0, 34.0, 36.0, 38.0, 40.0,
            42.0, 44.0, 46.0, 48.0, 50.0,
            52.0, 54.0, 56.0, 58.0, 60.0,
            62.0, 64.0, 66.0, 68.0, 70.0,
            72.0, 74.0, 76.0, 78.0, 80.0,
        ],
        'characterDexterity': [
            1.0, 3.0, 4.5, 6.0, 7.5,
            9.0, 10.5, 12.0, 13.5, 15.0,
            16.5, 18.0, 19.5, 21.0, 22.5,
            24.0, 25.5, 27.0, 28.5, 30.0,
            31.5, 33.0, 34.5, 36.0, 37.5,
            39.0, 40.5, 42.0, 43.5, 45.0,
            46.5, 48.0, 49.5, 51.0, 52.5,
            54.0, 55.5, 57.0, 58.5, 60.0,
        ],
        'characterLife': [
            50.0, 100.0, 150.0, 200.0, 250.0,
            300.0, 350.0, 400.0, 450.0, 500.0,
            550.0, 600.0, 650.0, 700.0, 750.0,
            800.0, 850.0, 900.0, 950.0, 1000.0,
            1050.0, 1100.0, 1150.0, 1200.0, 1250.0,
            1300.0, 1350.0, 1400.0, 1450.0, 1500.0,
            1550.0, 1600.0, 1650.0, 1700.0, 1750.0,
            1800.0, 1850.0, 1900.0, 1950.0, 2000.0,
        ],
    },
    'records\\skills\\earth\\drxearthmastery.dbr': {
        'characterDexterity': [
            1.0, 3.0, 4.0, 6.0, 7.0,
            9.0, 10.0, 12.0, 13.0, 15.0,
            16.0, 18.0, 19.0, 21.0, 22.0,
            24.0, 25.0, 27.0, 28.0, 30.0,
            31.0, 33.0, 34.0, 36.0, 37.0,
            39.0, 40.0, 42.0, 43.0, 45.0,
            46.0, 48.0, 50.0, 51.0, 53.0,
            54.0, 56.0, 57.0, 59.0, 60.0,
        ],
        'characterIntelligence': [
            3.0, 6.0, 9.0, 12.0, 15.0,
            18.0, 21.0, 24.0, 27.0, 30.0,
            33.0, 36.0, 39.0, 42.0, 45.0,
            48.0, 51.0, 54.0, 57.0, 60.0,
            63.0, 66.0, 69.0, 72.0, 75.0,
            78.0, 81.0, 84.0, 87.0, 90.0,
            93.0, 96.0, 99.0, 102.0, 105.0,
            108.0, 111.0, 114.0, 117.0, 120.0,
        ],
        'characterLife': [
            28.0, 56.0, 84.0, 112.0, 140.0,
            168.0, 196.0, 224.0, 252.0, 280.0,
            308.0, 336.0, 364.0, 392.0, 420.0,
            448.0, 476.0, 504.0, 532.0, 560.0,
            588.0, 616.0, 644.0, 672.0, 700.0,
            728.0, 756.0, 784.0, 812.0, 840.0,
            868.0, 896.0, 924.0, 952.0, 980.0,
            1008.0, 1036.0, 1064.0, 1092.0, 1120.0,
        ],
        'characterMana': [
            12.0, 24.0, 36.0, 48.0, 60.0,
            72.0, 84.0, 96.0, 108.0, 120.0,
            132.0, 144.0, 156.0, 168.0, 180.0,
            192.0, 204.0, 216.0, 228.0, 240.0,
            252.0, 264.0, 276.0, 288.0, 300.0,
            312.0, 324.0, 336.0, 348.0, 360.0,
            372.0, 384.0, 396.0, 408.0, 420.0,
            432.0, 444.0, 456.0, 468.0, 480.0,
        ],
    },
    'records\\skills\\storm\\drxstormmastery.dbr': {
        'characterDexterity': [
            1.0, 2.0, 3.0, 4.0, 5.0,
            6.0, 7.0, 8.0, 9.0, 10.0,
            11.0, 12.0, 13.0, 14.0, 15.0,
            16.0, 17.0, 18.0, 19.0, 20.0,
            21.0, 22.0, 23.0, 24.0, 25.0,
            26.0, 27.0, 28.0, 29.0, 30.0,
            31.0, 32.0, 33.0, 34.0, 35.0,
            36.0, 37.0, 38.0, 39.0, 40.0,
        ],
        'characterIntelligence': [
            3.0, 6.0, 9.0, 12.0, 15.0,
            18.0, 21.0, 24.0, 27.0, 30.0,
            33.0, 36.0, 39.0, 42.0, 45.0,
            48.0, 51.0, 54.0, 57.0, 60.0,
            63.0, 66.0, 69.0, 72.0, 75.0,
            78.0, 81.0, 84.0, 87.0, 90.0,
            93.0, 96.0, 99.0, 102.0, 105.0,
            108.0, 111.0, 114.0, 117.0, 120.0,
        ],
        'characterLife': [
            22.5, 45.0, 67.5, 90.0, 112.5,
            135.0, 157.5, 180.0, 202.5, 225.0,
            247.5, 270.0, 292.5, 315.0, 337.5,
            360.0, 382.5, 405.0, 427.5, 450.0,
            472.5, 495.0, 517.5, 540.0, 562.5,
            585.0, 607.5, 630.0, 652.5, 675.0,
            697.5, 720.0, 742.5, 765.0, 787.5,
            810.0, 832.5, 855.0, 877.5, 900.0,
        ],
        'characterMana': [
            22.0, 44.0, 66.0, 88.0, 110.0,
            132.0, 154.0, 176.0, 198.0, 220.0,
            242.0, 264.0, 286.0, 308.0, 330.0,
            352.0, 374.0, 396.0, 418.0, 440.0,
            462.0, 484.0, 506.0, 528.0, 550.0,
            572.0, 594.0, 616.0, 638.0, 660.0,
            682.0, 704.0, 726.0, 748.0, 770.0,
            792.0, 814.0, 836.0, 858.0, 880.0,
        ],
    },
    'records\\skills\\stealth\\drxstealthmastery.dbr': {
        'characterStrength': [
            1.7999999523162842, 2.5999999046325684, 4.400000095367432, 6.199999809265137, 8.0,
            8.800000190734863, 10.600000381469727, 12.399999618530273, 14.199999809265137, 15.0,
            16.799999237060547, 18.600000381469727, 20.399999618530273, 21.200000762939453, 23.0,
            24.799999237060547, 26.600000381469727, 27.399999618530273, 29.200000762939453, 31.0,
            32.79999923706055, 33.599998474121094, 35.400001525878906, 37.20000076293945, 39.0,
            39.79999923706055, 41.599998474121094, 43.400001525878906, 45.20000076293945, 46.0,
            47.79999923706055, 49.599998474121094, 51.400001525878906, 53.20000076293945, 54.0,
            55.79999923706055, 57.599998474121094, 59.400001525878906, 60.20000076293945, 62.0,
        ],
        'characterDexterity': [
            2.0, 5.0, 7.0, 10.0, 12.0,
            15.0, 17.0, 20.0, 22.0, 25.0,
            27.0, 30.0, 32.0, 35.0, 37.0,
            40.0, 42.0, 45.0, 47.0, 50.0,
            52.0, 55.0, 57.0, 60.0, 62.0,
            65.0, 67.0, 70.0, 72.0, 75.0,
            77.0, 80.0, 83.0, 85.0, 88.0,
            90.0, 93.0, 95.0, 98.0, 100.0,
        ],
        'characterIntelligence': [
            1.2000000476837158, 2.4000000953674316, 3.5999999046325684, 5.800000190734863, 7.0,
            8.199999809265137, 10.399999618530273, 11.600000381469727, 12.800000190734863, 15.0,
            16.200000762939453, 17.399999618530273, 19.600000381469727, 20.799999237060547, 22.0,
            24.200000762939453, 25.399999618530273, 26.600000381469727, 27.799999237060547, 30.0,
            31.200000762939453, 32.400001525878906, 34.599998474121094, 35.79999923706055, 37.0,
            39.20000076293945, 40.400001525878906, 41.599998474121094, 43.79999923706055, 45.0,
            46.20000076293945, 48.400001525878906, 49.599998474121094, 50.79999923706055, 52.0,
            54.20000076293945, 55.400001525878906, 56.599998474121094, 58.79999923706055, 60.0,
        ],
        'characterLife': [
            30.0, 60.0, 90.0, 120.0, 150.0,
            180.0, 210.0, 240.0, 270.0, 300.0,
            330.0, 360.0, 390.0, 420.0, 450.0,
            480.0, 510.0, 540.0, 570.0, 600.0,
            630.0, 660.0, 690.0, 720.0, 750.0,
            780.0, 810.0, 840.0, 870.0, 900.0,
            930.0, 960.0, 990.0, 1020.0, 1050.0,
            1080.0, 1110.0, 1140.0, 1170.0, 1200.0,
        ],
        'characterMana': [
            10.0, 20.0, 30.0, 40.0, 50.0,
            60.0, 70.0, 80.0, 90.0, 100.0,
            110.0, 120.0, 130.0, 140.0, 150.0,
            160.0, 170.0, 180.0, 190.0, 200.0,
            210.0, 220.0, 230.0, 240.0, 250.0,
            260.0, 270.0, 280.0, 290.0, 300.0,
            310.0, 320.0, 330.0, 340.0, 350.0,
            360.0, 370.0, 380.0, 390.0, 400.0,
        ],
    },
    'records\\skills\\hunting\\drxhuntingmastery.dbr': {
        'characterStrength': [
            2.0, 3.0, 5.0, 7.0, 9.0,
            10.0, 12.0, 14.0, 16.0, 17.0,
            19.0, 21.0, 23.0, 24.0, 26.0,
            28.0, 30.0, 31.0, 33.0, 35.0,
            37.0, 38.0, 40.0, 42.0, 44.0,
            45.0, 47.0, 49.0, 51.0, 52.0,
            54.0, 56.0, 58.0, 60.0, 61.0,
            63.0, 65.0, 67.0, 68.0, 70.0,
        ],
        'characterDexterity': [
            2.0, 5.0, 7.0, 10.0, 12.0,
            15.0, 17.0, 20.0, 22.0, 25.0,
            27.0, 30.0, 32.0, 35.0, 37.0,
            40.0, 42.0, 45.0, 47.0, 50.0,
            52.0, 55.0, 57.0, 60.0, 62.0,
            65.0, 67.0, 70.0, 72.0, 75.0,
            77.0, 80.0, 83.0, 85.0, 88.0,
            90.0, 93.0, 95.0, 98.0, 100.0,
        ],
        'characterLife': [
            32.5, 65.0, 97.5, 130.0, 162.5,
            195.0, 227.5, 260.0, 292.5, 325.0,
            357.5, 390.0, 422.5, 455.0, 487.5,
            520.0, 552.5, 585.0, 617.5, 650.0,
            682.5, 715.0, 747.5, 780.0, 812.5,
            845.0, 877.5, 910.0, 942.5, 975.0,
            1007.5, 1040.0, 1072.5, 1105.0, 1137.5,
            1170.0, 1202.5, 1235.0, 1267.5, 1300.0,
        ],
        'characterMana': [
            4.0, 8.0, 12.0, 16.0, 20.0,
            24.0, 28.0, 32.0, 36.0, 40.0,
            44.0, 48.0, 52.0, 56.0, 60.0,
            64.0, 68.0, 72.0, 76.0, 80.0,
            84.0, 88.0, 92.0, 96.0, 100.0,
            104.0, 108.0, 112.0, 116.0, 120.0,
            124.0, 128.0, 132.0, 136.0, 140.0,
            144.0, 148.0, 152.0, 156.0, 160.0,
        ],
    },
    'records\\skills\\nature\\drxnaturemastery.dbr': {
        'characterDexterity': [
            1.0, 3.0, 4.0, 6.0, 7.0,
            9.0, 10.0, 12.0, 13.0, 15.0,
            16.0, 18.0, 19.0, 21.0, 22.0,
            24.0, 25.0, 27.0, 28.0, 30.0,
            31.0, 33.0, 34.0, 36.0, 37.0,
            39.0, 40.0, 42.0, 43.0, 45.0,
            46.0, 48.0, 51.0, 53.0, 54.0,
            56.0, 57.0, 59.0, 60.0,
        ],
        'characterIntelligence': [
            2.0, 5.0, 7.0, 10.0, 12.0,
            15.0, 17.0, 20.0, 22.0, 25.0,
            27.0, 30.0, 32.0, 35.0, 37.0,
            40.0, 42.0, 45.0, 47.0, 50.0,
            52.0, 55.0, 57.0, 60.0, 62.0,
            65.0, 67.0, 70.0, 72.0, 75.0,
            77.0, 80.0, 82.0, 85.0, 88.0,
            90.0, 93.0, 95.0, 98.0, 100.0,
        ],
        'characterLife': [
            20.0, 40.0, 60.0, 80.0, 100.0,
            120.0, 140.0, 160.0, 180.0, 200.0,
            220.0, 240.0, 260.0, 280.0, 300.0,
            320.0, 340.0, 360.0, 380.0, 400.0,
            420.0, 440.0, 460.0, 480.0, 500.0,
            520.0, 540.0, 560.0, 580.0, 600.0,
            620.0, 640.0, 660.0, 680.0, 700.0,
            720.0, 740.0, 760.0, 780.0, 800.0,
        ],
        'characterMana': [
            16.0, 32.0, 48.0, 64.0, 80.0,
            96.0, 112.0, 128.0, 144.0, 160.0,
            176.0, 192.0, 208.0, 224.0, 240.0,
            256.0, 272.0, 288.0, 304.0, 320.0,
            336.0, 352.0, 368.0, 384.0, 400.0,
            416.0, 432.0, 448.0, 464.0, 480.0,
            496.0, 512.0, 528.0, 544.0, 560.0,
            576.0, 592.0, 608.0, 624.0, 640.0,
        ],
    },
    'records\\skills\\spirit\\drxspiritmastery.dbr': {
        'characterDexterity': [
            1.0, 3.0, 4.0, 6.0, 7.0,
            9.0, 10.0, 12.0, 13.0, 15.0,
            16.0, 18.0, 19.0, 21.0, 22.0,
            24.0, 25.0, 27.0, 28.0, 30.0,
            31.0, 33.0, 34.0, 36.0, 37.0,
            39.0, 40.0, 42.0, 43.0, 45.0,
            46.0, 48.0, 50.0, 51.0, 53.0,
            54.0, 56.0, 57.0, 59.0, 60.0,
        ],
        'characterIntelligence': [
            3.0, 6.0, 9.0, 12.0, 15.0,
            18.0, 21.0, 24.0, 27.0, 30.0,
            33.0, 36.0, 39.0, 42.0, 45.0,
            48.0, 51.0, 54.0, 57.0, 60.0,
            63.0, 66.0, 69.0, 72.0, 75.0,
            78.0, 81.0, 84.0, 87.0, 90.0,
            93.0, 96.0, 99.0, 102.0, 105.0,
            108.0, 111.0, 114.0, 117.0, 120.0,
        ],
        'characterLife': [
            20.0, 40.0, 60.0, 80.0, 100.0,
            120.0, 140.0, 160.0, 180.0, 200.0,
            220.0, 240.0, 260.0, 280.0, 300.0,
            320.0, 340.0, 360.0, 380.0, 400.0,
            420.0, 440.0, 460.0, 480.0, 500.0,
            520.0, 540.0, 560.0, 580.0, 600.0,
            620.0, 640.0, 660.0, 680.0, 700.0,
            720.0, 740.0, 760.0, 780.0, 800.0,
        ],
        'characterMana': [
            8.0, 16.0, 24.0, 32.0, 40.0,
            48.0, 56.0, 64.0, 72.0, 80.0,
            88.0, 96.0, 104.0, 112.0, 120.0,
            128.0, 136.0, 144.0, 152.0, 160.0,
            168.0, 176.0, 184.0, 192.0, 200.0,
            208.0, 216.0, 224.0, 232.0, 240.0,
            248.0, 256.0, 264.0, 272.0, 280.0,
            288.0, 296.0, 304.0, 312.0, 320.0,
        ],
    },
    'records\\xpack\\skills\\dream\\drxdreammastery.dbr': {
        'characterStrength': [
            2.0, 4.0, 6.0, 8.0, 10.0,
            12.0, 14.0, 16.0, 18.0, 20.0,
            22.0, 24.0, 26.0, 28.0, 30.0,
            32.0, 34.0, 36.0, 38.0, 40.0,
            42.0, 44.0, 46.0, 48.0, 50.0,
            52.0, 54.0, 56.0, 58.0, 60.0,
            62.0, 64.0, 66.0, 68.0, 70.0,
            72.0, 74.0, 76.0, 78.0, 80.0,
        ],
        'characterIntelligence': [
            2.0, 3.0, 5.0, 7.0, 9.0,
            10.0, 12.0, 14.0, 16.0, 17.0,
            19.0, 21.0, 23.0, 24.0, 26.0,
            28.0, 30.0, 31.0, 33.0, 35.0,
            37.0, 38.0, 40.0, 42.0, 44.0,
            45.0, 47.0, 49.0, 51.0, 52.0,
            54.0, 56.0, 58.0, 60.0, 61.0,
            63.0, 65.0, 67.0, 68.0, 70.0,
        ],
        'characterLife': [
            35.0, 70.0, 105.0, 140.0, 175.0,
            210.0, 245.0, 280.0, 315.0, 350.0,
            385.0, 420.0, 455.0, 490.0, 525.0,
            560.0, 595.0, 630.0, 665.0, 700.0,
            735.0, 770.0, 805.0, 840.0, 875.0,
            910.0, 945.0, 980.0, 1015.0, 1050.0,
            1085.0, 1120.0, 1155.0, 1190.0, 1225.0,
            1260.0, 1295.0, 1330.0, 1365.0, 1400.0,
        ],
        'characterMana': [
            8.0, 16.0, 24.0, 32.0, 40.0,
            48.0, 56.0, 64.0, 72.0, 80.0,
            88.0, 96.0, 104.0, 112.0, 120.0,
            128.0, 136.0, 144.0, 152.0, 160.0,
            168.0, 176.0, 184.0, 192.0, 200.0,
            208.0, 216.0, 224.0, 232.0, 240.0,
            248.0, 256.0, 264.0, 272.0, 280.0,
            288.0, 296.0, 304.0, 312.0, 320.0,
        ],
    },
}

LABELS = {
    'records\\skills\\warfare\\drxwarfaremastery.dbr': 'Warfare',
    'records\\skills\\defensive\\drxdefensivemastery.dbr': 'Defense',
    'records\\skills\\earth\\drxearthmastery.dbr': 'Earth',
    'records\\skills\\storm\\drxstormmastery.dbr': 'Storm',
    'records\\skills\\stealth\\drxstealthmastery.dbr': 'Occult',
    'records\\skills\\hunting\\drxhuntingmastery.dbr': 'Hunting',
    'records\\skills\\nature\\drxnaturemastery.dbr': 'Nature',
    'records\\skills\\spirit\\drxspiritmastery.dbr': 'Spirit',
    'records\\xpack\\skills\\dream\\drxdreammastery.dbr': 'Dream',
}

_SHORT = {'characterStrength': 'Str', 'characterDexterity': 'Dex',
          'characterIntelligence': 'Int', 'characterLife': 'Life',
          'characterMana': 'Mana'}


def f32(x):
    return struct.unpack('<f', struct.pack('<f', float(x)))[0]


def _b(x):
    return struct.pack('<f', float(x))


def expected_len_now(rec, field):
    return len(SPEC[rec][field])


def head40(rec, field):
    """The level 1..40 head: the pin, plus Nature Dex's level-40 hold (ND-C2)."""
    v = [float(x) for x in SPEC[rec][field]]
    if (rec, field) == NATURE_DEX:
        v = v + [v[38]]
    if len(v) != HEAD:
        raise SystemExit('mastery_growth_r268: %s %s head has %d values, not %d'
                         % (rec, field, len(v), HEAD))
    return v


def extended(rec, field):
    """Rule P (ND-C1): value(40 + k) = value(40) + value(k), k = 1..32, float32."""
    h = head40(rec, field)
    return h + [f32(h[HEAD - 1] + h[k]) for k in range(TARGET - HEAD)]


def _name_map(db):
    return {n.lower(): n for n in db.record_names()}


def _resolve(db, nmap, rec):
    name = nmap.get(rec.lower())
    if name is None or db.get_fields(name) is None:
        raise SystemExit('mastery_growth_r268: STOP: mastery record %s is missing' % rec)
    return name


def _field_key(fields, field):
    keys = [k for k in fields if k == field or k.split('###')[0] == field]
    return keys[0] if keys else None


def _check_record(db, name, rec):
    ff = db.get_fields(name)
    cls = ff.get('Class')
    if cls is None or list(cls.values) != ['Skill_Mastery']:
        raise SystemExit('mastery_growth_r268: STOP: %s Class is %r, not Skill_Mastery'
                         % (rec, None if cls is None else cls.values))
    ml = ff.get('skillMaxLevel')
    if ml is None or list(ml.values) != [TARGET]:
        raise SystemExit('mastery_growth_r268: STOP: %s skillMaxLevel is %r, not [%d]'
                         % (rec, None if ml is None else ml.values, TARGET))
    if _field_key(ff, 'skillUltimateLevel') is not None:
        raise SystemExit('mastery_growth_r268: STOP: %s carries skillUltimateLevel' % rec)
    return ff


def apply(db, tags):
    print('\n=== %s ===' % MODULE_NAME)
    nmap = _name_map(db)
    written = skipped = 0
    for rec, fields in SPEC.items():
        name = _resolve(db, nmap, rec)
        ff = _check_record(db, name, rec)
        for field in fields:
            key = _field_key(ff, field)
            if key is None:
                raise SystemExit('mastery_growth_r268: STOP: %s has no %s' % (rec, field))
            tf = ff[key]
            if tf.dtype != DATA_TYPE_FLOAT:
                raise SystemExit('mastery_growth_r268: STOP: %s %s dtype %s, not FLOAT'
                                 % (rec, field, tf.dtype))
            cur = list(tf.values)
            new = extended(rec, field)
            if len(cur) == expected_len_now(rec, field):
                pin = SPEC[rec][field]
                if [_b(x) for x in cur] != [_b(x) for x in pin]:
                    bad = [i + 1 for i, (a, p) in enumerate(zip(cur, pin)) if _b(a) != _b(p)]
                    raise SystemExit('mastery_growth_r268: STOP: %s %s level(s) %s differ '
                                     'from the build108 pin' % (rec, field, bad[:8]))
                db.set_field(name, field, new)          # NO dtype: the FLOAT field keeps it
                back = db.get_fields(name)[_field_key(db.get_fields(name), field)]
                if back.dtype != DATA_TYPE_FLOAT or [_b(x) for x in back.values] != [_b(x) for x in new]:
                    raise SystemExit('mastery_growth_r268: STOP: re-read of %s %s after the '
                                     'write does not match' % (rec, field))
                written += 1
            elif len(cur) == TARGET:
                if [_b(x) for x in cur] != [_b(x) for x in new]:
                    raise SystemExit('mastery_growth_r268: STOP: %s %s already has %d values '
                                     'but they are not the rule-P result' % (rec, field, TARGET))
                skipped += 1
            else:
                raise SystemExit('mastery_growth_r268: STOP: %s %s has %d values; expected %d '
                                 '(the build108 pin) or %d (already extended by rule P)'
                                 % (rec, field, len(cur), expected_len_now(rec, field), TARGET))
        print('  %-8s ' % LABELS[rec] + ', '.join(
            '%s %g -> %g' % (_SHORT[f], extended(rec, f)[HEAD - 1], extended(rec, f)[TARGET - 1])
            for f in fields) + '  (level 40 -> level 72)')
    print('  %d ladder(s) extended to %d values, %d already extended (no-op)'
          % (written, TARGET, skipped))
    return written


def verify(db, tags):
    print('\n=== verify %s ===' % MODULE_NAME)
    nmap = _name_map(db)
    errs = []
    for rec, fields in SPEC.items():
        name = _resolve(db, nmap, rec)
        ff = _check_record(db, name, rec)
        for field in fields:
            key = _field_key(ff, field)
            if key is None:
                errs.append('%s %s missing' % (rec, field))
                continue
            tf = ff[key]
            v = list(tf.values)
            if tf.dtype != DATA_TYPE_FLOAT:
                errs.append('%s %s dtype %s, not FLOAT' % (rec, field, tf.dtype))
            if len(v) != TARGET:
                errs.append('%s %s has %d values, not %d' % (rec, field, len(v), TARGET))
                continue
            h = head40(rec, field)
            if [_b(x) for x in v[:HEAD]] != [_b(x) for x in h]:
                errs.append('%s %s levels 1..40 differ from the pin (plus the Nature hold)'
                            % (rec, field))
            exp = extended(rec, field)
            bad = [i + 1 for i in range(HEAD, TARGET) if abs(v[i] - exp[i]) > 1e-4]
            if bad:
                errs.append('%s %s levels %s differ from rule P' % (rec, field, bad[:8]))
            fall = [i + 1 for i in range(1, TARGET) if v[i] < v[i - 1]]
            if fall:
                errs.append('%s %s falls at level(s) %s' % (rec, field, fall[:8]))
    if errs:
        for e in errs:
            print('  FAIL:', e)
        raise SystemExit('mastery_growth_r268 verify: %d finding(s); first: %s'
                         % (len(errs), errs[0]))
    print('  PASS: %d ladders on %d masteries are %d long, head = pin, tail = rule P, '
          'never falling, FLOAT' % (sum(len(f) for f in SPEC.values()), len(SPEC), TARGET))
    return 0


# ------------------------------------------------------------------ self tests
def _load(arz):
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from arz_patcher import ArzDatabase
    return ArzDatabase.from_arz(Path(arz))


def _selftest(arz):
    db = _load(arz)
    n1 = apply(db, {})
    mod1 = set(db._modified)
    verify(db, {})
    db._modified.clear()
    n2 = apply(db, {})
    verify(db, {})
    ok = (n1 == 35 and n2 == 0 and not db._modified and len(mod1) == 9)
    print('SELFTEST: first apply wrote %d ladders on %d records; second apply wrote %d, '
          'touched %d records -> %s' % (n1, len(mod1), n2, len(db._modified),
                                        'PASS' if ok else 'FAIL'))
    return 0 if ok else 1


def _negtest(arz):
    import copy
    db = _load(arz)
    apply(db, {})
    verify(db, {})
    nmap = _name_map(db)
    W = 'records\\skills\\warfare\\drxwarfaremastery.dbr'
    O = 'records\\skills\\stealth\\drxstealthmastery.dbr'
    E = 'records\\skills\\earth\\drxearthmastery.dbr'

    def tf(rec, field):
        ff = db.get_fields(nmap[rec.lower()])
        return ff[_field_key(ff, field)]

    def trunc40(): tf(W, 'characterStrength').values = tf(W, 'characterStrength').values[:40]
    def trunc50(): tf(W, 'characterStrength').values = tf(W, 'characterStrength').values[:50]
    def occ60(): tf(O, 'characterLife').values[60] -= 1.0
    def nomax():  db.get_fields(nmap[E.lower()])['skillMaxLevel'].values = [40]

    plants = [  # (name, plant, function that must SystemExit)
        ('Warfare Str truncated to 40 -> verify', trunc40, verify),
        ('Occult Life element 60 minus 1 -> verify', occ60, verify),
        ('Occult Life element 60 minus 1 -> apply (72 values, not rule P)', occ60, apply),
        ('Warfare Str truncated to 50 -> apply (other length)', trunc50, apply),
        ('Earth skillMaxLevel [40] -> apply', nomax, apply),
    ]
    fails = 0
    for label, plant, fn in plants:
        recs = [nmap[r.lower()] for r in (W, O, E)]
        backup = {r: copy.deepcopy(db.get_fields(r)) for r in recs}
        plant()
        try:
            fn(db, {})
            print('NEGTEST %-62s FAIL (no SystemExit)' % label)
            fails += 1
        except SystemExit as e:
            print('NEGTEST %-62s RED as planted: %s' % (label, e))
        for r in recs:
            db._decoded_cache[r] = backup[r]
    verify(db, {})
    # A fresh build108 db with one head value off the pin must stop apply.
    db2 = _load(arz)
    ff = db2.get_fields(_name_map(db2)[E.lower()])
    ff[_field_key(ff, 'characterMana')].values[3] += 1.0
    try:
        apply(db2, {})
        print('NEGTEST %-62s FAIL (no SystemExit)' % 'Earth Mana[3]+1 on build108 -> apply')
        fails += 1
    except SystemExit as e:
        print('NEGTEST %-62s RED as planted: %s' % ('Earth Mana[3]+1 on build108 -> apply', e))
    print('NEGTEST RESULT: %s' % ('PASS' if not fails else 'FAIL (%d)' % fails))
    return 0 if not fails else 1


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == '--selftest':
        raise SystemExit(_selftest(a[1]))
    if len(a) == 2 and a[0] == '--negtest':
        raise SystemExit(_negtest(a[1]))
    print(__doc__)
    raise SystemExit(2)
