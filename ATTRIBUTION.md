# Attribution

## BodyParts3D

Anatomy models: BodyParts3D, © The Database Center for Life Science (DBCLS), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

- License page: <https://dbarchive.biosciencedbc.jp/en/bodyparts3d/lic.html>
- Dataset: <https://dbarchive.biosciencedbc.jp/en/bodyparts3d/download.html> (BodyParts3D 4.0, `isa_BP3D_4.0_obj_99.zip`)
- Publication: Mitsuhashi N. et al. (2009) BodyParts3D: 3D structure database for anatomical concepts. Nucleic Acids Research 37: D782–D785.
- Earlier BodyParts3D releases were published under CC BY-SA 2.1 Japan.

Geometry was taken from the npm package `@dagno/anatomy-model` 0.1.2 (CC BY 4.0), which simplified the BodyParts3D 4.0 meshes as prepared by Human Atlas (see that package's ATTRIBUTION.md).

### Changes made here

1. Selected the 296 skeletal meshes and grouped them into 46 parts (skull, each vertebra C1–L5, sacrum, thorax with ribs, sternum and costal cartilages, clavicles, scapulae, pelvis, humeri, forearms, hands, femora, patellae, legs, feet).
2. Rendered each group as an orthographic X-ray style image (front and side), 600 px per metre, and packed them into `bones.png` with `bones.json` (placement boxes and joint anchor points computed from the meshes).
3. At run time the images are moved, rotated and scaled to follow body landmarks from the camera. This changes their position and proportions; it is not a scan of the person.

Scripts: `tools/` (`build.py` groups meshes and computes anchors, `render.html` + `rend.js` render the images, `pack.py` + `atlas.py` pack them).
