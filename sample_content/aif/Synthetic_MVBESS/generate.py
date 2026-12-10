# SPDX-FileCopyrightText: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
# SPDX-License-Identifier: Apache-2.0
"""Generate the synthetic MV BESS and its presentation stage."""

import argparse
import csv
import json
import math
import subprocess
from pathlib import Path

from pxr import Gf, Sdf, Usd, UsdGeom, UsdLux, UsdPhysics, UsdShade


HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CSV = REPO / "standards/equipment-classes/aif-v0.3/mv-bess.csv"
NAME = "Synthetic_MVBESS"
TYPES = {
    "double": Sdf.ValueTypeNames.Double,
    "float2": Sdf.ValueTypeNames.Float2,
    "float": Sdf.ValueTypeNames.Float,
    "int": Sdf.ValueTypeNames.Int,
    "string": Sdf.ValueTypeNames.String,
    "token": Sdf.ValueTypeNames.Token,
}


def source_data():
    return json.loads((HERE / "source.json").read_text())


def contract_rows():
    with CSV.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def new_stage(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        path.unlink()
    stage = Usd.Stage.CreateNew(str(path))
    root = UsdGeom.Xform.Define(stage, "/world").GetPrim()
    stage.SetDefaultPrim(root)
    UsdGeom.SetStageUpAxis(stage, UsdGeom.Tokens.z)
    UsdGeom.SetStageMetersPerUnit(stage, 1.0)
    UsdPhysics.SetStageKilogramsPerUnit(stage, 1.0)
    return stage


class Geometry:
    """Closed mesh solids; mass is the sum of solid volumes times densities."""

    def __init__(self, stage, source):
        self.stage = stage
        self.source = source
        self.mass = 0.0
        self.materials = {}
        UsdGeom.Scope.Define(stage, "/world/Geometry")
        for name, item in source["materials"].items():
            material = UsdShade.Material.Define(stage, "/world/Looks/" + name)
            shader = UsdShade.Shader.Define(stage, material.GetPath().AppendChild("Surface"))
            shader.CreateIdAttr("UsdPreviewSurface")
            shader.CreateInput("diffuseColor", Sdf.ValueTypeNames.Color3f).Set(Gf.Vec3f(*item["color"]))
            shader.CreateInput("roughness", Sdf.ValueTypeNames.Float).Set(item["roughness"])
            shader.CreateInput("metallic", Sdf.ValueTypeNames.Float).Set(item["metallic"])
            material.CreateSurfaceOutput().ConnectToSource(shader.ConnectableAPI(), "surface")
            self.materials[name] = material

    def mesh(self, name, points, faces, material, volume):
        mesh = UsdGeom.Mesh.Define(self.stage, "/world/Geometry/" + name)
        points = [Gf.Vec3f(*point) for point in points]
        mesh.CreatePointsAttr(points)
        mesh.CreateFaceVertexCountsAttr([len(face) for face in faces])
        mesh.CreateFaceVertexIndicesAttr([i for face in faces for i in face])
        mesh.CreateSubdivisionSchemeAttr("none")
        mesh.CreateOrientationAttr("rightHanded")
        normals = []
        for face in faces:
            normal = Gf.Cross(points[face[1]] - points[face[0]], points[face[2]] - points[face[0]]).GetNormalized()
            normals.extend([normal] * len(face))
        mesh.CreateNormalsAttr(normals)
        mesh.SetNormalsInterpolation(UsdGeom.Tokens.faceVarying)
        mesh.CreateExtentAttr(UsdGeom.PointBased(mesh).ComputeExtent(points))
        mesh.CreateDisplayColorAttr([Gf.Vec3f(*self.source["materials"][material]["color"])])
        UsdShade.MaterialBindingAPI.Apply(mesh.GetPrim()).Bind(self.materials[material])
        mass = volume * self.source["materials"][material]["density_kg_m3"]
        mesh.GetPrim().SetCustomDataByKey("synthetic:solidVolume_m3", float(volume))
        mesh.GetPrim().SetCustomDataByKey("synthetic:mass_kg", float(mass))
        self.mass += mass

    def box(self, name, center, size, material):
        x, y, z = (v / 2 for v in size)
        offsets = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
        points = [tuple(a + b for a, b in zip(center, offset, strict=True)) for offset in offsets]
        faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        self.mesh(name, points, faces, material, math.prod(size))

    def disc(self, name, center, radius, height, material, sides=16):
        ring = [
            (radius * math.cos(i * math.tau / sides), radius * math.sin(i * math.tau / sides)) for i in range(sides)
        ]
        cx, cy, cz = center
        points = [(cx + x, cy + y, cz + z) for z in (-height / 2, height / 2) for x, y in ring]
        faces = [tuple(reversed(range(sides))), tuple(range(sides, sides * 2))]
        faces.extend((i, (i + 1) % sides, sides + (i + 1) % sides, sides + i) for i in range(sides))
        volume = sides * radius**2 * math.sin(math.tau / sides) * height / 2
        self.mesh(name, points, faces, material, volume)


def battery_enclosure(g, name, x, y):
    """Long white equipment enclosure, with service doors and an end cooling cabinet."""

    def box(part, dx, dy, z, size, material):
        g.box(f"{name}/{part}", (x + dx, y + dy, z), size, material)

    # Perimeter rails and corner fittings carry the enclosure on its pad.
    for sign, side in ((-1, "Front"), (1, "Rear")):
        box(f"Frame/{side}Lower", 0, sign * 1.21, 0.092, (8.00, 0.055, 0.18), "enamel")
        box(f"Frame/{side}Foot", 0, sign * 1.21, 0.01, (8.00, 0.10, 0.02), "slate")
        box(f"Frame/{side}Header", 0, sign * 1.21, 2.94, (8.00, 0.08, 0.085), "enamel")
        for end_sign, end in ((-1, "West"), (1, "East")):
            dx, dy = end_sign * 3.94, sign * 1.20
            box(f"Frame/{end}{side}Post", dx, dy, 1.50, (0.085, 0.10, 2.84), "enamel")
            for level, z in (("Lower", 0.08), ("Upper", 2.94)):
                pad = f"Frame/{end}{side}{level}"
                box(f"{pad}Fitting", dx, dy, z, (0.18, 0.15, 0.16), "enamel")
                box(f"{pad}Opening", dx, sign * 1.277, z, (0.060, 0.004, 0.031), "slate")

        box(f"{side}/LouverBed", 0, sign * 1.217, 2.81, (7.74, 0.028, 0.175), "slate")
        for blade in range(4):
            box(f"{side}/LouverBlade{blade}", 0, sign * 1.242, 2.74 + blade * 0.043,
                (7.74, 0.031, 0.014), "aluminum")
        for pillar in range(1, 6):
            box(f"{side}/LouverPillar{pillar}", -3.88 + pillar * 1.29, sign * 1.253, 2.81,
                (0.025, 0.016, 0.18), "enamel")
        box(f"{side}/DoorBacking", 0, sign * 1.207, 1.445, (7.82, 0.006, 2.535), "seam")
        for i in range(6):
            dx = (i - 2.5) * 1.30
            panel = f"{side}/Access{i + 1}"
            box(f"{panel}/Door", dx, sign * 1.221, 1.445, (1.286, 0.021, 2.535), "enamel")
            box(f"{panel}/Handle", dx + 0.51, sign * 1.252, 1.23, (0.035, 0.033, 0.19), "latches")
        box(f"{side}/WarningLabel", -3.24, sign * 1.235, 1.61, (0.17, 0.005, 0.085), "amber")

    box("Roof/Sheet", 0, 0, 3.001, (8.045, 2.53, 0.036), "roof")
    for i, dy in enumerate((-0.64, 0.0, 0.64)):
        box(f"Roof/Seam{i}", 0, dy, 3.023, (7.98, 0.012, 0.008), "roof")

    # Paired container doors face the service aisle. Each rod is clamped to its door.
    box("EndDoors/Backing", -3.947, 0, 1.46, (0.04, 2.41, 2.83), "seam")
    for i, dy in enumerate((-0.592, 0.592), 1):
        prefix = f"EndDoors/Door{i}"
        box(f"{prefix}/Panel", -3.974, dy, 1.49, (0.026, 1.164, 2.71), "enamel")
        for j, lateral in enumerate((-0.39, 0.39)):
            rod_y = dy + lateral
            g.disc(f"{name}/{prefix}/Rod{j}", (x - 4.005, y + rod_y, 1.49), 0.021, 2.58, "aluminum", 8)
            for k, z in enumerate((0.26, 1.31, 2.59)):
                box(f"{prefix}/Rod{j}Clamp{k}", -4.021, rod_y, z, (0.038, 0.086, 0.060), "latches")
            box(f"{prefix}/Keeper{j}", -4.033, rod_y + 0.080, 1.06, (0.028, 0.16, 0.027), "latches")
        box(f"{prefix}/Label", -3.991, dy, 1.67, (0.005, 0.105, 0.125), "amber")
        for j, z in enumerate((0.47, 1.48, 2.44)):
            box(f"{prefix}/Hinge{j}", -3.995, 1.088 if dy > 0 else -1.088, z,
                (0.038, 0.19, 0.065), "enamel")

    box("EastEnd/Wall", 3.974, 0, 1.46, (0.018, 2.40, 2.83), "enamel")
    for i, dy in enumerate((-0.64, 0.64)):
        cooler = f"EastEnd/CoolingCabinet{i + 1}"
        box(f"{cooler}/Foot", 4.27, dy, 0.13, (0.52, 0.85, 0.20), "aluminum")
        box(f"{cooler}/Case", 4.30, dy, 1.24, (0.61, 0.9, 2.04), "cooler")
        box(f"{cooler}/Cap", 4.30, dy, 2.28, (0.68, 0.94, 0.045), "roof")
        box(f"{cooler}/Door", 4.62, dy, 1.25, (0.025, 0.85, 1.96), "enamel")
        box(f"{cooler}/Grille", 4.637, dy, 0.65, (0.008, 0.65, 0.50), "seam")
        for j in range(5):
            box(f"{cooler}/Slot{j}", 4.644, dy, 0.46 + j * 0.092, (0.012, 0.65, 0.037), "aluminum")
        box(f"{cooler}/Label", 4.638, dy, 1.70, (0.008, 0.11, 0.09), "amber")

    for i in range(6):
        box(f"Storage/Rack{i + 1}", (i - 2.5) * 1.28, 0, 1.41, (1.13, 2.12, 2.36), "racks")


def converter_and_substation(g, terminal):
    """Enclosed pad-mounted transformer, converter and MV switchgear."""
    tx, ty, tz = terminal
    for name, x, y, width, depth, height, material in (
        ("Transformer", -0.63, -6.40, 1.83, 1.49, 1.98, "transformer"),
        ("Converter", 0.93, -6.04, 1.13, 0.70, 1.86, "transformer"),
        ("MVSwitchgear", tx, ty + 0.43, 0.97, 0.82, 1.62, "switchgear"),
    ):
        path = f"Power/{name}"
        g.box(f"{path}/Plinth", (x, y, 0.065), (width - 0.07, depth - 0.07, 0.13), "slate")
        g.box(f"{path}/Case", (x, y, (height + 0.13) / 2), (width, depth, height - 0.13), material)
        g.box(f"{path}/RainCap", (x, y, height + 0.026), (width + 0.08, depth + 0.08, 0.052), "greenTrim")
        front = y - depth / 2
        for i in range(2):
            door_x = x + (i - 0.5) * width / 2
            g.box(f"{path}/Door{i + 1}", (door_x, front - 0.008, (height + 0.17) / 2),
                  (width / 2 - 0.018, 0.016, height - 0.19), "greenTrim")
        g.box(f"{path}/Handle", (x + 0.06, front - 0.030, 0.89), (0.03, 0.027, 0.13), "slate")
        g.box(f"{path}/DataPlate", (x + width * 0.26, front - 0.019, 1.19),
              (0.12, 0.006, 0.16), "aluminum")
    for side, panel_x in (("Left", -1.075), ("Right", -0.185)):
        g.box(f"Power/Transformer/Grille{side}", (panel_x, -6.40, 2.042), (0.74, 1.20, 0.018), "slate")
        for i in range(12):
            g.box(f"Power/Transformer/Grille{side}Blade{i}", (panel_x, -6.955 + 0.10 * i, 2.065),
                  (0.74, 0.060, 0.028), "greenTrim")
    g.box("Power/MVSwitchgear/EntryPlate", (tx, ty + 0.002, tz), (0.29, 0.004, 0.20), "slate")


def geometry_layer(path, source):
    component_path = path.with_name("BatteryEnclosure.usda")
    component_stage = new_stage(component_path)
    enclosure = Geometry(component_stage, source)
    battery_enclosure(enclosure, "Cabinet", 0, 0)
    component_stage.GetDefaultPrim().SetDisplayName("Battery enclosure")
    component_stage.GetRootLayer().Save()

    stage = new_stage(path)
    geometry = Geometry(stage, source)
    for i, (x, y) in enumerate(((-5.0, -2.75), (5.0, -2.75), (-5.0, 2.75), (5.0, 2.75)), 1):
        unit = UsdGeom.Xform.Define(stage, f"/world/Geometry/Battery{i}")
        unit.GetPrim().GetReferences().AddReference("./BatteryEnclosure.usda")
        unit.AddTranslateOp().Set(Gf.Vec3d(x, y, 0))
        geometry.mass += enclosure.mass
    converter_and_substation(geometry, source["ports"]["MVTerminal"]["position"])
    UsdPhysics.MassAPI.Apply(stage.GetDefaultPrim()).CreateMassAttr(geometry.mass)
    stage.GetRootLayer().Save()
    cache = UsdGeom.BBoxCache(Usd.TimeCode.Default(), [UsdGeom.Tokens.default_])
    size = cache.ComputeWorldBound(stage.GetDefaultPrim()).ComputeAlignedRange().GetSize()
    return geometry.mass, size


def properties_layer(path, source, mass, size):
    rows = contract_rows()
    attributes = source["attributes"]
    names = {row["USD Attribute Namespace"] for row in rows}
    if names != attributes.keys():
        raise ValueError(f"CSV and sample differ: {sorted(names ^ attributes.keys())}")
    stage = new_stage(path)
    root = stage.GetDefaultPrim()
    for row in rows:
        name = row["USD Attribute Namespace"]
        attr = root.CreateAttribute(name, TYPES[row["Attribute Type"]], custom=True)
        value = attributes[name]
        attr.Set(Gf.Vec2f(*value) if row["Attribute Type"] == "float2" else value)
        if row["SI Unit Values"]:
            attr.SetCustomDataByKey("units", row["SI Unit Values"])
        attr.SetDocumentation(row["Description"])
    common = {
        "manufacturer": ("string", "Synthetic"),
        "modelNumber": ("string", source["model_number"]),
        "weight": ("float", mass),
        "height": ("float", size[2] * 1000),
        "width": ("float", size[0] * 1000),
        "depth": ("float", size[1] * 1000),
        "installationClearance": ("float", 1000.0),
        "accessibilityRequirement": ("float", 800.0),
        "assetVersion": ("string", "1.0.0"),
        "assetClass": ("string", "MVBESS"),
        "simreadyVersion": ("string", "0.3.0"),
        "sceneOptimizerVersion": ("string", "not used; procedural synthetic geometry"),
        "assetValidatorVersion": ("string", "simready-validate 2026.10.0"),
        "assetDescription": ("string", source["description"]),
        "connectsToModelDocumentation": ("string", "../README.md"),
        "assetCreationDate": ("string", source["date"]),
    }
    for name, (type_name, value) in common.items():
        root.CreateAttribute("aif:core:" + name, TYPES[type_name], custom=True).Set(value)
    stage.GetRootLayer().Save()


def port_frame(stage, name, position, normal):
    frame = UsdGeom.Xform.Define(stage, "/world/ConnectionPoints/" + name)
    frame.CreatePurposeAttr("guide")
    z = Gf.Vec3d(*normal).GetNormalized()
    vertical = Gf.Vec3d(0, 0, 1) if abs(z[2]) < 0.9 else Gf.Vec3d(0, 1, 0)
    x = Gf.Cross(vertical, z).GetNormalized()
    y = Gf.Cross(z, x).GetNormalized()
    transform = Gf.Matrix4d(1)
    for i, axis in enumerate((x, y, z)):
        transform.SetRow(i, Gf.Vec4d(*axis, 0))
    transform.SetRow(3, Gf.Vec4d(*position, 1))
    frame.AddTransformOp().Set(transform)
    return frame.GetPrim()


def connection_layer(path, source):
    stage = new_stage(path)
    UsdGeom.Scope.Define(stage, "/world/ConnectionPoints")
    for name, port in source["ports"].items():
        prim = port_frame(stage, name, port["position"], port["normal"])
        for name, (type_name, value) in port["properties"].items():
            prim.CreateAttribute("simready:connectionPoint:" + name, TYPES[type_name], custom=True).Set(value)
    stage.GetRootLayer().Save()


def entry_layer(path, source, mass, size):
    stage = new_stage(path)
    stage.GetRootLayer().subLayerPaths = [
        f"./layers/{NAME}_Geometry.usda",
        f"./layers/{NAME}_Properties.usda",
        f"./layers/{NAME}_ConnectionPoints.usda",
    ]
    stage.GetRootLayer().customLayerData = {
        "SimReady_Metadata": {
            "author": "nvidia",
            "asset_name": NAME,
            "asset_type": "equipment",
            "asset_license": "CC-BY 4.0",
            "category": "MVBESS",
            "source_file": "../source.json",
            "usd_date_generated": source["date"],
            "qcode": source["qcode"],
            "rigid_body_count": 0,
            "asset_extents": Gf.Vec3f(*size),
            "mass": float(mass),
            "synthetic": True,
        }
    }
    stage.GetRootLayer().Save()


def presentation(path):
    stage = new_stage(path)
    root = stage.GetDefaultPrim()
    model = UsdGeom.Xform.Define(stage, root.GetPath().AppendChild("Enclosure"))
    model.GetPrim().GetReferences().AddReference("./asset/layers/BatteryEnclosure.usda")
    camera = UsdGeom.Camera.Define(stage, "/world/Camera")
    view = Gf.Matrix4d().SetLookAt(Gf.Vec3d(-9, -15, 7.1), Gf.Vec3d(0.15, 0, 1.4), Gf.Vec3d(0, 0, 1))
    camera.AddTransformOp().Set(view.GetInverse())
    camera.CreateFocalLengthAttr(63)
    camera.CreateHorizontalApertureAttr(36)
    camera.CreateVerticalApertureAttr(21.6)
    for name, rotation, intensity in (("Key", (-32, -20, -15), 6), ("Fill", (32, 25, 12), 3)):
        light = UsdLux.DistantLight.Define(stage, "/world/" + name)
        light.CreateIntensityAttr(intensity)
        light.AddRotateXYZOp().Set(Gf.Vec3f(*rotation))
    stage.GetRootLayer().Save()


def generate(destination=HERE):
    source = source_data()
    asset = destination / "asset"
    layers = asset / "layers"
    mass, size = geometry_layer(layers / f"{NAME}_Geometry.usda", source)
    properties_layer(layers / f"{NAME}_Properties.usda", source, mass, size)
    connection_layer(layers / f"{NAME}_ConnectionPoints.usda", source)
    entry_layer(asset / f"{NAME}.usda", source, mass, size)
    presentation(destination / "preview.usda")
    print(f"Generated {NAME}: {len(source['attributes'])} BESS attributes, mass {mass:.3f} kg, extent {tuple(size)} m")


def render(destination=HERE, renderer=None):
    """Render the composed presentation USD and create the publishing thumbnail."""
    from PIL import Image, ImageOps

    destination = Path(destination)
    output = destination / "preview.png"
    command = ["usdrecord", "--camera", "/world/Camera", "--imageWidth", "1600"]
    if renderer:
        command.extend(["--renderer", renderer])
    subprocess.run(command + [str(destination / "preview.usda"), str(output)], check=True)
    with Image.open(output).convert("RGBA") as rendered:
        background = Image.new("RGBA", rendered.size, "white")
        background.alpha_composite(rendered)
        preview = background.convert("RGB")
        rendered.save(output)
        thumbnail = Image.new("RGB", (256, 256), "white")
        scaled = ImageOps.contain(preview, (256, 256), Image.Resampling.LANCZOS)
        thumbnail.paste(scaled, ((256 - scaled.width) // 2, (256 - scaled.height) // 2))
        target = destination / "asset/.thumbs/256x256" / f"{NAME}.usda.png"
        target.parent.mkdir(parents=True, exist_ok=True)
        thumbnail.save(target)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE)
    parser.add_argument("--render", action="store_true", help="Render the USD preview and publishing thumbnail")
    parser.add_argument("--renderer", help="Hydra renderer exposed by usdrecord on this host")
    args = parser.parse_args()
    generate(args.output)
    if args.render:
        render(args.output, args.renderer)
