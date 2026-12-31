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
3. **For a common size,** use the settings under [Common sizes](#common-sizes).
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

## Common sizes

These are settings, not finished files. Each one is under `presets` in [asset.json](asset.json), so you can set the same numbers yourself, or have a finished shape made. For that you need [Asset format](https://github.com/StoryUniverseStudio/asset-format) in a folder beside this one:

```
blender -b --factory-startup --python-exit-code 1 -P ../asset-format/compile.py -- asset.json --library .. --make "canvas-sheet-3100:Hero"
```

| Piece | Size | For |
|---|---|---|
| Canvas sheet 3100 | 3.1 × 3.05 m | A travelling shelter, from four strips |
| Small sheet 1500 | 1.5 × 1.5 m | Covering a load |
| Patched sheet 2400 | 2.4 × 2 m | Old and much repaired |
| Blanket 1700 | 1.7 × 2.1 m | Thick, with no holes |
| Point blanket 1370 | 1.37 × 1.83 m | A striped trade blanket with raw edges |

Names, sizes and origins match at every level, so you can swap one level for another.

## Detail levels

![Hero, Standard and Background versions](images/detail-levels.jpg)

| Level | Faces on Canvas sheet 3100 |
||---|---|
| Hero | 869,212 |
| Standard | 48,818 |
| Background | 2,884 |

![Close-up at Hero detail](images/close-up.jpg)

## Draping it

It's a finished, solid sheet, so it's too heavy to simulate directly. Instead, simulate a plain grid of the same size, then bend the sheet to match. [Canvas shelter](https://github.com/StoryUniverseStudio/canvas-shelter) does this, and its scripts show how. [Wool blanket](https://github.com/StoryUniverseStudio/wool-blanket) shows how to fold it and roll it up.

## Using your own materials

- Four point attributes, from 0 to 1, are there for your materials to use: `grime`, `stripe`, which is above 0.5 inside a stripe or point, `tone`, which is different for each strip, and `cavity`, which is always 0 for now.
- The UV map is called `UVMap`. One unit is 1 metre, with U along the strips.

## Changing the design

You don't need any scripts to use this. The one that makes the Blender file is in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring), with those for our other assets.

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

- **1.2.0:** finished files are no longer stored here. Their settings are under `presets` in `asset.json`, and [Asset format](https://github.com/StoryUniverseStudio/asset-format) makes them. The script has moved to [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). The adjustable file is the same
- **1.1.0:** adds Hemmed, Stripe, Stripe place, Points, Rounded corners, Wavy edges and Point blanket 1370. With their starting values, the shape is exactly as it was
- **1.0.0:** first version
