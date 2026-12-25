"""Dünya, bölüm ve araba adları → Assets/_Game/Scripts/Localization/WorldNames.cs (Türkçe ve İngilizce).

    python ArtSource/tools/adlar.py"""
import json, struct
from pathlib import Path
KOK = Path(__file__).resolve().parents[2]
D = json.loads((KOK / "ArtSource/bolumler/bolumler.json").read_text("utf8"))
EN = {
 "sehir": ("City", "Sunrise Sprint;Market Street;Roadworks;Clock Tower;Narrow Pass;Under the Bridge;Crane Square;Closed Lane;Skyscrapers;Water Tower Final"),
 "pist": ("Race Track", "Warm-Up Lap;Grandstand Front;Pit Exit;Double Corner;Under the Bridge;Night Stage;Rain Tires;Screen Corner;Last Lap;Grand Prix"),
 "kar": ("Snow", "First Snow;Pine Climb;Cable Car Line;Ice Arch;Frozen Lake;Rally Stage;Steep Turn;Blizzard;Glacier Wall;Avalanche"),
 "col": ("Desert", "Sand Road;Cactus Valley;Old Gas Station;Rock Arch;Canyon;Oil Field;Rally Trail;Hard Ground;Stone Gate;Sandstorm"),
 "orman": ("Forest", "Footpath;Timber Road;Log Road;Sawmill;Steel Bridge;Mud Creek;Deep Woods;Waterfall;Stump Climb;Giant Tree"),
 "sahil": ("Beach", "Beach Road;Palm Boulevard;Pier;Lighthouse;Marina;Boat Yard;Breakwater;High Tide;Storm Coast;Giant Wave"),
 "liman": ("Harbor", "Customs Gate;Quay Road;Container Alley;Pallet Yard;Under the Crane;Narrow Corridor;Stormy Pier;Fuel Dock;Night Shipment;Quay Wave"),
 "dag": ("Mountain Pass", "Foothill Road;Red Forest;First Hairpin;Stone Tunnel;Viaduct;Rock Screen;Waterfall Bend;Misty Peak;Mast Road;Pass Record"),
 "volkan": ("Volcano", "Ash Plain;Basalt Pass;Coal Pit;Lava Bridge;Gas Vents;Ember Rain;Burnt Forest;Crater Rim;Awakening;Eruption"),
 "otoyol": ("Highway", "Toll Exit;Empty Lane;Road Work;Viaduct Pass;Fuel Stop;Night Lights;Link Road;Downpour;Sign Gantry;Full Throttle"),
 "kanyon": ("Canyon", "Canyon Mouth;Red Walls;Steel Bridge;Wagon Line;Balancing Rock;Dry Creek;Cliff Jump;Dust Wall;Railway Bridge;Dam Gate"),
 "sanayi": ("Industry", "Factory Gate;Pipeline;Steelworks;Silo Yard;Valve Failure;Power Substation;Under the Conveyor;Refinery;Sphere Tank;Falling Chimney"),
 "metropol": ("Rainy Metropolis", "Rain Begins;Neon Avenue;Metro Overpass;The Square;Flood;Steam Grates;Rooftop Tanks;Blackout;Glass Tower;Downpour Final"),
 "maden": ("Mine", "Pit Entrance;Ore Road;Crusher;Conveyor;Bench Descent;Dust Cloud;Fuel Depot;Screening Plant;Bucket Wheel;Falling Bench"),
 "yeralti": ("Underground Waters", "Cave Mouth;Dripstone;Crystal Corridor;Mine Rails;Underground River;Geyser Field;Water Wheel;Dark Chamber;Giant Crystal;Falling Ceiling"),
 "neon": ("Neon Night", "Bright Avenue;Night Market;Laser Fence;Data Road;Transformer;Flying Signs;Overpass;Blackout;High Voltage;Holo Tower"),
 "uzay": ("Space", "Landing Zone;Dome City;Crater;Solar Panels;Satellite Station;Fuel Depot;Ring Arch;Cargo Line;Meteor Shower;Launch")}


def arabalar(w):
    v = (KOK / f"Assets/_Game/Resources/Dunya/{w}.bytes").read_bytes(); y = 4

    def yazi():
        nonlocal y; n = struct.unpack_from("<H", v, y)[0]; s = v[y + 2:y + 2 + n].decode("utf8"); y += 2 + n; return s
    yazi(); n = struct.unpack_from("<i", v, y)[0]; y += 4
    for _ in range(n): yazi()
    n = struct.unpack_from("<i", v, y)[0]; y += 4; o = []
    for _ in range(n): k, a = yazi(), yazi(); y += 4 + 1 + 12; o.append(a)
    return o


if __name__ == "__main__":
    S = ["// ArtSource/tools/adlar.py üretir; elle değiştirme.", "namespace ApexBrake.Localization", "{",
         "    /// <summary>17 dünyanın, 170 bölümün ve 85 arabanın adları.</summary>", "    public static class WorldNames", "    {",
         "        public const int Count = 17;", "        static bool Tr => LanguageService.Current == LanguageService.Turkish;",
         "        static string At(string[] a, int i) => a[i < 0 ? 0 : i >= a.Length ? a.Length - 1 : i];",
         "        public static string World(int world) => At(Tr ? WorldTr : WorldEn, world - 1);",
         "        public static string Level(int world, int level) => At(Tr ? LevelTr : LevelEn, (world - 1) * 10 + level - 1);",
         "        /// <summary>Araba adı (dünya 1..17, araba 0..4).</summary>", "        public static string Car(int world, int car) => At(Tr ? CarTr : CarEn, (world - 1) * 5 + car);", ""]
    import sys
    ar = {w["key"]: arabalar(w["key"]) for w in D}
    if "--araba" in sys.argv:
        for k, a in ar.items(): print(k, ";".join(a))
        raise SystemExit
    CE = json.loads((Path(__file__).parent / "araba_en.json").read_text("utf8"))
    q = lambda a: ", ".join(json.dumps(x, ensure_ascii=False) for x in a)
    tr, en, ctr, cen = [], [], [], []
    for w in D:
        a = [b["ad"] for b in w["bolumler"]]; e = EN[w["key"]][1].split(";"); c = CE[w["key"]].split(";")
        assert len(a) == len(e) == 10 and len(ar[w["key"]]) == len(c) == 5, w["key"]
        tr.append(q(a)); en.append(q(e)); ctr.append(q(ar[w["key"]])); cen.append(q(c))
    J = ",\n            "
    for ad, x in (("WorldTr", [q([w["ad"] for w in D])]), ("WorldEn", [q([EN[w["key"]][0] for w in D])]), ("LevelTr", tr), ("LevelEn", en), ("CarTr", ctr), ("CarEn", cen)):
        S.append(f"        static readonly string[] {ad} =\n        {{\n            {J.join(x)}\n        }};")
    S += ["    }", "}"]
    (KOK / "Assets/_Game/Scripts/Localization/WorldNames.cs").write_text("\n".join(S) + "\n", "utf8"); print("170 bölüm, 85 araba")
