using System.Collections;
using System.Linq;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;
using ApexBrake.Game;
using ApexBrake.Racing;
using ApexBrake.Simulation;

namespace ApexBrake.Tests.PlayMode
{
    /// <summary>Ölçüm (elle): gerçek bölümde drift açık/kapalı — bitiş süresi, oyun dışı, drift süresi ve açısı.</summary>
    public sealed class DriftDiagTests
    {
        [UnityTest, Timeout(600000), Explicit("ölçüm")]
        public IEnumerator Diag_DriftOnOff([NUnit.Framework.Values(5, 8, 10)] int level)
        {
            var log = new System.Text.StringBuilder();
            foreach (bool drift in new[] { true, false })
                using (var rig = new BotDriverTests.SoloRig(LevelCatalog.Get(1, level).Pieces.ToArray()))
                {
                    var profs = new[] { BotProfile.Master(), BotProfile.Reckless(), PlayerModel.Typical() };
                    int lane = 0;
                    foreach (var prof in profs)
                        foreach (uint seed in new uint[] { 11, 23 })
                        {
                            var r = rig.Add(prof, seed, lane++ % 5);
                            var cls = CarClasses.ForLevel(1, level);
                            r.Motor.SetGearbox(cls.Gearbox());
                            r.Motor.config.driftEnabled = drift;
                            var f = Economy.RivalFactors(new BalanceTable(), level);
                            r.Motor.Apply(new VehicleUpgrades { Engine = f.Engine * (float)cls.Engine, TopSpeed = f.TopSpeed * (float)cls.TopSpeed, Tire = f.Tire });
                        }
                    int n = rig.Runners.Count;
                    var driftT = new float[n]; var maxA = new float[n];
                    var race = rig.Race(90f);
                    while (race.MoveNext())
                    {
                        yield return race.Current;
                        for (int i = 0; i < n; i++)
                        {
                            var m = rig.Runners[i].Motor;
                            if (rig.Runners[i].Done || !m.Drifting) continue;
                            driftT[i] += 0.02f; maxA[i] = Mathf.Max(maxA[i], Mathf.Abs(m.VisualDriftAngle) + Mathf.Abs(m.DriftAngle));
                        }
                    }
                    log.Append(drift ? "DRIFT  " : "KAPALI ");
                    for (int i = 0; i < n; i++)
                    {
                        var r = rig.Runners[i];
                        log.Append($"{r.Profile.Name}/{r.Seed}: {(r.Finished ? r.FinishTime.ToString("0.0") : r.Out ? "OUT" : "-")} ({driftT[i]:0}s {maxA[i]:0}°)  ");
                    }
                    log.AppendLine();
                }
            Debug.Log($"[DriftDiag] bölüm {level}\n{log}");
            Assert.Pass(log.ToString());
        }
    }
}
