"""b107_behaviour - build107 behaviour lane (R-265 / R-266): inherited sound and shader
references that name files or records no archive or database carries.

Every edit is a FIELD VALUE on an existing record (no dtype passed, no field added or
removed, no record retired) and every new value is taken from the lineage or the base game:

  BEHAVIOUR-15  records\\xpack\\sounds\\soundpak\\monsters\\bonefiend_bite.dbr soundName1..3
                SV 0.98i's 'Sounds\\XPack\\Monster\\Bone Fiend\\bonefiend_bite_0N.wav' are in
                no AE archive (Audio\\Sounds.arc has no bonefiend entry); the base AE record
                (and SVAERA's) names 'Sounds\\Monsters\\Egypt\\Hyena\\HyenaBite0N.wav', which
                resolve. This restores the Bone Fiend pet's bite and the special bite of the
                31 base monsters that share the record. Way back: the three SV values.
  BEHAVIOUR-16a records\\skills\\nature\\drxregrowth_dissemination.dbr skillHitSound points at a
                'Spells\\Lightning' folder that does not exist; the same-named record lives in
                'Spells\\Storm' (base AE). Way back: the 'Lightning' value.
  BEHAVIOUR-16b records\\skills\\nature\\drxpet\\drxpet_effects\\snd_sprite_deathpak.dbr and
                snd_sprite_ouchpak.dbr name 'DRXsounds\\thornsprite_*.wav'; the files sit in
                the 'thornsprite' subfolder of the mod's own DRXsounds.arc (member names
                'thornsprite/thornsprite_vox1.wav' ...). Way back: drop the subfolder.
  BEHAVIOUR-18  records\\skills\\warfare\\effects\\warchain_lightning.dbr Shader names
                'Shaders\\effects\\trailcombine.ssh', in no Shaders.arc; NAMED DEFAULT = the
                trail shader 20 of the 21 base AE Class Lightning records use, spelled as they
                spell it. Way back: the trailcombine value. The look is an in-game check.

Each edit asserts the build105 value first (fail-loud on drift) and is idempotent.
The permanent guard is tools/gate_mastery_behaviour.py (arms B5 sound, B6 shader).
"""

MODULE_NAME = "build107 behaviour: inherited sound + shader references (R-265)"

# (record, field, build105 value, new value)
EDITS = (
    (r'records\xpack\sounds\soundpak\monsters\bonefiend_bite.dbr', 'soundName1',
     r'Sounds\XPack\Monster\Bone Fiend\bonefiend_bite_01.wav',
     r'Sounds\Monsters\Egypt\Hyena\HyenaBite01.wav'),
    (r'records\xpack\sounds\soundpak\monsters\bonefiend_bite.dbr', 'soundName2',
     r'Sounds\XPack\Monster\Bone Fiend\bonefiend_bite_02.wav',
     r'Sounds\Monsters\Egypt\Hyena\HyenaBite02.wav'),
    (r'records\xpack\sounds\soundpak\monsters\bonefiend_bite.dbr', 'soundName3',
     r'Sounds\XPack\Monster\Bone Fiend\bonefiend_bite_03.wav',
     r'Sounds\Monsters\Egypt\Hyena\HyenaBite03.wav'),
    (r'records\skills\nature\drxregrowth_dissemination.dbr', 'skillHitSound',
     r'Records\Sounds\SoundPak\Spells\Lightning\ChainLightningtHitPak.dbr',
     r'Records\Sounds\SoundPak\Spells\Storm\ChainLightningtHitPak.dbr'),
    (r'records\skills\nature\drxpet\drxpet_effects\snd_sprite_deathpak.dbr', 'soundName1',
     r'DRXsounds\thornsprite_vox1.wav', r'DRXsounds\thornsprite\thornsprite_vox1.wav'),
    (r'records\skills\nature\drxpet\drxpet_effects\snd_sprite_deathpak.dbr', 'soundName2',
     r'DRXsounds\thornsprite_vox2.wav', r'DRXsounds\thornsprite\thornsprite_vox2.wav'),
    (r'records\skills\nature\drxpet\drxpet_effects\snd_sprite_deathpak.dbr', 'soundName3',
     r'DRXsounds\thornsprite_vox3.wav', r'DRXsounds\thornsprite\thornsprite_vox3.wav'),
    (r'records\skills\nature\drxpet\drxpet_effects\snd_sprite_ouchpak.dbr', 'soundName1',
     r'DRXsounds\thornsprite_ouch01.wav', r'DRXsounds\thornsprite\thornsprite_ouch01.wav'),
    (r'records\skills\warfare\effects\warchain_lightning.dbr', 'Shader',
     r'Shaders\effects\trailcombine.ssh', r'Shaders/Effects/TrailAdditive.ssh'),
)


def apply(db, tags):
    names = {n.replace('/', '\\').lower(): n for n in db.record_names()}
    done = 0
    for path, field, old, new in EDITS:
        rec = names.get(path.lower())
        if not rec:
            raise SystemExit(f"b107_behaviour: record missing: {path}")
        cur = db.get_field_value(rec, field)
        cur = cur[0] if isinstance(cur, list) and len(cur) == 1 else cur
        if cur == new:
            continue
        if cur != old:
            raise SystemExit(f"b107_behaviour: {path} {field} = {cur!r}, expected the "
                             f"build105 value {old!r} - spec drift, reconcile")
        db.set_field(rec, field, new)       # existing STRING field: no dtype
        done += 1
    print(f"  b107_behaviour: {done} field value(s) repointed (Bone Fiend bite x3, "
          f"Dissemination hit sound, Thorn Sprite voices x4, Lineal Chains shader)")
