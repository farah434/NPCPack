"""Asset ids listed on MakeHuman's official 'makehuman_system_assets' page (https://static.makehumancommunity.org/assets/assetpacks/makehuman_system_assets.html,
retrieved 2026-12-24); every entry there is marked License CC0, Author makehuman_system. Transcribed from that page."""
OFFICIAL = {
 "hair": "afro01 bob01 bob02 braid01 long01 ponytail01 short01 short02 short03 short04".split(),
 "eyes": "blue bluegreen brown brownlight deepblue green grey high-poly ice lightblue low-poly".split(),
 "eyebrows": [f"eyebrow{i:03d}" for i in range(1, 13)], "eyelashes": [f"eyelashes{i:02d}" for i in range(1, 5)],
 "clothes": "fedora01 fedora_cocked female_casualsuit01 female_casualsuit02 female_elegantsuit01 female_sportsuit01 male_casualsuit01 male_casualsuit02 male_casualsuit03 male_casualsuit04 male_casualsuit05 male_casualsuit06 male_elegantsuit01 male_worksuit01 shoes01 shoes02 shoes03 shoes04 shoes05 shoes06".split(),
 "skins": "middleage_african_female middleage_african_male middleage_asian_female middleage_asian_male middleage_caucasian_female middleage_caucasian_male old_african_female old_african_male old_asian_female old_asian_male old_caucasian_female old_caucasian_male toon01 young_african_female young_african_male young_asian_female young_asian_male young_caucasian_female young_caucasian_female2 young_caucasian_female_special_suit young_caucasian_male young_caucasian_male2 young_caucasian_male_special_suit".split(),
 "teeth": "teeth_base teeth_shape01 teeth_shape02 teeth_shape03 teeth_shape04 teeth_shape05".split(), "tongue": ["tongue01"],
}
