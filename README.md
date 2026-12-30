# GENESIS + Cartographer
**Experimental v0.1 · A reference-to-3D workflow for AI coding assistants: browser first, evidence first.**

Use this portable Codex skill to turn an authorized reference into a camera-aligned, measurable, editable scene in four stages. Cartographer handles geometry evidence; GENESIS handles reconstruction, clay review, materials and a portable browser scene. An AI assistant follows the recipe and authors or adapts geometry. This is **not** a neural image-to-3D model, automatic camera solver, photogrammetry system or guaranteed exact replica.

## Try the original demo
No API keys, paid services or remote dependencies. Python 3 and a modern WebGL browser.
```sh
python -m http.server 8000 --directory demo
```
Open `http://localhost:8000`. Use the four stages: camera & measured plan, clay model, materials, editable scene. Drag to orbit after stage 1, use top/reset view, select a named object, change position, size or material, then export JSON. The original source remains unchanged.

The reading pavilion and vector reference are original authored synthetic geometry, with known dimensions and a known camera. Its packet scores geometry projection against generated ground truth, so it checks the math, **not** recovery of an arbitrary photograph. The demo has 12 named objects, seven structural and five material definitions; it uses low-complexity primitives, not production mesh exports.

## Install the skill
Copy the entire `skills/genesis` folder (including `references/`) into an authorized skill directory for your Codex setup. Ask the assistant to use the genesis skill explicitly, supply your own authorized reference and known dimensions if available, and request a browser prototype first. Follow its implementation and QA receipts. Optional DCC work requires a separately verified export/import route; none is included or claimed here.

## Evidence gate
```sh
python scripts/packet.py demo/packet.json --root .
python -m unittest discover -s tests -p 'test_*.py'
node tests/test_scene.mjs
```
The sample packet is expected to **HOLD** release (exit 1): camera and known synthetic scale can pass, but full visual and independent QA receipts are deliberately absent. Never infer measured depth from a single image. Fit and holdout are distinct; moving items excluded, scale provenance required, point/line residuals measured, source evidence SHA-256 verified. Even a technically ready packet does not grant authorization or owner approval.

## Layout
- `skills/` — portable assistant workflow instructions.
- `demo/` — original interactive Three.js example, scene JSON, synthetic reference and packet.
- `scripts/` — Python standard-library projector/evidence checker and synthetic demo generator.
- `tests/` — numerical and scene-spec checks.
- `MANIFEST.sha256` — allowlisted payload checksums.

No private references, credentials or uploads are included. Numerical tests and the Three.js scene-spec test pass. Interactive WebGL rendering of this public sample has not yet been verified in a supported browser. Real photo reconstruction, DCC interoperability and independent human visual review are outside the verified sample scope.

## License
MIT license for the original package. Three.js is bundled under its own MIT license, copyright 2010–2025 Three.js authors; see `demo/vendor/THREE-LICENSE.txt`. No external scene assets are included.
