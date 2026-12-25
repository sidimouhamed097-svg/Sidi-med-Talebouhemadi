# Ep06 context models (licensed, CC BY)

| File | Model | Author | Licence | Source |
|---|---|---|---|---|
| skull.glb | Human Male Skull | Ruslan Gadzhiev (ruslangadzhiev) | CC Attribution 4.0 | https://sketchfab.com/3d-models/human-male-skull-f1eaaef50e5845c796d6834fd1b702e5 |
| headbase.glb | Male Head Base mesh | DEGUIDER | CC Attribution 4.0 | https://sketchfab.com/3d-models/male-head-base-mesh-6a480c4603cd4768b615393e93dbd7d0 |

The head is a generic base mesh (not a portrait of a real person); it is rendered as a porcelain sculpture.

**Changes made** (scripts/ep06/prep_context.py):
- both models scaled and placed by anatomical landmarks (orbits, incisors, occlusal plane) on the Dundee dentition;
- the skull's own teeth removed (replaced by the Dundee teeth);
- recoloured (uniform ivory bone / porcelain skin); no original textures are used.
- The gingiva, alveolar bone and histological sections are original, generated procedurally.
