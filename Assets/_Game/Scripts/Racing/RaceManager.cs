using System;
using System.Collections.Generic;
using UnityEngine;
using ApexBrake.Game;
using ApexBrake.Simulation;
using ApexBrake.Track;

namespace ApexBrake.Racing
{
    /// <summary>
    /// Yarış yöneticisi: 5 fizik aracı kurar, geri sayımı yürütür, ilerlemeyi dünya konumunun izdüşümünden ölçer,
    /// sırayı tutar ve tek oyun kuralını uygular: yol dışına çıkan, düşen ya da ters dönen araç oyun dışıdır (spec §12.2).
    /// Hiçbir hız eşiği kullanmaz; aracın konumunu yalnızca start diziliminde ve yeniden doğmada yazar.
    /// </summary>
    [DefaultExecutionOrder(-50)]
    public sealed class RaceManager : MonoBehaviour
    {
        public TrackBuilder track;
        public TouchBrakeInput input;
        public OutPolicy playerPolicy = OutPolicy.Eliminate;
        public OutPolicy botPolicy = OutPolicy.Eliminate;

        [Header("Araçlar")]
        [Tooltip("Boşsa VehicleBuilder ile vehicleConfig'ten kurulur")]
        public GameObject carPrefab;
        public VehicleConfig vehicleConfig;
        [Tooltip("Araç görünüm modelleri (dizin = yarışçı, döngüsel); boşsa kutu gövde")]
        public GameObject[] carSkins;
        [Tooltip("Modelin ileri yönü +Z değilse düzeltme açısı")]
        public float carSkinYaw;
        [Tooltip("Sınıf kimliği → model ve boya tohumu. Sınıf atanınca tüm yarışçılar bu modelle, kendi renklerine boyanmış yarışır")]
        public CarModelLibrary carModels;
        [Tooltip("Lastik dumanı, izi ve motor/lastik sesi; boşsa efekt yok")]
        public VehicleFxSet fx;
        [Tooltip("Araç başına yükseltme (dizin = yarışçı); boşsa taban")]
        public VehicleUpgrades[] racerUpgrades;
        [Tooltip("Tüm botların araç gücüne çarpan (geliştirme/test; oyunda RaceSession racerUpgrades kullanır). racerUpgrades doluysa kullanılmaz.")]
        public VehicleUpgrades botPower = VehicleUpgrades.Base;

        [Header("Yetisme destegi (yalnizca geride kalan botlar)")]
        [Tooltip("Oyuncunun bu kadar (m) gerisinde destek başlar")]
        public float catchUpStart = 20f;
        [Tooltip("Oyuncunun bu kadar (m) gerisinde destek tam")]
        public float catchUpFull = 140f;
        [Tooltip("Tam destekte motor kuvveti / hız tavanı çarpanına eklenen oran. Öndeki botlar hiç yavaşlatılmaz.")]
        public float catchUpEngine = 0.10f, catchUpTopSpeed = 0.06f;
        public float startDistance = 10f;
        /// <summary>Kademeli start: oyuncu en arkada (startDistance), botlar önünde birer gridStagger arayla (en güçlü bot en önde).</summary>
        public bool playerStartsLast = true;
        public float gridStagger = 10f;
        /// <summary>Rakiplerin start sırası her yarışta tohumdan karışır (güçlüler çoğunlukla önde). Patron yarışında patron hep en öndedir.</summary>
        [System.NonSerialized] public bool mixGrid;
        /// <summary>Patron yarışı: patron, beş arabalık ızgaranın ilk yerinden başlar; yakalamak yarışın büyük kısmını alır.</summary>
        [System.NonSerialized] public bool polePosition;
        [Tooltip("Yarışçı sayısı (en çok 5; testler için daha az)")]
        public int racerCount = RacerCount;
        [Tooltip("Ev şeritleri (dizin = yarışçı); boşsa 2,0,1,3,4")]
        public int[] homeLanes;
        [Tooltip("Yarış tohumu; 0 = her yeniden başlatmada yeni")]
        public int raceSeed;
        [Tooltip("Bot profilleri (dizin = yarışçı; 0 yok sayılır); boşsa Master, Balanced, Reckless, Slow")]
        public BotProfile[] botProfiles;
        [Tooltip("Geliştirme/çekim kancası: oyuncu aracını da bir bot sürer")]
        public bool playerAutopilot;
        [Tooltip("Otomatik pilotun profili (boşsa Master); denge ölçümünde ortalama oyuncu modeli")]
        public BotProfile playerAutopilotProfile;
        [Tooltip("Zeminin tutunma çarpanı (dünyaya göre; bütün araçlara aynı)")]
        public float grip = 1f;

        public const int PlayerIndex = 0;
        public const int RacerCount = 5;
        public const float CountdownSeconds = 3f;
        public const float EndDelaySeconds = 1.5f;
        public const float OutActionDelay = 1.5f;     // oyun dışı kesinleştikten sonra yeniden doğma / çarpışmayı kapatma
        public const float RespawnBack = 30f;
        /// <summary>Bu kadar süre bu kadar yol alamayan araç takılmıştır ve yarış dışı kalır (yarış kilitlenmesin). Kendi isteğiyle frende duran sayılmaz.</summary>
        public const float StuckSeconds = 4.5f, StuckMeters = 3f;

        static readonly string[] Names = { "Sen", "Master", "Balanced", "Reckless", "Slow" };
        static readonly int[] Lanes = { 2, 0, 1, 3, 4 };
        static readonly Color[] Colors =
        {
            new Color(0.85f, 0.12f, 0.10f), new Color(0.15f, 0.35f, 0.85f), new Color(0.95f, 0.80f, 0.15f),
            new Color(0.20f, 0.70f, 0.30f), new Color(0.55f, 0.25f, 0.75f),
        };

        readonly List<RacerEntry> _racers = new List<RacerEntry>();
        readonly SimTuning _lanes = new SimTuning();
        OvertakePlanner _planner;
        TrafficCar[] _traffic;
        uint _seedCounter = (uint)System.Environment.TickCount;
        int _generation;
        float _raceTime;
        float _endTimer = -1f;

        public IReadOnlyList<RacerEntry> Racers => _racers;
        public RaceState State { get; private set; }
        public float CountdownRemaining { get; private set; }
        /// <summary>Oyuncunun yarış süresi; oyuncu bitirince ya da elenince durur.</summary>
        public float ElapsedTime { get; private set; }
        public int CurrentSeed { get; private set; }
        public RacerEntry Player => _racers.Count > 0 ? _racers[PlayerIndex] : null;
        /// <summary>Bu yarışın araç sınıfı (null = sınıfsız: vitessiz, taban güç, carSkins görünümü).</summary>
        public CarClass CarClass { get; private set; }
        int[] _cars; string[] _names;

        /// <summary>Yarışçıların arabaları (Cars kimliği) ve adları; dizin = yarışçı, ad boşsa yerleşik ad kalır. Değişen araba hemen giydirilir.</summary>
        public void SetCars(int[] cars, string[] names)
        {
            _cars = cars; _names = names;
            foreach (var e in _racers) if (AssignCar(e)) ApplyClass(e);
        }

        bool AssignCar(RacerEntry e)
        {
            int car = _cars != null && e.Index < _cars.Length ? _cars[e.Index] : -1; bool changed = car != e.Car;
            e.Name = _names != null && e.Index < _names.Length && !string.IsNullOrEmpty(_names[e.Index]) ? _names[e.Index] : Names[e.Index];
            e.Car = car; e.Class = car >= 0 ? Cars.Class(car) : null; return changed;
        }

        CarClass ClassOf(RacerEntry e) => e.Class ?? CarClass;
        /// <summary>Yarışçının boya rengi (dizin = yarışçı).</summary>
        public static Color RacerColor(int i) => Colors[Mathf.Clamp(i, 0, Colors.Length - 1)];

        /// <summary>
        /// Bölümün araç sınıfını atar: tüm yarışçılar aynı modele geçer (her biri kendi rengine boyanır), vites kutusu ve
        /// sınıf güç çarpanı sonraki Restart'tan itibaren uygulanır (görünüm ve vites kutusu hemen).
        /// </summary>
        public void SetCarClass(CarClass cls)
        {
            CarClass = cls;
            foreach (var e in _racers) ApplyClass(e);
        }

        /// <summary>Araçları dışarıdan giydiren görünüm (dünya paketi); false dönerse yerleşik modeller kullanılır.</summary>
        public Func<RacerEntry, bool> SkinOverride;

        /// <summary>Bütün araçların görünümünü yeniden giydirir (dünya ya da bölüm değişince).</summary>
        public void RefreshSkins() { foreach (var e in _racers) ApplyClass(e); }

        void ApplyClass(RacerEntry e)
        {
            var cls = ClassOf(e); e.Paint = Colors[e.Index];
            var entry = cls != null && carModels != null ? carModels.Find(cls.Id) : null;
            if (SkinOverride != null && SkinOverride(e)) { }
            else if (entry != null) CarSkin.Apply(e.Motor, entry.prefab, entry.yaw, Colors[e.Index], entry.paintSeedUv);
            else if (carSkins != null && carSkins.Length > 0) CarSkin.Apply(e.Motor, carSkins[e.Index % carSkins.Length], carSkinYaw);
            e.Motor.SetBody(e.Car >= 0 ? Cars.Body(e.Car) : null);
            e.Motor.SetGearbox(cls != null ? cls.Gearbox() : null);
            var vfx = e.Motor.GetComponent<VehicleFx>();
            if (vfx != null) vfx.SetClassPitch(cls != null ? (float)cls.SoundPitch : 1f);
        }

        /// <summary>Arabanın huyu × zeminin tutunması.</summary>
        VehicleUpgrades ClassPower(RacerEntry e)
        {
            var u = ClassOf(e) is CarClass c ? VehicleUpgrades.From(c.Factors) : VehicleUpgrades.Base;
            u.Tire *= grip; return u;
        }

        public event Action<int, OutReason> RacerOut;
        public event Action<int> RacerRespawned;
        public event Action<int> RacerFinished;
        /// <summary>(a, b, bağıl hız m/s) — yalnızca HUD/kamera için.</summary>
        public event Action<int, int, float> RacerContact;
        public event Action Restarted;
        public event Action Ended;

        void Start()
        {
            if (track != null && track.Path == null) track.Build();
            Restart();
        }

        // ---- kurulum ----------------------------------------------------------------

        void EnsureRacers()
        {
            int count = Mathf.Clamp(racerCount, 1, RacerCount);
            if (_racers.Count == count) return;
            foreach (var old in _racers) if (old.Motor != null) { old.Motor.gameObject.SetActive(false); Destroy(old.Motor.gameObject); }
            _racers.Clear();   // yarışçı sayısı değişti (patron yarışı)
            var cfg = vehicleConfig != null ? vehicleConfig : ScriptableObject.CreateInstance<VehicleConfig>();
            for (int i = 0; i < count; i++)
            {
                VehicleMotor motor;
                if (carPrefab != null)
                {
                    motor = Instantiate(carPrefab).GetComponent<VehicleMotor>();
                    motor.name = "Car_" + Names[i];
                    Tint(motor, Colors[i]);
                }
                else motor = VehicleBuilder.Create(cfg, Colors[i], "Car_" + Names[i]);
                if (fx != null) motor.gameObject.AddComponent<VehicleFx>().Bind(fx, i == PlayerIndex);
                var relay = motor.gameObject.AddComponent<RacerContactRelay>();
                relay.Manager = this; relay.Index = i;
                var e = new RacerEntry
                {
                    Index = i, Name = Names[i], IsPlayer = i == PlayerIndex,
                    HomeLane = homeLanes != null && i < homeLanes.Length ? homeLanes[i] : Lanes[i],
                    Motor = motor, Driver = motor.GetComponent<LineDriver>(), Telemetry = motor.GetComponent<VehicleTelemetry>(),
                    Colliders = motor.GetComponentsInChildren<Collider>(true),
                };
                e.Driver.Path = track.Path;
                AssignCar(e); ApplyClass(e);
                if (!e.IsPlayer || playerAutopilot)
                {
                    var bot = motor.gameObject.AddComponent<BotDriver>();
                    bot.Track = track;
                    bot.Profile = ProfileFor(i);
                    e.Bot = bot;
                }
                _racers.Add(e);
            }
            _planner = new OvertakePlanner(count);
            for (int i = 0; i < _racers.Count; i++)
            {
                var prof = _racers[i].IsPlayer ? null : _racers[i].Bot != null ? _racers[i].Bot.Profile : null;
                _planner.Aggression[i] = prof != null ? Mathf.Clamp01(prof.Aggression) : 0.5f;
                _planner.Defends[i] = prof != null && prof.Defends;   // oyuncunun aracı yol kapatmaz
            }
            _traffic = new TrafficCar[count];
        }

        /// <summary>Yarışçının bot profili (0 = oyuncu: otomatik pilot profili ya da Master).</summary>
        public BotProfile BotProfileFor(int i) => ProfileFor(i);

        BotProfile ProfileFor(int i)
        {
            if (i == PlayerIndex && playerAutopilotProfile != null) return playerAutopilotProfile;
            if (botProfiles != null && i < botProfiles.Length && botProfiles[i] != null && i != PlayerIndex) return botProfiles[i];
            switch (i)
            {
                case 1: return BotProfile.Master();
                case 2: return BotProfile.Balanced();
                case 3: return BotProfile.Reckless();
                case 4: return BotProfile.Slow();
                default: return BotProfile.Master();
            }
        }

        /// <summary>Geliştirme/çekim kancası: oyuncu aracını bir bot (Master profili) sürsün ya da sürmesin. Sonraki Restart'ta geçerli.</summary>
        public void SetPlayerAutopilot(bool on)
        {
            playerAutopilot = on;
            var e = Player;
            if (e == null) return;
            if (on && e.Bot == null)
            {
                var bot = e.Motor.gameObject.AddComponent<BotDriver>();
                bot.Track = track; bot.Profile = ProfileFor(PlayerIndex);
                e.Bot = bot; bot.Begin((uint)CurrentSeed * 7919u + (uint)e.Index * 104729u);   // yarış yüklendikten sonra açılırsa Restart onu başlatmaz
            }
            else if (!on && e.Bot != null) { Destroy(e.Bot); e.Bot = null; }
        }

        /// <summary>Bu yarışta başlattığı sollama sayısı.</summary>
        public int OvertakeCount(int racer) => _planner != null ? _planner.OvertakeCount(racer) : 0;

        static void Tint(VehicleMotor m, Color c)
        {
            var body = m.transform.Find("Body");
            if (body == null) return;
            var r = body.GetComponent<Renderer>();
            if (r == null) return;
            var mat = r.material;   // örnek malzeme
            mat.color = c;
            if (mat.HasProperty("_BaseColor")) mat.SetColor("_BaseColor", c);
        }

        float HomeLateral(RacerEntry e, float distance) => LaneMap.LateralAt(track.Layout, e.HomeLane, distance, _lanes);

        /// <summary>Her şeyi başa alır: araçlar start çizgisinde, motorlar kapalı, geri sayım 3 sn. Bekleyen olaylar düşer.</summary>
        public void Restart()
        {
            _generation++;
            if (track == null) return;
            if (track.Path == null) track.Build();
            EnsureRacers();
            SetAllCollisions(true);
            _planner.Reset();
            CurrentSeed = raceSeed != 0 ? raceSeed : (int)(NextSeed() & 0x7fffffff) | 1;
            MixGrid();
            foreach (var e in _racers)
            {
                e.Finished = false; e.FinishTime = 0f; e.IsOut = false; e.OutReason = OutReason.None; e.IsRespawning = false;
                e.OutElapsed = 0f; e.CollisionsDisabled = false; e.Detector.Reset(); e.StuckTime = 0f; e.StuckFrom = 0f;
                e.Policy = e.IsPlayer ? playerPolicy : botPolicy;
                e.Driver.Path = track.Path;
                var ups = (racerUpgrades != null && e.Index < racerUpgrades.Length ? racerUpgrades[e.Index]
                    : e.IsPlayer ? VehicleUpgrades.Base : BotDriver.UpgradesFor(e.Bot != null ? e.Bot.Profile : null) * botPower) * ClassPower(e);
                e.BaseUpgrades = ups;
                e.CatchUp = 0f;
                e.Motor.Apply(ups);
                e.IsOvertaking = false;
                if (e.Bot != null) { e.Bot.Driving = false; e.Bot.Begin((uint)CurrentSeed * 7919u + (uint)e.Index * 104729u); }
                e.Motor.Brake = false;
                Place(e, GridDistance(e.Index));
                e.Motor.EngineOn = false;
            }
            State = RaceState.Countdown;
            CountdownRemaining = CountdownSeconds;
            ElapsedTime = 0f;
            _raceTime = 0f;
            _endTimer = -1f;
            UpdateRanks();
            Restarted?.Invoke();
        }

        readonly int[] _slot = new int[8];
        void MixGrid()
        {
            var rng = new System.Random(CurrentSeed); int n = Mathf.Min(_racers.Count, _slot.Length); var key = new double[n];
            for (int i = 0; i < n; i++) { _slot[i] = i; key[i] = i + (mixGrid ? rng.NextDouble() * 2.4 : 0.0); }
            for (int i = 1; i < n; i++) { int s = 1; for (int j = 1; j < n; j++) if (key[j] < key[i]) s++; _slot[i] = s; }
        }

        /// <summary>Yarışçının start mesafesi: oyuncu en arkada, bot 1 (Usta) en önde.</summary>
        public float GridDistance(int racer)
        {
            if (!playerStartsLast || racer == PlayerIndex) return startDistance;
            return startDistance + gridStagger * ((polePosition ? RacerCount : _racers.Count) - (racer < _slot.Length ? _slot[racer] : racer));
        }

        void Place(RacerEntry e, float distance)
        {
            var path = track.Path;
            float lat = HomeLateral(e, distance);
            var f = path.ForwardAt(distance); f.y = 0f;
            e.Driver.TargetLateral = lat;
            e.LineTarget = lat;
            e.LineVel = 0f; if (e.IsPlayer) { _lineWant = lat; if (input != null) input.TakeSlide(); }
            e.Motor.PlaceAt(path.PointAt(distance, lat), Quaternion.LookRotation(f.normalized, Vector3.up));
            e.Distance = distance;
            e.Lateral = lat;
        }

        void SetAllCollisions(bool enabled)
        {
            for (int a = 0; a < _racers.Count; a++)
                for (int b = a + 1; b < _racers.Count; b++)
                    SetCollision(_racers[a], _racers[b], enabled);
        }

        static void SetCollision(RacerEntry a, RacerEntry b, bool enabled)
        {
            foreach (var ca in a.Colliders)
                foreach (var cb in b.Colliders)
                    if (ca != null && cb != null) Physics.IgnoreCollision(ca, cb, !enabled);
        }

        // ---- yarış döngüsü ------------------------------------------------------------

        void FixedUpdate()
        {
            if (_racers.Count == 0 || track == null || track.Path == null) return;
            float dt = Time.fixedDeltaTime;
            int gen = _generation;

            if (State == RaceState.Countdown)
            {
                CountdownRemaining -= dt;
                if (CountdownRemaining <= 1e-4f)
                {
                    CountdownRemaining = 0f;
                    State = RaceState.Racing;
                    foreach (var e in _racers) e.Motor.EngineOn = !e.IsOut;
                }
            }
            else
            {
                _raceTime += dt;
                UpdateCatchUp();
                var p = Player;
                bool playerDone = p.Finished || (p.IsOut && p.Policy != OutPolicy.Respawn);
                if (!playerDone) ElapsedTime += dt;
                if (_endTimer >= 0f && State == RaceState.Racing)
                {
                    _endTimer -= dt;
                    if (_endTimer <= 1e-4f)
                    {
                        State = RaceState.Ended;
                        Ended?.Invoke();
                        if (gen != _generation) return;
                    }
                }
            }

            float total = track.Path.TotalLength;
            for (int i = 0; i < _racers.Count; i++)
            {
                var e = _racers[i];
                if (!e.IsOut) e.Distance = e.Driver.Distance;   // oyun dışı araç mesafesini korur
                e.Lateral = e.Driver.Lateral;
                var body = e.Motor.Body;
                _traffic[i] = new TrafficCar
                {
                    Distance = e.Distance, Lateral = e.Lateral,
                    Speed = Vector3.Dot(body.linearVelocity, track.Path.ForwardAt(e.Distance)),
                    Active = State != RaceState.Countdown && !e.IsOut && !e.Finished,
                };
            }
            UpdateDraft();
            for (int i = 0; i < _racers.Count; i++) SteerLine(_racers[i], i, dt);

            for (int i = 0; i < _racers.Count; i++)
            {
                var e = _racers[i];
                if (e.Bot != null) e.Bot.Driving = State != RaceState.Countdown && !e.IsOut && !e.Finished;

                if (State == RaceState.Countdown) { e.Motor.EngineOn = false; continue; }

                if (!e.IsOut && !e.Finished && e.Distance >= total - 0.01f)
                {
                    e.Finished = true;
                    e.FinishTime = _raceTime;
                    RacerFinished?.Invoke(i);
                    if (gen != _generation) return;
                    if (e.IsPlayer && _endTimer < 0f) _endTimer = EndDelaySeconds;
                }

                if (e.Finished) { e.Motor.Brake = true; continue; }   // çizgiden sonra sürücü durur
                if (e.IsPlayer && !e.IsOut && e.Bot == null) e.Motor.Brake = input != null && input.IsBraking;

                if (!e.IsOut)
                {
                    var com = e.Motor.Body.worldCenterOfMass;
                    var pose = track.Path.Project(com, e.Distance);
                    var reason = e.Detector.Step(dt, e.Telemetry, pose.HeightAboveRoad, OutDetector.RoadBelow(com));
                    if (reason == OutReason.None && Stuck(e, dt)) reason = OutReason.Stuck;
                    if (reason != OutReason.None)
                    {
                        GoOut(e, reason);
                        RacerOut?.Invoke(i, reason);
                        if (gen != _generation) return;
                        if (e.IsPlayer && e.Policy != OutPolicy.Respawn && _endTimer < 0f) _endTimer = EndDelaySeconds;
                    }
                    continue;
                }

                e.OutElapsed += dt;
                if (e.OutElapsed < OutActionDelay - 1e-4f) continue;
                if (e.Policy == OutPolicy.Respawn)
                {
                    Respawn(e);
                    RacerRespawned?.Invoke(i);
                    if (gen != _generation) return;
                }
                else if (!e.CollisionsDisabled)
                {
                    foreach (var o in _racers) if (o != e) SetCollision(e, o, false);
                    e.CollisionsDisabled = true;
                }
            }
            UpdateRanks();
        }

        /// <summary>
        /// İzlenecek çizgi: ev çizgisi (+ bot gezinmesi) → sollama planlayıcısı → kademeli geçiş. Çizgi hiçbir zaman
        /// sıçramaz (direksiyon takipçisi ani hedef değişiminde savrulur): hıza bağlı en çok yaklaşık 7 derecelik açıyla kayar.
        /// </summary>
        void SteerLine(RacerEntry e, int i, float dt)
        {
            if (e.TargetLateralOverride.HasValue)
            {
                e.LineTarget = e.TargetLateralOverride.Value;
                e.Driver.TargetLateral = e.LineTarget;
                e.Driver.Follow = false;
                return;
            }
            if (e.IsPlayer && e.Bot == null) { PlayerLine(e, i, dt); return; }
            // Ev şeridi ileriye de bakılarak alınır: daralma yaklaşırken sürücü birleşmeye önceden başlar (gerçek tutunmada araç
            // yana anında kayamaz), yol genişlerken ise yol gerçekten genişleyene dek içeride kalır (ikisinden merkeze yakın olan).
            var path = track.Path;
            float ahead = Mathf.Max(20f, 1.4f * Mathf.Abs(_traffic[i].Speed));
            float homeNow = HomeLateral(e, e.Distance), homeAhead = HomeLateral(e, Mathf.Min(e.Distance + ahead, path.TotalLength - 0.1f));
            float home = Mathf.Abs(homeAhead) < Mathf.Abs(homeNow) ? homeAhead : homeNow;   // daralmaya önceden gir, genişlemede bekle
            if (e.Bot != null) home += e.Bot.LineOffset;
            float halfWidth = Mathf.Min(path.HalfWidthAt(e.Distance), path.HalfWidthAt(e.Distance + 25f));
            float planned = _planner.Plan(i, home, halfWidth, _traffic, dt, StraightAhead(e.Distance, 50f));
            e.IsOvertaking = _planner.IsOvertaking(i);
            FollowLine(e.Driver, ref e.LineTarget, ref e.LineVel, planned, Mathf.Max(LineShiftMin, LineShiftPerSpeed * Mathf.Abs(_traffic[i].Speed)), BotShiftAccel, dt);
        }

        /// <summary>Ekran genişliği kadar kaydırma yolda bu kadar metredir (%12 ≈ bir şerit).</summary>
        public const float SlideMeters = 23f;
        /// <summary>Oyuncunun çizgisi yol kenarına bundan yakın olamaz (m).</summary>
        public const float PlayerEdge = 1.05f;
        /// <summary>Oyuncunun çizgi değiştirmesi: en yüksek yanal hız (ileri hızın oranı ve üst sınır) ve yanal ivme (m/s²).</summary>
        public const float PlayerShiftPerSpeed = 0.22f, PlayerShiftMax = 6.5f, PlayerShiftAccel = 8f, BotShiftAccel = 5f;
        float _lineWant;
        /// <summary>Oyuncunun seçtiği çizgi (m, + sağ).</summary>
        public float PlayerLineWant => _lineWant;

        /// <summary>
        /// Oyuncunun çizgisi parmağıyla seçilir ve seçildiği yerde kalır; geçmek, kapatmak ve viraj çizgisi oyuncunun işidir. Daralmada
        /// yol neredeyse oraya kadar sıkışır. Araba çizgiye sınırlı yanal ivmeyle gider, gerisi direksiyon ve lastiktir.
        /// </summary>
        void PlayerLine(RacerEntry e, int i, float dt)
        {
            var path = track.Path; float v = Mathf.Abs(_traffic[i].Speed);
            float slide = input != null ? input.TakeSlide() : 0f;
            float here = Mathf.Max(0.5f, path.HalfWidthAt(e.Distance) - PlayerEdge);
            float ahead = Mathf.Max(0.5f, path.HalfWidthAt(Mathf.Min(e.Distance + Mathf.Max(20f, 1.4f * v), path.TotalLength - 0.1f)) - PlayerEdge);
            if (State != RaceState.Countdown && !e.IsOut && !e.Finished) _lineWant = Mathf.Clamp(_lineWant + slide * SlideMeters, -here, here);
            float want = Mathf.Clamp(_lineWant, -Mathf.Min(here, ahead), Mathf.Min(here, ahead));
            e.IsOvertaking = false;
            FollowLine(e.Driver, ref e.LineTarget, ref e.LineVel, want, Mathf.Min(PlayerShiftMax, PlayerShiftPerSpeed * v), PlayerShiftAccel, dt);
        }

        /// <summary>Çizgiyi istenen yere sınırlı yanal hız ve ivmeyle taşır; direksiyon (iz takibi) bu hareketi bilerek izler. Bütün arabalar için aynıdır.</summary>
        public static void FollowLine(LineDriver driver, ref float line, ref float vel, float want, float vmax, float accel, float dt)
        {
            float gap = want - line, before = vel;
            float aim = Mathf.Sign(gap) * Mathf.Min(vmax, Mathf.Sqrt(2f * accel * 0.75f * Mathf.Abs(gap)));   // varışta durabilecek hız: v² = 2·a·s
            vel = Mathf.MoveTowards(vel, aim, accel * dt);
            if (Mathf.Abs(gap) < 0.03f && Mathf.Abs(vel) < 0.5f) { line = want; vel = 0f; } else line += vel * dt;
            driver.Follow = true;
            driver.TargetLateral = line;
            driver.TargetLateralSpeed = vel;
            driver.TargetLateralAccel = (vel - before) / dt;
        }

        /// <summary>Önümüzdeki <paramref name="range"/> m tam genişlikte düzlük mü (savunma yalnızca orada yapılır).</summary>
        bool StraightAhead(float d, float range)
        {
            var layout = track.Layout;
            if (layout == null) return false;
            for (float s = 0f; s <= range; s += 10f)
            {
                var def = layout.SpanAtDistance(Mathf.Min(d + s, track.Path.TotalLength - 0.1f)).Def;
                if (def.Kind != PieceKind.Straight || def.LaneCount < 5) return false;
            }
            return true;
        }

        /// <summary>Her aracın rüzgar arkası oranı (oyuncu ve botlar için aynı; bkz. OvertakePlanner.DraftFor).</summary>
        void UpdateDraft()
        {
            for (int i = 0; i < _racers.Count; i++)
                _racers[i].Motor.DraftFactor = State == RaceState.Racing ? OvertakePlanner.DraftFor(i, _traffic) : 0f;
        }

        /// <summary>Çizgi kayma hızı: en az (m/s) ve ileri hızın oranı (tan ≈ 4 derece). Gerçek tutunmada ani yanal manevra arkayı
        /// kaydırıyordu (100 km/sa'te 0,7 sn'de 3,2 m şerit değişimi); gerçek sürücü gibi yumuşak.</summary>
        public const float LineShiftMin = 1.6f, LineShiftPerSpeed = 0.09f;

        static uint _globalSeed = 2166136261u;
        uint NextSeed()
        {
            _globalSeed += 0x9E3779B9u;
            _seedCounter = _seedCounter * 1664525u + 1013904223u + _globalSeed;
            return _seedCounter;
        }

        void GoOut(RacerEntry e, OutReason reason)
        {
            e.IsOut = true;
            e.OutReason = reason;
            e.OutElapsed = 0f;
            e.IsRespawning = e.Policy == OutPolicy.Respawn;
            e.Motor.EngineOn = false;
            e.Motor.Brake = false;
        }

        void Respawn(RacerEntry e)
        {
            float d = Mathf.Max(startDistance, e.Distance - RespawnBack);
            // Rampa yükselişi/boşluğu ya da tümsek üstüne düşüyorsa ondan önceki düz yüzeye.
            for (int k = 0; k < track.Layout.PieceCount; k++)
            {
                var s = track.Layout.SpanAt(k);
                if (s.Def.Kind != PieceKind.Ramp && s.Def.Kind != PieceKind.Bump) continue;
                if (d > s.Start - 4f && d < s.End) d = Mathf.Max(0f, s.Start - 6f);
            }
            if (e.CollisionsDisabled) { foreach (var o in _racers) if (o != e) SetCollision(e, o, true); e.CollisionsDisabled = false; }
            Place(e, d);
            e.IsOut = false;
            e.OutReason = OutReason.None;
            e.IsRespawning = false;
            e.OutElapsed = 0f;
            e.Detector.Reset();
            e.Motor.EngineOn = State != RaceState.Countdown;
        }

        static bool Stuck(RacerEntry e, float dt)
        {
            if (Mathf.Abs(e.Distance - e.StuckFrom) >= StuckMeters) { e.StuckFrom = e.Distance; e.StuckTime = 0f; return false; }
            if (e.Motor.Brake && e.IsPlayer) return false;
            e.StuckTime += dt; return e.StuckTime >= StuckSeconds;
        }

        /// <summary>
        /// Geride kalan botlara yetişme desteği: oyuncunun <see cref="catchUpStart"/> m'den fazla gerisindeki botun motor ve
        /// hız tavanı çarpanı, <see cref="catchUpFull"/> m'de tam desteğe ulaşacak şekilde artar. Lastik (viraj tutunması)
        /// değişmez; öndeki botlar yavaşlatılmaz. Oyuncu bitirince veya oyun dışıyken destek kalkar.
        /// </summary>
        void UpdateCatchUp()
        {
            var p = Player;
            bool playerActive = p != null && !p.Finished && !p.IsOut && !p.IsRespawning;
            foreach (var e in _racers)
            {
                if (e.IsPlayer || e.Bot == null) continue;
                float k = 0f;
                if (playerActive && !e.Finished && !e.IsOut && catchUpFull > catchUpStart)
                    k = Mathf.Clamp01((p.Distance - e.Distance - catchUpStart) / (catchUpFull - catchUpStart));
                if (Mathf.Abs(k - e.CatchUp) < 0.02f && !(k == 0f && e.CatchUp > 0f)) continue;
                e.CatchUp = k;
                var b = e.BaseUpgrades;
                e.Motor.Apply(new VehicleUpgrades
                {
                    Engine = b.Engine * (1f + catchUpEngine * k),
                    TopSpeed = b.TopSpeed * (1f + catchUpTopSpeed * k),
                    Tire = b.Tire, Energy = b.Energy,
                });
            }
        }

        void UpdateRanks()
        {
            var order = new List<RacerEntry>(_racers);
            order.Sort((a, b) =>
            {
                // gridde de mesafeye göre (kademeli startta oyuncu en arkada); eşitlikte dizin (eşit gridde oyuncu önde sayılır)
                if (a.Finished != b.Finished) return a.Finished ? -1 : 1;
                if (a.Finished && a.FinishTime != b.FinishTime) return a.FinishTime.CompareTo(b.FinishTime);
                int c = b.Distance.CompareTo(a.Distance);
                return c != 0 ? c : a.Index.CompareTo(b.Index);
            });
            for (int r = 0; r < order.Count; r++) order[r].Rank = r + 1;
        }

        internal void ReportContact(int a, int b, float relativeSpeed)
        {
            if (State == RaceState.Countdown) return;
            RacerContact?.Invoke(a, b, relativeSpeed);
        }

        /// <summary>Start dizilimi (yalnızca geri sayımda): yarışçıyı ev çizgisinde verilen mesafeye koyar.</summary>
        public void PlaceOnGrid(int racer, float distance)
        {
            if (State != RaceState.Countdown || racer < 0 || racer >= _racers.Count) return;
            Place(_racers[racer], distance);
        }

        void OnDestroy()
        {
            foreach (var e in _racers) if (e.Motor != null) Destroy(e.Motor.gameObject);
        }
    }
}
