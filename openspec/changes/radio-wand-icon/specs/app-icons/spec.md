## ADDED Requirements

### Requirement: Icon source of truth
`frontend/static/assets/icon.svg` SHALL be the approved radio-and-wand design (180x180, amber `#f0b24a` tile with
corner radius 36, ink `#241703` shapes), and every raster icon SHALL be an export of it.

#### Scenario: Source present
- **WHEN** the repo is checked out
- **THEN** `frontend/static/assets/icon.svg` exists and is the only hand-edited icon artwork

### Requirement: Icon files and sizes
`frontend/static/assets/` SHALL contain `apple-touch-icon.png` (180x180), `icon-32.png` (32x32), `icon-192.png`,
`icon-512.png`, `icon-maskable-512.png` (512x512) and `favicon.ico` holding exactly the sizes 16, 32 and 48.
Each icon `manifest.webmanifest` declares SHALL exist at its declared size.

#### Scenario: Dimensions
- **WHEN** each file is opened
- **THEN** its pixel size matches the above, and the ICO's size set is {16, 32, 48}

### Requirement: Touch and maskable icons are full-bleed
`apple-touch-icon.png` and `icon-maskable-512.png` SHALL have no transparent pixels and amber corners. In
`icon-maskable-512.png` every ink-coloured pixel SHALL lie within the circle of radius 40% of the side, centred.

#### Scenario: Corners and safe zone
- **WHEN** the two files are inspected
- **THEN** the corner pixels are opaque amber and no ink pixel is outside the safe circle

### Requirement: Rounded icons keep the tile shape
`icon-192.png`, `icon-512.png`, `icon-32.png` and the ICO images SHALL have transparent corners.

#### Scenario: Corner transparency
- **WHEN** the top-left pixel of `icon-192.png` is read
- **THEN** its alpha is 0

### Requirement: Tab icon links
`index.html` SHALL link `/static/assets/favicon.ico` (`sizes="any"`), `/static/assets/icon-32.png`
(`type="image/png" sizes="32x32"`) and the apple touch icon.

#### Scenario: Head links
- **WHEN** the page head is read
- **THEN** all three links are present and each target exists

### Requirement: Regenerable
`scripts/generate-icons.py` SHALL render every raster icon from `icon.svg`, and SHALL NOT draw the "ML" monogram.

#### Scenario: Re-run
- **WHEN** the script is run
- **THEN** the files above are rewritten with the same artwork
