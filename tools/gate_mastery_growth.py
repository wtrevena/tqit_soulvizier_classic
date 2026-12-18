"""MASTERY GROWTH GATE (build109, R-268 C; Will 2026-12-16, his pick "Extend at same rate").

Pins the R-268 C change on the FINAL arz: the nine Soulvizier masteries keep adding
Strength, Dexterity, Intelligence, Life and Mana from mastery level 41 to 72 at the
level 1 to 40 rate (tools/patches/mastery_growth_r268.py). Needs no Resources and no
base arz, so it runs in every build layout.

THE 35 IN-SCOPE LADDERS are the SPEC_PIN table below (one line per ladder, the
build108 6c2f73e1 values as little-endian float32 bytes in hex; Nature
characterDexterity has 39 values). Taking one ladder out again is one line here and
one entry in the module's SPEC. Hunting characterMana (ND-C4) is extended to 288 at
mastery level 72 by Will, 2026-12-17, his pick "Extend to 288 (Recommended)"; 160 at
mastery level 40 is unchanged.

RULE P (ND-C1, a named default of the orchestrator, not Will's decision):
value(40 + k) = value(40) + value(k), k = 1..32, stored as float32. Nature
characterDexterity holds level 40 at level 39's value (ND-C2). The expected tail is
computed ONLY from the PINNED build108 head, never from the current head, so a head
defect turns G2 RED and not G3.

ARMS
  G0 BINDING  malepc01 and femalepc01 skillTree1..8 and skillTree10 resolve through
              skillName1 to exactly the nine records, each with skillMaxLevel [72]
              (the only arm that walks the trees).
  G1 LENGTH   every in-scope ladder has len >= max(skillMaxLevel, skillUltimateLevel
              or 0), which is 72 today. G1 alone reports length.
  G2 HEAD     levels 1..min(len, 40) equal the pin (1..39 for Nature Dex) as float32
              bytes, and Nature Dex level 40 equals the pinned level 39 when it exists.
  G3 TAIL     levels 41..len equal rule P from the pinned head as float32 bytes, and
              the tail never falls (level 41 is compared with the pinned level 40).
  G4 DTYPE    FLOAT on all 35 (reads the dtype only).
  G5 SCOPE    a sha256 per record, pinned from build108: the nine records over every
              OTHER field, and in full: Runemaster and Neidan (both also asserted
              skillMaxLevel [40]), the eight max-40 twins records\\skills\\skills\\*\\
              drx*mastery.dbr, and records\\skills\\scroll skills\\masteries\\earth\\
              skills\\drxearthmastery.dbr.
G1..G5 read the records from the pinned path list, never through the trees. G2 and G3
compare struct.pack('<f', float(x)) of the DECODED values, so a dtype flip alone trips
G4 only.

CONTROL: the unmodified build108 arz is RED on exactly G1 and G5: 35 G1 findings and
one G5 finding, which names records\\skills\\earth\\drxearthmastery.dbr (its build108
sha256 dd3ccf223b9d6b24032b4300de0619258b0a68ee149a6df681a8ad433a6a9cc0; the Earth
speed fix of R-269 re-pinned that record in build109, BL-R269-DEBT-1).

usage:
  validate : py tools/gate_mastery_growth.py <arz>
  negtest  : py tools/gate_mastery_growth.py --negtest <arz> [tmpdir]
             (<arz> = a build with R-268 C applied; plants are made in memory on
              deep copies of the planted records and restored; tmpdir is accepted
              and not needed)
  control  : py tools/gate_mastery_growth.py --control <build108 arz>
             (exit 0 iff RED on exactly G1 and G5: 35 G1 findings and one G5
              finding naming drxearthmastery.dbr with build108 sha256 dd3ccf22...)
exit codes: 0 = PASS, 1 = FAIL, 2 = usage or load error.
"""
import copy
import hashlib
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from arz_patcher import ArzDatabase, DATA_TYPE_FLOAT, DATA_TYPE_INT, DATA_TYPE_STRING  # noqa: E402

HEAD = 40
RULE_P_MAX = 72            # rule P defines levels 41..72 (k = 1..32)
ARMS = ('G0', 'G1', 'G2', 'G3', 'G4', 'G5')

NATURE_DEX = ('records\\skills\\nature\\drxnaturemastery.dbr', 'characterDexterity')

# tree slot -> the mastery record its skillName1 must name (PC skillTree1..8, 10).
TREE_SLOTS = {
    1: 'records\\skills\\warfare\\drxwarfaremastery.dbr',
    2: 'records\\skills\\defensive\\drxdefensivemastery.dbr',
    3: 'records\\skills\\earth\\drxearthmastery.dbr',
    4: 'records\\skills\\storm\\drxstormmastery.dbr',
    5: 'records\\skills\\stealth\\drxstealthmastery.dbr',
    6: 'records\\skills\\hunting\\drxhuntingmastery.dbr',
    7: 'records\\skills\\nature\\drxnaturemastery.dbr',
    8: 'records\\skills\\spirit\\drxspiritmastery.dbr',
    10: 'records\\xpack\\skills\\dream\\drxdreammastery.dbr',
}
LABELS = dict(zip(TREE_SLOTS.values(), ('Warfare', 'Defense', 'Earth', 'Storm', 'Occult',
                                         'Hunting', 'Nature', 'Spirit', 'Dream')))
PC_RECORDS = ('records\\xpack\\creatures\\pc\\malepc01.dbr',
              'records\\xpack\\creatures\\pc\\femalepc01.dbr')
MAX40 = ('records\\xpack2\\skills\\runemaster\\runemaster_mastery.dbr',
         'records\\xpack4\\skills\\neidan\\neidanmastery.dbr')

# build108 6c2f73e1: the 35 in-scope ladders, '<Nf' float32 bytes in hex.
SPEC_PIN = {
    'records\\skills\\warfare\\drxwarfaremastery.dbr': {
        'characterStrength': '00000040000080400000c0400000004100002041000040410000604100008041000090410000a0410000b0410000c0410000d0410000e0410000f0410000004200000842000010420000184200002042000028420000304200003842000040420000484200005042000058420000604200006842000070420000784200008042000084420000884200008c4200009042000094420000984200009c420000a042',
        'characterDexterity': '00000040000080400000c0400000004100002041000040410000604100008041000090410000a0410000b0410000c0410000d0410000e0410000f0410000004200000842000010420000184200002042000028420000304200003842000040420000484200005042000058420000604200006842000070420000784200008042000084420000884200008c4200009042000094420000984200009c420000a042',
        'characterLife': '000020420000a0420000f04200002043000048430000704300008c430000a0430000b4430000c8430000dc430000f0430000024400000c44000016440000204400002a440000344400003e44000048440000524400005c44000066440000704400007a44000082440000874400008c44000091440000964400009b440000a0440000a5440000aa440000af440000b4440000b9440000be440000c3440000c844',
    },
    'records\\skills\\defensive\\drxdefensivemastery.dbr': {
        'characterStrength': '00000040000080400000c0400000004100002041000040410000604100008041000090410000a0410000b0410000c0410000d0410000e0410000f0410000004200000842000010420000184200002042000028420000304200003842000040420000484200005042000058420000604200006842000070420000784200008042000084420000884200008c4200009042000094420000984200009c420000a042',
        'characterDexterity': '0000803f00004040000090400000c0400000f0400000104100002841000040410000584100007041000084410000904100009c410000a8410000b4410000c0410000cc410000d8410000e4410000f0410000fc410000044200000a42000010420000164200001c42000022420000284200002e420000344200003a42000040420000464200004c42000052420000584200005e420000644200006a4200007042',
        'characterLife': '000048420000c842000016430000484300007a43000096430000af430000c8430000e1430000fa4300800944000016440080224400002f4400803b4400004844008054440000614400806d4400007a44004083440080894400c08f440000964400409c440080a24400c0a8440000af440040b5440080bb4400c0c1440000c8440040ce440080d44400c0da440000e1440040e7440080ed4400c0f3440000fa44',
    },
    'records\\skills\\earth\\drxearthmastery.dbr': {
        'characterDexterity': '0000803f00004040000080400000c0400000e04000001041000020410000404100005041000070410000804100009041000098410000a8410000b0410000c0410000c8410000d8410000e0410000f0410000f8410000044200000842000010420000144200001c42000020420000284200002c420000344200003842000040420000484200004c420000544200005842000060420000644200006c4200007042',
        'characterIntelligence': '000040400000c040000010410000404100007041000090410000a8410000c0410000d8410000f041000004420000104200001c4200002842000034420000404200004c4200005842000064420000704200007c420000844200008a42000090420000964200009c420000a2420000a8420000ae420000b4420000ba420000c0420000c6420000cc420000d2420000d8420000de420000e4420000ea420000f042',
        'characterLife': '0000e041000060420000a8420000e04200000c4300002843000044430000604300007c4300008c4300009a430000a8430000b6430000c4430000d2430000e0430000ee430000fc430000054400000c440000134400001a44000021440000284400002f440000364400003d440000444400004b440000524400005944000060440000674400006e440000754400007c4400808144000085440080884400008c44',
        'characterMana': '000040410000c041000010420000404200007042000090420000a8420000c0420000d8420000f042000004430000104300001c4300002843000034430000404300004c4300005843000064430000704300007c430000844300008a43000090430000964300009c430000a2430000a8430000ae430000b4430000ba430000c0430000c6430000cc430000d2430000d8430000de430000e4430000ea430000f043',
    },
    'records\\skills\\storm\\drxstormmastery.dbr': {
        'characterDexterity': '0000803f0000004000004040000080400000a0400000c0400000e0400000004100001041000020410000304100004041000050410000604100007041000080410000884100009041000098410000a0410000a8410000b0410000b8410000c0410000c8410000d0410000d8410000e0410000e8410000f0410000f84100000042000004420000084200000c4200001042000014420000184200001c4200002042',
        'characterIntelligence': '000040400000c040000010410000404100007041000090410000a8410000c0410000d8410000f041000004420000104200001c4200002842000034420000404200004c4200005842000064420000704200007c420000844200008a42000090420000964200009c420000a2420000a8420000ae420000b4420000ba420000c0420000c6420000cc420000d2420000d8420000de420000e4420000ea420000f042',
        'characterLife': '0000b44100003442000087420000b4420000e1420000074300801d430000344300804a430000614300807743000087430040924300809d4300c0a8430000b4430040bf430080ca4300c0d5430000e1430040ec430080f743006001440000074400a00c440040124400e0174400801d440020234400c0284400602e440000344400a0394400403f4400e0444400804a440020504400c0554400605b4400006144',
        'characterMana': '0000b04100003042000084420000b0420000dc420000044300001a43000030430000464300005c43000072430000844300008f4300009a430000a5430000b0430000bb430000c6430000d1430000dc430000e7430000f2430000fd43000004440080094400000f440080144400001a4400801f440000254400802a44000030440080354400003b44008040440000464400804b44000051440080564400005c44',
    },
    'records\\skills\\stealth\\drxstealthmastery.dbr': {
        'characterStrength': '6666e63f66662640cdcc8c406666c64000000041cdcc0c419a99294166664641333363410000704166668641cdcc94413333a3419a99a9410000b8416666c641cdccd4413333db419a99e9410000f84133330342666606429a990d42cdcc144200001c4233331f42666626429a992d42cdcc34420000384233333f42666646429a994d42cdcc54420000584233335f42666666429a996d42cdcc704200007842',
        'characterDexterity': '000000400000a0400000e040000020410000404100007041000088410000a0410000b0410000c8410000d8410000f0410000004200000c420000144200002042000028420000344200003c42000048420000504200005c42000064420000704200007842000082420000864200008c42000090420000964200009a420000a0420000a6420000aa420000b0420000b4420000ba420000be420000c4420000c842',
        'characterIntelligence': '9a99993f9a991940666666409a99b9400000e04033330341666626419a993941cdcc4c41000070419a99814133338b41cdcc9c416666a6410000b0419a99c1413333cb41cdccd4416666de410000f0419a99f9419a99014266660a4233330f4200001442cdcc1c429a9921426666264233332f4200003442cdcc38429a9941426666464233334b4200005042cdcc58429a995d426666624233336b4200007042',
        'characterLife': '0000f041000070420000b4420000f0420000164300003443000052430000704300008743000096430000a5430000b4430000c3430000d2430000e1430000f0430000ff430000074400800e440000164400801d440000254400802c440000344400803b440000434400804a4400005244008059440000614400806844000070440080774400007f44004083440000874400c08a4400808e440040924400009644',
        'characterMana': '000020410000a0410000f04100002042000048420000704200008c420000a0420000b4420000c8420000dc420000f0420000024300000c43000016430000204300002a430000344300003e43000048430000524300005c43000066430000704300007a43000082430000874300008c43000091430000964300009b430000a0430000a5430000aa430000af430000b4430000b9430000be430000c3430000c843',
    },
    'records\\skills\\hunting\\drxhuntingmastery.dbr': {
        'characterStrength': '00000040000040400000a0400000e040000010410000204100004041000060410000804100008841000098410000a8410000b8410000c0410000d0410000e0410000f0410000f8410000044200000c4200001442000018420000204200002842000030420000344200003c420000444200004c4200005042000058420000604200006842000070420000744200007c4200008242000086420000884200008c42',
        'characterDexterity': '000000400000a0400000e040000020410000404100007041000088410000a0410000b0410000c8410000d8410000f0410000004200000c420000144200002042000028420000344200003c42000048420000504200005c42000064420000704200007842000082420000864200008c42000090420000964200009a420000a0420000a6420000aa420000b0420000b4420000ba420000be420000c4420000c842',
        'characterLife': '00000242000082420000c3420000024300802243000043430080634300008243004092430080a24300c0b2430000c3430040d3430080e34300c0f3430000024400200a440040124400601a440080224400a02a4400c0324400e03a440000434400204b440040534400605b440080634400a06b4400c0734400e07b44000082440010864400208a4400308e44004092440050964400609a4400709e440080a244',
        'characterMana': '000080400000004100004041000080410000a0410000c0410000e0410000004200001042000020420000304200004042000050420000604200007042000080420000884200009042000098420000a0420000a8420000b0420000b8420000c0420000c8420000d0420000d8420000e0420000e8420000f0420000f84200000043000004430000084300000c4300001043000014430000184300001c4300002043',
    },
    'records\\skills\\nature\\drxnaturemastery.dbr': {
        'characterDexterity': '0000803f00004040000080400000c0400000e04000001041000020410000404100005041000070410000804100009041000098410000a8410000b0410000c0410000c8410000d8410000e0410000f0410000f8410000044200000842000010420000144200001c42000020420000284200002c4200003442000038420000404200004c420000544200005842000060420000644200006c4200007042',
        'characterIntelligence': '000000400000a0400000e040000020410000404100007041000088410000a0410000b0410000c8410000d8410000f0410000004200000c420000144200002042000028420000344200003c42000048420000504200005c42000064420000704200007842000082420000864200008c42000090420000964200009a420000a0420000a4420000aa420000b0420000b4420000ba420000be420000c4420000c842',
        'characterLife': '0000a04100002042000070420000a0420000c8420000f04200000c4300002043000034430000484300005c43000070430000824300008c43000096430000a0430000aa430000b4430000be430000c8430000d2430000dc430000e6430000f0430000fa43000002440000074400000c44000011440000164400001b44000020440000254400002a4400002f44000034440000394400003e440000434400004844',
        'characterMana': '000080410000004200004042000080420000a0420000c0420000e0420000004300001043000020430000304300004043000050430000604300007043000080430000884300009043000098430000a0430000a8430000b0430000b8430000c0430000c8430000d0430000d8430000e0430000e8430000f0430000f84300000044000004440000084400000c4400001044000014440000184400001c4400002044',
    },
    'records\\skills\\spirit\\drxspiritmastery.dbr': {
        'characterDexterity': '0000803f00004040000080400000c0400000e04000001041000020410000404100005041000070410000804100009041000098410000a8410000b0410000c0410000c8410000d8410000e0410000f0410000f8410000044200000842000010420000144200001c42000020420000284200002c420000344200003842000040420000484200004c420000544200005842000060420000644200006c4200007042',
        'characterIntelligence': '000040400000c040000010410000404100007041000090410000a8410000c0410000d8410000f041000004420000104200001c4200002842000034420000404200004c4200005842000064420000704200007c420000844200008a42000090420000964200009c420000a2420000a8420000ae420000b4420000ba420000c0420000c6420000cc420000d2420000d8420000de420000e4420000ea420000f042',
        'characterLife': '0000a04100002042000070420000a0420000c8420000f04200000c4300002043000034430000484300005c43000070430000824300008c43000096430000a0430000aa430000b4430000be430000c8430000d2430000dc430000e6430000f0430000fa43000002440000074400000c44000011440000164400001b44000020440000254400002a4400002f44000034440000394400003e440000434400004844',
        'characterMana': '00000041000080410000c0410000004200002042000040420000604200008042000090420000a0420000b0420000c0420000d0420000e0420000f0420000004300000843000010430000184300002043000028430000304300003843000040430000484300005043000058430000604300006843000070430000784300008043000084430000884300008c4300009043000094430000984300009c430000a043',
    },
    'records\\xpack\\skills\\dream\\drxdreammastery.dbr': {
        'characterStrength': '00000040000080400000c0400000004100002041000040410000604100008041000090410000a0410000b0410000c0410000d0410000e0410000f0410000004200000842000010420000184200002042000028420000304200003842000040420000484200005042000058420000604200006842000070420000784200008042000084420000884200008c4200009042000094420000984200009c420000a042',
        'characterIntelligence': '00000040000040400000a0400000e040000010410000204100004041000060410000804100008841000098410000a8410000b8410000c0410000d0410000e0410000f0410000f8410000044200000c4200001442000018420000204200002842000030420000344200003c420000444200004c4200005042000058420000604200006842000070420000744200007c4200008242000086420000884200008c42',
        'characterLife': '00000c4200008c420000d24200000c4300002f43000052430000754300008c4300809d430000af430080c0430000d2430080e3430000f5430040034400000c4400c0144400801d440040264400002f4400c0374400804044004049440000524400c05a440080634400406c440000754400c07d440040834400a0874400008c440060904400c094440020994400809d4400e0a1440040a64400a0aa440000af44',
        'characterMana': '00000041000080410000c0410000004200002042000040420000604200008042000090420000a0420000b0420000c0420000d0420000e0420000f0420000004300000843000010430000184300002043000028430000304300003843000040430000484300005043000058430000604300006843000070430000784300008043000084430000884300008c4300009043000094430000984300009c430000a043',
    },
}

# build108 6c2f73e1: sha256 per record (see _record_hash). The nine: every field
# except their in-scope ladders. Every other record here: in full.
SCOPE_PINS = {
    'records\\skills\\warfare\\drxwarfaremastery.dbr':
        '044861c2f8055ff00b987f99afdfed493dc4ecb0574b5734858de8505c284798',
    'records\\skills\\defensive\\drxdefensivemastery.dbr':
        '2dfce4409a9e463c5f7200308c44eaa36b493c9879d2f6f43be24288880bd690',
    # build109 lane earth (Will's report of 2026-12-17): re-pinned because the Earth fix
    # moves the run and cast speed ladders from the flat characterRunSpeed /
    # characterSpellCastSpeed (back to [0.0]) to characterRunSpeedModifier /
    # characterSpellCastSpeedModifier, all four outside the in-scope ladders. Taken from
    # local/b109/lane_earth/s2.arz (build108 6c2f73e1 + the Earth fix + the three R-268
    # modules; s1.arz without the modules gives the same hash). Old build108 pin:
    # dd3ccf223b9d6b24032b4300de0619258b0a68ee149a6df681a8ad433a6a9cc0.
    'records\\skills\\earth\\drxearthmastery.dbr':
        '563ed65158a093b6671901f2d9d2581c2de4b30f0b8c8b9d4d77e99c2c964bdd',
    'records\\skills\\storm\\drxstormmastery.dbr':
        '5ff99c14a034cf4715962b156cc379264ab8cc0ad090ffe42e3c19839401bff0',
    'records\\skills\\stealth\\drxstealthmastery.dbr':
        '1fc96fe849e68d25c9cfca34ca6a8462397747e31e2f5da8a2353af5bef961be',
    'records\\skills\\hunting\\drxhuntingmastery.dbr':
        '090ce6e073bf6d7dc349029fe6aa835d8c554632a1a2ff7a90ed2cb0f1ea2c98',
    'records\\skills\\nature\\drxnaturemastery.dbr':
        '6ceb9139ae4fe857ef7e4b6bdb0ff85f9aa4d7f288234d2b9a1a835c2a5a6a41',
    'records\\skills\\spirit\\drxspiritmastery.dbr':
        'edaf3f058d2129885e528c80dfe88234f75dd2522f4007e2cc8ea0417ea999cb',
    'records\\xpack\\skills\\dream\\drxdreammastery.dbr':
        '69b454d1586a37974a07a7cb46a546d2ee1e33d6566649d3b53e4042a645124f',
    'records\\xpack2\\skills\\runemaster\\runemaster_mastery.dbr':
        '3707425e0c1a6ff500780245a4b33ce4c5209546010cfb064eb0942b20fb00b8',
    'records\\xpack4\\skills\\neidan\\neidanmastery.dbr':
        '0bb12006b0e659a02d992c76b1d9529215fa0bf4f6c1bf32469f2091975ada5e',
    'records\\skills\\skills\\defensive\\drxdefensivemastery.dbr':
        'e022fda0c689d3953d736b241f8e0c25ccaeafeb4a426befa4927a459c0d2c01',
    'records\\skills\\skills\\earth\\drxearthmastery.dbr':
        '2a502108f53578a9109c4f6b8a1ed7ff2b83f20c33ce3f69c2c9edbd3b7ea8cd',
    'records\\skills\\skills\\hunting\\drxhuntingmastery.dbr':
        '5e9ec7c5319a1ad7471897397e7c273b2be99f7337c87724737312947fe7e9c5',
    'records\\skills\\skills\\nature\\drxnaturemastery.dbr':
        '56746ebafa7313966566a1c4830a881437d9d0ee4511bd674e338b3f8c97169d',
    'records\\skills\\skills\\spirit\\drxspiritmastery.dbr':
        '5bf2c200c64faad79b9c7769917be9870d6750df60551e3f6d503e531cbb252e',
    'records\\skills\\skills\\stealth\\drxstealthmastery.dbr':
        '91b8a01f8af2d28218fff7471d6ee5720fe185387f8fb49ad43c422583fd4513',
    'records\\skills\\skills\\storm\\drxstormmastery.dbr':
        '201970f5bdb33f7cfe6d405868940520cda7aab1983c9a4f32c6949267587031',
    'records\\skills\\skills\\warfare\\drxwarfaremastery.dbr':
        '688c076d55bd998e461f773197c07f34e623afdecbc3ebc30e99e60f52fbb4d6',
    'records\\skills\\scroll skills\\masteries\\earth\\skills\\drxearthmastery.dbr':
        '1d13565784d61d6fb7000af00f20f89e32da48815435d49551edf2fdfcde0ef0',
}


def _norm(p):
    return str(p).replace('/', '\\').lower().strip()


def _b(x):
    return struct.pack('<f', float(x))


def f32(x):
    return struct.unpack('<f', _b(x))[0]


def pin_values(rec, field):
    raw = bytes.fromhex(SPEC_PIN[rec][field])
    return list(struct.unpack('<%df' % (len(raw) // 4), raw))


def pinned_head40(rec, field):
    v = pin_values(rec, field)
    if (rec, field) == NATURE_DEX:
        v = v + [v[38]]
    return v


def rule_p_tail(rec, field):
    """levels 41..72 from the PINNED head: f32(pin40 + pin[k])."""
    h = pinned_head40(rec, field)
    return [f32(h[HEAD - 1] + h[k]) for k in range(RULE_P_MAX - HEAD)]


def _field(ff, name):
    for k, tf in ff.items():
        if k == name or k.split('###')[0] == name:
            return tf
    return None


def _first(tf):
    return tf.values[0] if tf is not None and tf.values else None


def _record_hash(ff, exclude=()):
    h = hashlib.sha256()
    for k in sorted(ff):
        if k.split('###')[0] in exclude:
            continue
        tf = ff[k]
        h.update(k.encode('latin-1') + b'\x00' + bytes([tf.dtype]) +
                 struct.pack('<i', len(tf.values)))
        for v in tf.values:
            if tf.dtype == DATA_TYPE_FLOAT:
                h.update(_b(v))
            elif tf.dtype == DATA_TYPE_STRING:
                h.update(str(v).encode('latin-1') + b'\x00')
            else:
                h.update(struct.pack('<i', int(v)))
    return h.hexdigest()


class _Db:
    def __init__(self, db):
        self.db = db
        self.map = {_norm(n): n for n in db.record_names()}

    def fields(self, rec):
        n = self.map.get(_norm(rec))
        return None if n is None else self.db.get_fields(n)

    def name(self, rec):
        return self.map.get(_norm(rec))


def check(db):
    """{arm: [finding]} over an ArzDatabase."""
    d = _Db(db)
    out = {a: [] for a in ARMS}

    # G0 BINDING: the only arm that walks the trees.
    for pc in PC_RECORDS:
        pf = d.fields(pc)
        if pf is None:
            out['G0'].append('%s is missing' % pc)
            continue
        for slot, want in TREE_SLOTS.items():
            tree = _first(_field(pf, 'skillTree%d' % slot))
            tf = d.fields(tree) if tree else None
            if tf is None:
                out['G0'].append('%s skillTree%d = %r does not resolve' % (pc, slot, tree))
                continue
            got = _first(_field(tf, 'skillName1'))
            gf = d.fields(got) if got else None
            gml = None if gf is None else list(_field(gf, 'skillMaxLevel').values
                                               if _field(gf, 'skillMaxLevel') else [])
            if _norm(got) != _norm(want) or gml != [72]:
                out['G0'].append('%s skillTree%d %s skillName1 = %s (skillMaxLevel %s); '
                                 'expected %s with skillMaxLevel [72]'
                                 % (pc.rsplit('\\', 1)[-1], slot, tree, got, gml, want))

    for rec, fields in SPEC_PIN.items():
        ff = d.fields(rec)
        if ff is None:
            out['G1'].append('%s is missing' % rec)
            continue
        ml = _first(_field(ff, 'skillMaxLevel')) or 0
        ul = _first(_field(ff, 'skillUltimateLevel')) or 0
        need = max(int(ml), int(ul))
        for field in fields:
            tf = _field(ff, field)
            if tf is None:
                out['G1'].append('%s %s is missing' % (rec, field))
                continue
            v = list(tf.values)
            # G1 LENGTH
            if len(v) < need:
                out['G1'].append('%s %s has %d values, needs >= %d (max of skillMaxLevel %s '
                                 'and skillUltimateLevel %s)' % (rec, field, len(v), need, ml, ul or 0))
            # G2 HEAD
            pin = pin_values(rec, field)
            bad = [i + 1 for i in range(min(len(v), len(pin))) if _b(v[i]) != _b(pin[i])]
            if bad:
                out['G2'].append('%s %s level(s) %s differ from the build108 pin (e.g. level %d '
                                 '= %r, pin %r)' % (rec, field, bad[:8], bad[0], v[bad[0] - 1],
                                                     pin[bad[0] - 1]))
            if (rec, field) == NATURE_DEX and len(v) >= HEAD and _b(v[HEAD - 1]) != _b(pin[38]):
                out['G2'].append('%s %s level 40 = %r, not the held level 39 value %r (ND-C2)'
                                 % (rec, field, v[HEAD - 1], pin[38]))
            # G3 TAIL (from the PINNED head only)
            if len(v) > HEAD:
                tail = rule_p_tail(rec, field)
                h40 = pinned_head40(rec, field)[HEAD - 1]
                badt, fall, undef = [], [], []
                for i in range(HEAD, len(v)):
                    k = i - HEAD
                    if k >= len(tail):
                        undef.append(i + 1)
                        continue
                    if _b(v[i]) != _b(tail[k]):
                        badt.append(i + 1)
                    prev = h40 if i == HEAD else v[i - 1]
                    if v[i] < prev:
                        fall.append(i + 1)
                if badt:
                    out['G3'].append('%s %s level(s) %s differ from rule P (e.g. level %d = %r, '
                                     'rule P %r)' % (rec, field, badt[:8], badt[0],
                                                     v[badt[0] - 1], tail[badt[0] - 1 - HEAD]))
                if fall:
                    out['G3'].append('%s %s falls at level(s) %s' % (rec, field, fall[:8]))
                if undef:
                    out['G3'].append('%s %s has level(s) %s beyond 72, where rule P is not defined'
                                     % (rec, field, undef[:8]))
            # G4 DTYPE
            if tf.dtype != DATA_TYPE_FLOAT:
                out['G4'].append('%s %s dtype %d, not FLOAT (%d)'
                                 % (rec, field, tf.dtype, DATA_TYPE_FLOAT))

    # G5 SCOPE
    for rec, pin in SCOPE_PINS.items():
        ff = d.fields(rec)
        if ff is None:
            out['G5'].append('%s is missing' % rec)
            continue
        got = _record_hash(ff, exclude=tuple(SPEC_PIN.get(rec, {})))
        if got != pin:
            what = ('a field other than its in-scope ladders' if rec in SPEC_PIN
                    else 'the record (pinned in full)')
            out['G5'].append('%s changed: %s differs from build108 (sha256 %s..., pin %s...)'
                             % (rec, what, got[:12], pin[:12]))
    for rec in MAX40:
        ff = d.fields(rec)
        ml = None if ff is None or _field(ff, 'skillMaxLevel') is None \
            else list(_field(ff, 'skillMaxLevel').values)
        if ml != [40]:
            out['G5'].append('%s skillMaxLevel %s, not [40]' % (rec, ml))
    return out


def _print_values(db):
    d = _Db(db)
    for rec, fields in SPEC_PIN.items():
        ff = d.fields(rec)
        if ff is None:
            continue
        parts = []
        for field in fields:
            tf = _field(ff, field)
            if tf is None:
                continue
            v = tf.values
            parts.append('%s %s -> %s' % (field[9:], ('%g' % v[HEAD - 1]) if len(v) >= HEAD else '-',
                                          ('%g' % v[RULE_P_MAX - 1]) if len(v) >= RULE_P_MAX else '-'))
        print('  %-8s %s  (level 40 -> level 72)' % (LABELS[rec], ', '.join(parts)))


def _report(res):
    red = [a for a in ARMS if res[a]]
    for a in ARMS:
        print('  %s %s (%d finding(s))' % (a, 'RED' if res[a] else 'GREEN', len(res[a])))
        for f in res[a][:40]:
            print('      %s: %s' % (a, f))
        if len(res[a]) > 40:
            print('      %s: ... %d more' % (a, len(res[a]) - 40))
    return red


def _load(arz_path):
    return ArzDatabase.from_arz(Path(arz_path))


def validate(arz_path, mod_resources=None, game_dir=None):
    print('=' * 72)
    print('MASTERY GROWTH GATE (R-268 C, build109)')
    print('  arz :', arz_path)
    try:
        db = _load(arz_path)
    except (OSError, ValueError, struct.error) as e:
        print('  load error: %s' % e)
        return 2
    _print_values(db)
    red = _report(check(db))
    if red:
        print('RESULT: FAIL - RED arm(s): %s' % ', '.join(red))
        return 1
    print('RESULT: PASS - G0..G5 GREEN: 35 ladders on the nine masteries run to 72 by rule P')
    return 0


CONTROL_EARTH = 'records\\skills\\earth\\drxearthmastery.dbr'
CONTROL_EARTH_B108 = 'dd3ccf223b9d6b24032b4300de0619258b0a68ee149a6df681a8ad433a6a9cc0'


def control_verdict(res, earth_hash):
    """BL-R269-DEBT-1: the build108 control is RED on exactly G1 (35 findings) and G5
    (one finding, naming the Earth mastery record, whose sha256 over its non-ladder
    fields is the build108 value). Pure, so the negative check can feed it plants."""
    red = [a for a in ARMS if res[a]]
    g5 = res['G5']
    return (red == ['G1', 'G5'] and len(res['G1']) == 35 and len(g5) == 1
            and g5[0].startswith(CONTROL_EARTH + ' changed:')
            and earth_hash == CONTROL_EARTH_B108)


def control(arz_path):
    db = _load(arz_path)
    res = check(db)
    _report(res)
    red = [a for a in ARMS if res[a]]
    ff = _Db(db).fields(CONTROL_EARTH)
    earth_hash = None if ff is None else _record_hash(
        ff, exclude=tuple(SPEC_PIN.get(CONTROL_EARTH, {})))
    ok = control_verdict(res, earth_hash)
    print('CONTROL RESULT: %s (RED arms %s, G1 findings %d, G5 findings %d, Earth sha256 %s...; '
          'expected RED arms [\'G1\', \'G5\'] with 35 and 1, the G5 finding naming %s at '
          'build108 sha256 %s...)'
          % ('PASS' if ok else 'FAIL', red, len(res['G1']), len(res['G5']),
             (earth_hash or 'missing')[:12], CONTROL_EARTH, CONTROL_EARTH_B108[:12]))
    return 0 if ok else 1


def negtest(arz_path, tmp_dir=None):
    print('=' * 72)
    print('MASTERY GROWTH GATE negtest (in memory)')
    db = _load(arz_path)
    d = _Db(db)
    base = check(db)
    if any(base[a] for a in ARMS):
        _report(base)
        print('NEGTEST RESULT: FAIL - the gate is not GREEN on %s before planting' % arz_path)
        return 1

    def tf(rec, field):
        return _field(d.fields(rec), field)

    W, DF, E, S, O, N, R, DR = (
        TREE_SLOTS[1], TREE_SLOTS[2], TREE_SLOTS[3], TREE_SLOTS[4], TREE_SLOTS[5],
        TREE_SLOTS[7], MAX40[0], TREE_SLOTS[10])
    ETREE = 'records\\skills\\earth\\drxearthskilltree.dbr'
    TWIN = 'records\\skills\\skills\\earth\\drxearthmastery.dbr'

    def p_w40():
        t = tf(W, 'characterStrength'); t.values = t.values[:40]

    def p_n39():
        t = tf(*NATURE_DEX); t.values = t.values[:39]

    def p_e10():
        tf(E, 'characterMana').values[10] += 1.0

    def p_s60():
        tf(S, 'characterLife').values[60] += 1.0

    def p_o40():
        t = tf(O, 'characterStrength'); t.values[40] = t.values[39] - 1.0

    def p_dint():
        tf(DR, 'characterMana').dtype = DATA_TYPE_INT

    def p_dphys():
        t = tf(DF, 'defensivePhysical'); t.values = t.values + [t.values[-1]] * (72 - len(t.values))

    def p_rlife():
        t = tf(R, 'characterLife'); t.values = t.values + [t.values[-1]] * (72 - len(t.values))

    def p_tree():
        _field(d.fields(ETREE), 'skillName1').values[0] = TWIN

    plants = [
        # (label, records to back up, plant, expected arm, substrings the message must name)
        ('Warfare characterStrength cut to 40', [W], p_w40, 'G1',
         ('drxwarfaremastery', 'characterStrength', 'has 40 values')),
        ('Nature Dex put back to 39 values', [N], p_n39, 'G1',
         ('drxnaturemastery', 'characterDexterity', 'has 39 values')),
        ('Earth characterMana[10] + 1', [E], p_e10, 'G2',
         ('drxearthmastery', 'characterMana', '[11]')),
        ('Storm characterLife[60] + 1', [S], p_s60, 'G3',
         ('drxstormmastery', 'characterLife', '[61]')),
        ('Occult characterStrength[40] set below [39]', [O], p_o40, 'G3',
         ('drxstealthmastery', 'characterStrength', 'falls at level(s) [41]')),
        ('Dream characterMana in-memory dtype INT, values kept', [DR], p_dint, 'G4',
         ('drxdreammastery', 'characterMana', 'dtype 0')),
        ('Defense defensivePhysical extended to 72', [DF], p_dphys, 'G5',
         ('drxdefensivemastery', 'a field other than its in-scope ladders')),
        ('Runemaster characterLife extended to 72', [R], p_rlife, 'G5',
         ('runemaster_mastery', 'pinned in full')),
        ('Earth tree skillName1 -> the max-40 twin', [ETREE], p_tree, 'G0',
         (TWIN, 'skillMaxLevel [40]')),
    ]
    fails = 0
    for label, recs, plant, arm, subs in plants:
        names = [d.name(r) for r in recs]
        backup = {n: copy.deepcopy(db.get_fields(n)) for n in names}
        plant()
        res = check(db)
        red = [a for a in ARMS if res[a]]
        msgs = ' | '.join(res[arm])
        ok = red == [arm] and all(s in msgs for s in subs)
        for n in names:
            db._decoded_cache[n] = backup[n]
        print('  plant %-52s RED %s -> %s%s' % (label, red, 'OK' if ok else 'WRONG',
                                                  '' if ok else ' (expected %s only, naming %s)'
                                                  % (arm, subs)))
        if res[arm]:
            print('        %s: %s' % (arm, res[arm][0]))
        fails += 0 if ok else 1
    after = check(db)
    if any(after[a] for a in ARMS):
        print('  restore FAILED: the gate is not GREEN after the plants')
        fails += 1
    else:
        print('  restore OK: GREEN again after every plant')
    print('NEGTEST RESULT: %s' % ('PASS - every plant RED on exactly its own arm'
                                  if not fails else 'FAIL (%d)' % fails))
    return 0 if not fails else 1


def main(argv):
    a = argv[1:]
    try:
        if len(a) in (2, 3) and a[0] == '--negtest':
            return negtest(a[1], a[2] if len(a) == 3 else None)
        if len(a) == 2 and a[0] == '--control':
            return control(a[1])
        if len(a) == 1 and not a[0].startswith('--'):
            return validate(a[0])
    except FileNotFoundError as e:
        print('gate_mastery_growth: load error: %s' % e)
        return 2
    print(__doc__)
    return 2


if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
