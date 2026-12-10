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
    """A four-bay battery enclosure with a separate cooling compartment."""

    def box(part, dx, dy, z, size, material):
        g.box(f"{name}/{part}", (x + dx, y + dy, z), size, material)

    for k, offset in enumerate((-1.16, 1.16)):
        box(f"Rail{k}/Web", 0, offset, 0.09, (6.10, 0.012, 0.148), "slate")
        for n, z in enumerate((0.008, 0.172)):
            box(f"Rail{k}/Flange{n}", 0, offset, z, (6.10, 0.12, 0.016), "slate")
    box("Roof", 0, 0, 2.896, (6.1, 2.44, 0.008), "enamel")
    for sign in (-1, 1):
        side = "Front" if sign < 0 else "Back"
        box(f"End{side}", sign * 3.02, 0, 1.49, (0.008, 2.4, 2.62), "enamel")
        box(f"{side}/Backing", 0, sign * 1.214, 1.49, (6.02, 0.003, 2.62), "slate")
        for i in range(5):
            dx = -2.41 + 1.205 * i
            panel = f"{side}/Bay{i + 1}"
            box(f"{panel}/Door", dx, sign * 1.218, 1.48, (1.17, 0.006, 2.54), "enamel")
            box(f"{panel}/Latch", dx + 0.45, sign * 1.245, 1.38, (0.045, 0.036, 0.18), "slate")
            for j, z in enumerate((0.57, 2.39)):
                box(f"{panel}/Hinge{j}", dx - 0.55, sign * 1.235, z, (0.032, 0.028, 0.12), "aluminum")
        # The fifth bay contains the cooling unit.
        box(f"{side}/VentRecess", 2.41, sign * 1.236, 2.11, (0.85, 0.012, 0.88), "slate")
        for j in range(9):
            box(f"{side}/Louver{j}", 2.41, sign * 1.251, 1.73 + 0.095 * j, (0.84, 0.018, 0.031), "aluminum")
    for i in range(4):
        box(f"Rack{i + 1}", -2.41 + i * 1.205, 0, 1.4, (1.12, 2.11, 2.33), "racks")
    box("CoolingPack", 2.41, 0, 1.35, (0.69, 1.66, 1.65), "racks")
    for i, dy in enumerate((-0.55, 0.55)):
        g.disc(f"{name}/FanWell{i}", (x + 2.41, y + dy, 2.92), 0.42, 0.04, "slate", 32)
        for j in range(7):
            offset = 0.10 * (j - 3)
            chord = 2 * math.sqrt(0.38**2 - offset**2)
            box(f"Fan{i}Grille{j}", 2.41, dy + offset, 2.95, (chord, 0.024, 0.02), "aluminum")
    box("WarningBadge", 2.20, -1.235, 1.26, (0.19, 0.012, 0.21), "amber")


def converter_and_substation(g, terminal):
    """Converter cabinets, a finned step-up transformer and the MV cable box."""
    for i, y in enumerate((-1.55, 0.55, 2.65)):
        g.box(f"Power/Skid/Rail{i}", (6.76, y, 0.115), (5.15, 0.04, 0.23), "slate")
    g.box("Power/Skid/Deck", (6.76, 0.56, 0.235), (5.15, 4.35, 0.01), "slate")
    for i in range(3):
        x = 5.19 + i * 1.47
        name = f"Power/Converter{i + 1}"
        g.box(f"{name}/Core", (x, 1.71, 1.14), (1.38, 1.47, 1.82), "racks")
        g.box(f"{name}/Door", (x, 0.96, 1.14), (1.34, 0.035, 1.75), "steelBlue")
        g.box(f"{name}/Cap", (x, 1.71, 2.08), (1.45, 1.54, 0.08), "enamel")
        for j in range(7):
            g.box(f"{name}/Louver{j}", (x, 0.933, 1.29 + 0.082 * j), (0.95, 0.023, 0.029), "aluminum")
        g.box(f"{name}/Latch", (x + 0.5, 0.933, 0.95), (0.045, 0.03, 0.16), "slate")

    g.box("Power/Transformer/Tank", (5.99, -0.40, 1.11), (2.05, 1.25, 1.7), "core")
    g.box("Power/Transformer/Lid", (5.99, -0.40, 2.01), (2.21, 1.39, 0.10), "transformer")
    for i in range(15):
        g.box(f"Power/Transformer/Fin{i}", (5.04 + 0.137 * i, -1.12, 1.1), (0.035, 0.30, 1.46), "transformer")
    for i in range(3):
        x = 5.35 + i * 0.64
        for j in range(5):
            g.disc(
                f"Power/Transformer/Bushing{i}Ring{j}",
                (x, -0.45, 2.13 + 0.085 * j),
                0.106 - 0.005 * j,
                0.078,
                "porcelain",
            )
        g.disc(f"Power/Transformer/Stud{i}", (x, -0.45, 2.52), 0.042, 0.13, "copper")

    tx, ty, tz = terminal
    g.box("Power/MVSwitchgear/Case", (tx, ty + 0.62, 1.15), (1.1, 1.18, 1.8), "switchgear")
    g.box("Power/MVSwitchgear/EntryPlate", (tx, ty + 0.015, tz), (0.42, 0.03, 0.36), "slate")
    g.box("Power/MVSwitchgear/Badge", (tx, ty + 0.022, 1.6), (0.16, 0.012, 0.16), "amber")


def geometry_layer(path, source):
    stage = new_stage(path)
    geometry = Geometry(stage, source)
    for i, (x, y) in enumerate(((-6.13, -2.03), (0.16, -2.03), (-6.13, 2.03), (0.16, 2.03)), 1):
        battery_enclosure(geometry, f"Battery{i}", x, y)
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
    if path.exists():
        path.unlink()
    stage = Usd.Stage.CreateNew(str(path))
    root = UsdGeom.Xform.Define(stage, "/Presentation").GetPrim()
    stage.SetDefaultPrim(root)
    UsdGeom.SetStageUpAxis(stage, "Z")
    UsdGeom.SetStageMetersPerUnit(stage, 1)
    asset = UsdGeom.Xform.Define(stage, "/Presentation/BESS").GetPrim()
    asset.GetReferences().AddReference(f"./asset/{NAME}.usda")
    camera = UsdGeom.Camera.Define(stage, "/Presentation/Camera")
    view = Gf.Matrix4d().SetLookAt(Gf.Vec3d(24, -35, 20), Gf.Vec3d(0, 0, 1.0), Gf.Vec3d(0, 0, 1))
    camera.AddTransformOp().Set(view.GetInverse())
    camera.CreateFocalLengthAttr(65)
    camera.CreateHorizontalApertureAttr(36)
    camera.CreateVerticalApertureAttr(24)
    key = UsdLux.DistantLight.Define(stage, "/Presentation/Key")
    key.CreateIntensityAttr(6.0)
    key.CreateAngleAttr(1)
    key.AddRotateXYZOp().Set(Gf.Vec3f(27, -28, -18))
    fill = UsdLux.DistantLight.Define(stage, "/Presentation/Fill")
    fill.CreateIntensityAttr(2.8)
    fill.AddRotateXYZOp().Set(Gf.Vec3f(-28, 30, 20))
    ground = UsdGeom.Mesh.Define(stage, "/Presentation/Ground")
    ground.CreatePointsAttr([(-100, -100, -0.005), (100, -100, -0.005), (100, 100, -0.005), (-100, 100, -0.005)])
    ground.CreateFaceVertexCountsAttr([4])
    ground.CreateFaceVertexIndicesAttr([0, 1, 2, 3])
    ground.CreateSubdivisionSchemeAttr("none")
    ground.CreateDisplayColorAttr([Gf.Vec3f(0.72, 0.74, 0.76)])
    material = UsdShade.Material.Define(stage, "/Presentation/GroundMaterial")
    shader = UsdShade.Shader.Define(stage, "/Presentation/GroundMaterial/Surface")
    shader.CreateIdAttr("UsdPreviewSurface")
    shader.CreateInput("diffuseColor", Sdf.ValueTypeNames.Color3f).Set(Gf.Vec3f(0.72, 0.74, 0.76))
    shader.CreateInput("roughness", Sdf.ValueTypeNames.Float).Set(0.95)
    material.CreateSurfaceOutput().ConnectToSource(shader.ConnectableAPI(), "surface")
    UsdShade.MaterialBindingAPI.Apply(ground.GetPrim()).Bind(material)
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
    command = ["usdrecord", "--camera", "/Presentation/Camera", "--imageWidth", "1600"]
    if renderer:
        command.extend(["--renderer", renderer])
    subprocess.run(command + [str(destination / "preview.usda"), str(output)], check=True)
    with Image.open(output).convert("RGBA") as rendered:
        background = Image.new("RGBA", rendered.size, "white")
        background.alpha_composite(rendered)
        preview = background.convert("RGB")
        preview.save(output)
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
