# Sound effect sources

- `step_*`, `hit_*`, `punch*`, `metal*`, `wood_knock`, `plate`, `cloth`, `door_*`, `ui_*`: Kenney "Impact Sounds", "RPG Audio", "Interface Sounds" (kenney.nl), CC0 1.0 public domain.
- `bodyfall_*`, `whoosh_*`, `bird_*`, `fire_alarm`, `bus_pass`, `amb_*`: BigSoundBank.com (Joseph Sardin), royalty-free, free for commercial use. Do not resell the raw sounds.
- `huss_cc_0..2`, `huss_cc_3x`: "Huss Huss Huss Sound Effect" by Free Sounds Library (https://www.freesoundslibrary.com/huss-huss-huss-sound-effect/), licensed CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Changes: first triple cut into single bursts, 380 Hz high-pass, soft noise gate. Attribution required in every video description that uses them.

Rebuild with `python bounce/tools/build_sfx_lib.py <kenney_extract_dir> <bigsoundbank_mp3_dir>`.
