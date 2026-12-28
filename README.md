# Cloth sheet

An adjustable flat sheet of cloth for Blender, sewn from strips: canvas sheets, blankets and covers.

![Four sheets made from the same model](images/shapes.jpg)

- **Really sewn:** seams, hems, patches and every stitch are modelled
- **Stitched holes** for ropes, all round the edge
- **Any cloth:** thin canvas or thick blanket
- **Blankets too:** raw edges, stripes and points
- **Three detail levels:** for 4K close-ups, normal shots and backgrounds
- **CC0:** free for anything, with no credit needed

## Quick start

1. **For an adjustable one,** open `Cloth sheet.blend`, or append the **Cloth sheet** object to your scene. Select it and change the settings in its Geometry Nodes modifier.
2. **For the Hero file,** see [Getting the Hero file](#getting-the-hero-file). It's too big to keep in git.
3. **For a ready-made one,** append it from the Hero, Standard or Background file.
4. Replace the two placeholder materials. The pictures here show **Canvas** and **Linen thread** from [Canvas](https://github.com/StoryUniverseStudio/canvas).

It lies flat, centred on the origin. To drape it, see [Draping it](#draping-it).

Made and tested in Blender 5.3. Older versions haven't been tested.

## Settings

| Setting | What it does |
|---|---|
| Width, Length | The size. Strips run along the length |
| Thickness | The cloth itself. Seams and hems are thicker |
| Strip width | How wide each strip is. The nearest width that fits is used |
| Seam, Hem | Their widths |
| Stitch | The distance from one stitch to the next |
| Holes | Turns the stitched holes on or off |
| Hole spacing, Hole size | The nearest spacing that fits is used |
| Seed | A different sheet for each number |
| Patches, Patch size | How many repairs, and how big |
| Creases | Soft unevenness |
| Dirt | Dirt along edges, seams and in patches |
| Hemmed | Off leaves the edges raw, like a thick blanket |
| Stripe, Stripe place | The stripe at each end: how wide, and how far in. 0 has none |
| Points | Short lines at one corner. On old trade blankets they showed the size |
| Rounded corners, Wavy edges | A worn, less perfect outline |
| Cloth, Thread | The materials |
| Detail | Hero, Standard or Background |


## Ready-made pieces

| Piece | Size | For |
|---|---|---|
| Canvas sheet 3100 | 3.1 × 3.05 m | A travelling shelter, from four strips |
| Small sheet 1500 | 1.5 × 1.5 m | Covering a load |
| Patched sheet 2400 | 2.4 × 2 m | Old and much repaired |
| Blanket 1700 | 1.7 × 2.1 m | Thick, with no holes |
| Point blanket 1370 | 1.37 × 1.83 m | A striped trade blanket with raw edges |

Names, sizes and origins match in every file, so you can swap one level for another.

## Detail levels

![Hero, Standard and Background versions](images/detail-levels.jpg)

| Level | File | Faces on Canvas sheet 3100 |
|---|---|---|
| Hero | `Cloth sheet - Hero.blend` | 869,212 |
| Standard | `Cloth sheet - Standard.blend` | 48,818 |
| Background | `Cloth sheet - Background.blend` | 2,884 |

![Close-up at Hero detail](images/close-up.jpg)

## Draping it

It's a finished, solid sheet, so it's too heavy to simulate directly. Instead, simulate a plain grid of the same size, then bend the sheet to match. [Canvas shelter](https://github.com/StoryUniverseStudio/canvas-shelter) does this, and its scripts show how. [Wool blanket](https://github.com/StoryUniverseStudio/wool-blanket) shows how to fold it and roll it up.

## Using your own materials

- Four point attributes, from 0 to 1, are there for your materials to use: `grime`, `stripe`, which is above 0.5 inside a stripe or point, `tone`, which is different for each strip, and `cavity`, which is always 0 for now.
- The UV map is called `UVMap`. One unit is 1 metre, with U along the strips.

## Getting the Hero file

`Cloth sheet - Hero.blend` is 77 MB, so it's attached to the [release](https://github.com/StoryUniverseStudio/cloth-sheet/releases) and doesn't come with a clone. Either:

- **Use the tool:** put [Asset format](https://github.com/StoryUniverseStudio/asset-format) beside this folder and run `python3 asset-format/asset_tool.py fetch cloth-sheet`. It downloads the file and checks it.
- **Or by hand:** download `Cloth.sheet.-.Hero.blend` from the release, rename it to `Cloth sheet - Hero.blend`, and put it in this folder.

## Rebuilding it

The scripts that make these files are in `source`. From this folder, run:

```
blender -b --factory-startup --python-exit-code 1 -P source/build.py
```

Notes for AI agents are in [AGENTS.md](AGENTS.md). The version and other details are in [asset.json](asset.json), in a [format](https://github.com/StoryUniverseStudio/asset-format) that programs can read.

## Textures

None are included. The pictures use other repositories, made from the texture below with its colours adjusted.

All textures were made by [ambientCG](https://ambientcg.com/) and released under CC0. No credit is required, but they deserve it.

| Used for | Texture | Original | Also listed at | Download used |
|---|---|---|---|---|
| Canvas | Fabric 066 | [ambientCG](https://ambientcg.com/a/Fabric066) | [CC0 Textures](https://cc0-textures.com/t/cc0t-fabric-066) | [8K JPG](https://ambientcg.com/get?file=Fabric066_8K-JPG.zip) |

See [ambientCG's licence page](https://docs.ambientcg.com/license/) for their terms.

## Made with AI assistance

This was made with AI assistance, using **Claude Opus 5.6** by [Anthropic](https://www.anthropic.com/) (model ID `claude-opus-5-6`) in [Claude Code](https://claude.com/claude-code).

- **What the AI did:** wrote the Blender Python scripts that generate the models and materials, chose the textures, rendered the previews and wrote this readme.
- **What a person did:** directed the work, set the quality target and reviewed the results.
- **What isn't from this process:** the texture images, which are ambientCG's work, as credited above.

## Licence

[CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/). You can copy, change and use this for anything, including commercial work, without asking or giving credit. The full text is in [LICENSE](LICENSE).

## Versions

- **1.1.0:** adds Hemmed, Stripe, Stripe place, Points, Rounded corners, Wavy edges and Point blanket 1370. With their starting values, the shape is exactly as it was
- **1.0.0:** first version
