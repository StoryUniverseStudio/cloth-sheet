# Cloth sheet: notes for AI agents

An adjustable flat sheet of sewn cloth. It's made for Blender only, with geometry nodes. `README.md` explains every setting to people.

**Read the [shared guide](https://github.com/StoryUniverseStudio/asset-format/blob/main/AGENT_GUIDE.md) first.** It covers getting, linking, changing and releasing any of our assets. This file covers only what is special about this one.

## Files

| File | What it is |
|---|---|
| `Cloth sheet.blend` | The adjustable model. The node group is called `Cloth sheet` |
| `asset.json` | The version. It needs no other repositories. [Format](https://github.com/StoryUniverseStudio/asset-format) |

## Use it from Python

```python
import bpy

with bpy.data.libraries.load("Cloth sheet.blend", link=False) as (src, dst):
    dst.node_groups = ["Cloth sheet"]
group = dst.node_groups[0]
obj = bpy.data.objects.new("My piece", bpy.data.meshes.new("My piece"))
bpy.context.scene.collection.objects.link(obj)
mod = obj.modifiers.new("Cloth sheet", "NODES")
mod.node_group = group
ids = {s.name: s.identifier for s in group.interface.items_tree
       if s.item_type == "SOCKET" and s.in_out == "INPUT"}
settings = {"Width": 2.0, "Length": 1.5, "Patches": 3, "Detail": "Standard"}
for name, value in settings.items():
    getattr(mod.properties.inputs, ids[name]).value = value
```

- Set values through `modifier.properties.inputs`, as above. In Blender 5.3 the older `modifier["Socket_2"]` way fails.
- Find inputs by name, not number. The numbers can change between versions.
- Units are metres.

## What to rely on

- **Position:** flat in X and Y, centred on the origin. The cloth is centred on Z = 0, so raise it slightly to lie on the ground.
- **Strips run along Y,** and seams are spaced along X.
- **Holes** go right through. They're in the middle of the hem, including at the corners. Background has none.
- **It's made of separate closed pieces** that overlap: the sheet, seams, hems, patches, stitches and rings. All of them move together if you deform the sheet by position.
- **Materials:** two slots, set through the **Cloth** and **Thread** sockets.
- **Attributes:** `grime`, `tone`, `cavity` and `stripe`, all on points, 0 to 1. `stripe` slopes evenly across each edge, and 0.5 is the edge itself.
- **Point blanket 1370** is one closed piece, with no hems or stitches. The stripes are only in the attribute, so they need a material that reads it, such as [Wool](https://github.com/StoryUniverseStudio/wool).
- **UVs:** `UVMap`, where 1 unit is 1 metre.
- **Detail levels:** Hero, Standard and Background share the same names, sizes and origins, so they can be swapped.

## Change it

The script is `cloth-sheet/make.py` in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). Change it there, make the Blender file again with its `build.py`, then follow the shared guide. Common sizes are `presets` in `asset.json`. Look at it close up and from a few metres away, at all three detail levels.
