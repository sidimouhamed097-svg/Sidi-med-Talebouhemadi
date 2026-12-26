# Licensed anatomical tooth models (Episode 05)

Episode 05's teeth are 3D models by the **University of Dundee, School of Dentistry**
(Sketchfab: @DundeeDental), each licensed **Creative Commons Attribution 4.0 (CC BY 4.0)**,
https://creativecommons.org/licenses/by/4.0/. Commercial use is allowed with attribution.

| File | Model | Source |
|---|---|---|
| t71.glb | Primary lower left central incisor (FDI 71) | https://sketchfab.com/3d-models/14f64de96c2b40bebaceb04ff582686f |
| t72.glb | Primary lower left lateral incisor (FDI 72) | https://sketchfab.com/3d-models/5db37732979d42858a63835c448ae938 |
| t73.glb | Primary lower left canine (FDI 73) | https://sketchfab.com/3d-models/7af5b4caf60f4453a4142b6845b9d898 |
| t74.glb | Primary lower left first molar (FDI 74) | https://sketchfab.com/3d-models/4b693b87f0504c5c8b507bf4b9360ad0 |
| t75.glb | Primary lower left second molar (FDI 75) | https://sketchfab.com/3d-models/3499c29351e94e96b7b5983ab4bc1a23 |
| t36.glb | Mandibular first molar | https://sketchfab.com/3d-models/e1c919d6603846eca873154eeededdd6 |
| t34.glb | Mandibular first premolar | https://sketchfab.com/3d-models/935637a703dc49eb9eeec9b15a8a5c4c |
| t35.glb | Mandibular left second premolar | https://sketchfab.com/3d-models/fe59fe04725446479bc1115bb12d0ad8 |

**Changes made** (scripts/ep05/prep_dundee.py):
- oriented, mirrored for the opposite side, and scaled to the arch;
- decimated;
- vertex-coloured;
- root growth shortened;
- cut in section, with enamel, dentin and pulp layers derived from the surface;
- plaque, caries and sealant geometry derived from the molar's grooves.

Gingiva and bone are original procedural models. The models are not endorsed by the University of
Dundee. Required credit, used in the episode caption: «نماذج الأسنان ثلاثية الأبعاد: University of
Dundee, School of Dentistry (CC BY 4.0)».

## Added for the Endodontic Atlas
| File | Model | Source |
|---|---|---|
| u26_mb2.glb | Maxillary First Molar with Two Root Canals (left; the mesiobuccal root holds 2 canals) | https://sketchfab.com/3d-models/maxillary-first-molar-with-two-root-canals-9481d0b5150b44f2bfbbb53b688cdf87 |

The model is sculpted in ZBrush; the crown, roots and pulp are separate meshes.

## Added for Ep06 «الألم المُحال»
| File | Model | Source |
|---|---|---|
| perm_dentition.glb | Permanent Dentition (all 32 permanent teeth in occlusion) | https://sketchfab.com/3d-models/permanent-dentition-2f69d7b59c3e4a6a8bcae041bd8e591b |

Author: DundeeDental (University of Dundee, School of Dentistry), CC Attribution 4.0.

**Changes made** (scripts/ep06/prep_ep06.py):
- scaled (1 unit = 11 mm) and subdivided;
- vertex-coloured;
- the first molars 26 and 36 replaced by the higher-resolution u26_mb2.glb and t36.glb, fitted to them;
- a root-canal filling derived from the 36 root centre lines;
- schematic trigeminal nerve pathways (V2, V3, ganglion, sensory root) added; they are original.
