// ArtSource/tools/adlar.py üretir; elle değiştirme.
namespace ApexBrake.Localization
{
    /// <summary>17 dünyanın, 170 bölümün ve 85 arabanın adları.</summary>
    public static class WorldNames
    {
        public const int Count = 17;
        static bool Tr => LanguageService.Current == LanguageService.Turkish;
        static string At(string[] a, int i) => a[i < 0 ? 0 : i >= a.Length ? a.Length - 1 : i];
        public static string World(int world) => At(Tr ? WorldTr : WorldEn, world - 1);
        public static string Level(int world, int level) => At(Tr ? LevelTr : LevelEn, (world - 1) * 10 + level - 1);
        /// <summary>Araba adı (dünya 1..17, araba 0..4).</summary>
        public static string Car(int world, int car) => At(Tr ? CarTr : CarEn, (world - 1) * 5 + car);

        static readonly string[] WorldTr =
        {
            "Şehir", "Yarış Pisti", "Kar", "Çöl", "Orman", "Sahil", "Liman", "Dağ Geçidi", "Volkan", "Otoyol", "Kanyon", "Sanayi", "Yağmurlu Metropol", "Maden", "Yer Altı Suları", "Neon Gece", "Uzay"
        };
        static readonly string[] WorldEn =
        {
            "City", "Race Track", "Snow", "Desert", "Forest", "Beach", "Harbor", "Mountain Pass", "Volcano", "Highway", "Canyon", "Industry", "Rainy Metropolis", "Mine", "Underground Waters", "Neon Night", "Space"
        };
        static readonly string[] LevelTr =
        {
            "Gün Doğumu Sprinti", "Çarşı Caddesi", "İnşaat Yolu", "Saat Kulesi", "Dar Geçit", "Köprü Altı", "Vinç Meydanı", "Kapalı Şerit", "Gökdelenler", "Su Kulesi Finali",
            "Isınma Turu", "Tribün Önü", "Pit Çıkışı", "Çift Viraj", "Köprü Altı", "Gece Etabı", "Yağmur Lastiği", "Ekran Virajı", "Son Tur", "Büyük Ödül",
            "İlk Kar", "Çam Yokuşu", "Teleferik Hattı", "Buz Kemeri", "Donmuş Göl", "Ralli Etabı", "Sarp Dönüş", "Tipi", "Buzul Duvarı", "Çığ",
            "Kum Yolu", "Kaktüs Vadisi", "Eski Benzinlik", "Kaya Kemeri", "Kanyon", "Petrol Sahası", "Ralli İzi", "Sert Zemin", "Taş Kapı", "Kum Fırtınası",
            "Patika", "Kereste Yolu", "Tomruk Yolu", "Bıçkıhane", "Çelik Köprü", "Çamur Deresi", "Sık Ağaçlar", "Şelale", "Kütük Yokuşu", "Dev Ağaç",
            "Kumsal", "Palmiye Bulvarı", "İskele", "Deniz Feneri", "Marina", "Tekne Çekeği", "Dalgakıran", "Med Cezir", "Fırtına Kıyısı", "Dev Dalga",
            "Gümrük Kapısı", "Rıhtım Yolu", "Konteyner Sokağı", "Palet Sahası", "Vinç Altı", "Dar Koridor", "Fırtınalı İskele", "Yakıt Rıhtımı", "Gece Sevkiyatı", "Rıhtım Dalgası",
            "Etek Yolu", "Kızıl Orman", "İlk Firkete", "Taş Tünel", "Viyadük", "Kaya Perdesi", "Şelale Dönemeci", "Sisli Zirve", "Verici Yolu", "Geçit Rekoru",
            "Kül Ovası", "Bazalt Geçidi", "Kömür Ocağı", "Lav Köprüsü", "Gaz Bacaları", "Kor Yağmuru", "Yanık Orman", "Krater Kıyısı", "Uyanış", "Patlama",
            "Gişe Çıkışı", "Boş Şerit", "Yol Çalışması", "Viyadük Geçidi", "Akaryakıt Durağı", "Gece Işıkları", "Bağlantı Yolu", "Sağanak", "Levha Kemeri", "Tam Gaz",
            "Kanyon Ağzı", "Kızıl Duvarlar", "Çelik Köprü", "Vagon Hattı", "Denge Taşı", "Kuru Dere", "Uçurum Atlayışı", "Toz Duvarı", "Demiryolu Köprüsü", "Baraj Kapağı",
            "Fabrika Kapısı", "Boru Hattı", "Çelikhane", "Silo Sahası", "Vana Arızası", "Trafo Merkezi", "Konveyör Altı", "Rafineri", "Küre Tank", "Baca Çöküyor",
            "Yağmur Başlıyor", "Neonlu Cadde", "Metro Üstgeçidi", "Meydan", "Su Baskını", "Buhar Izgaraları", "Çatı Deposu", "Kesinti", "Cam Kule", "Sağanak Finali",
            "Ocak Girişi", "Cevher Yolu", "Kırıcı", "Konveyör", "Kademe İnişi", "Toz Bulutu", "Yakıt Deposu", "Eleme Tesisi", "Kepçe Çarkı", "Basamak Çöküyor",
            "Mağara Ağzı", "Damlataş", "Kristal Koridor", "Maden Rayı", "Yeraltı Nehri", "Gayzer Alanı", "Su Çarkı", "Karanlık Oda", "Dev Kristal", "Tavan Çöküyor",
            "Işıklı Cadde", "Gece Çarşısı", "Lazer Çiti", "Veri Yolu", "Trafo", "Uçan Tabelalar", "Üst Geçit", "Kesinti", "Yüksek Gerilim", "Holo Kule",
            "İniş Alanı", "Kubbe Şehir", "Krater", "Güneş Panelleri", "Uydu İstasyonu", "Yakıt Deposu", "Halka Kemer", "Kargo Hattı", "Göktaşı Yağmuru", "Fırlatma"
        };
        static readonly string[] LevelEn =
        {
            "Sunrise Sprint", "Market Street", "Roadworks", "Clock Tower", "Narrow Pass", "Under the Bridge", "Crane Square", "Closed Lane", "Skyscrapers", "Water Tower Final",
            "Warm-Up Lap", "Grandstand Front", "Pit Exit", "Double Corner", "Under the Bridge", "Night Stage", "Rain Tires", "Screen Corner", "Last Lap", "Grand Prix",
            "First Snow", "Pine Climb", "Cable Car Line", "Ice Arch", "Frozen Lake", "Rally Stage", "Steep Turn", "Blizzard", "Glacier Wall", "Avalanche",
            "Sand Road", "Cactus Valley", "Old Gas Station", "Rock Arch", "Canyon", "Oil Field", "Rally Trail", "Hard Ground", "Stone Gate", "Sandstorm",
            "Footpath", "Timber Road", "Log Road", "Sawmill", "Steel Bridge", "Mud Creek", "Deep Woods", "Waterfall", "Stump Climb", "Giant Tree",
            "Beach Road", "Palm Boulevard", "Pier", "Lighthouse", "Marina", "Boat Yard", "Breakwater", "High Tide", "Storm Coast", "Giant Wave",
            "Customs Gate", "Quay Road", "Container Alley", "Pallet Yard", "Under the Crane", "Narrow Corridor", "Stormy Pier", "Fuel Dock", "Night Shipment", "Quay Wave",
            "Foothill Road", "Red Forest", "First Hairpin", "Stone Tunnel", "Viaduct", "Rock Screen", "Waterfall Bend", "Misty Peak", "Mast Road", "Pass Record",
            "Ash Plain", "Basalt Pass", "Coal Pit", "Lava Bridge", "Gas Vents", "Ember Rain", "Burnt Forest", "Crater Rim", "Awakening", "Eruption",
            "Toll Exit", "Empty Lane", "Road Work", "Viaduct Pass", "Fuel Stop", "Night Lights", "Link Road", "Downpour", "Sign Gantry", "Full Throttle",
            "Canyon Mouth", "Red Walls", "Steel Bridge", "Wagon Line", "Balancing Rock", "Dry Creek", "Cliff Jump", "Dust Wall", "Railway Bridge", "Dam Gate",
            "Factory Gate", "Pipeline", "Steelworks", "Silo Yard", "Valve Failure", "Power Substation", "Under the Conveyor", "Refinery", "Sphere Tank", "Falling Chimney",
            "Rain Begins", "Neon Avenue", "Metro Overpass", "The Square", "Flood", "Steam Grates", "Rooftop Tanks", "Blackout", "Glass Tower", "Downpour Final",
            "Pit Entrance", "Ore Road", "Crusher", "Conveyor", "Bench Descent", "Dust Cloud", "Fuel Depot", "Screening Plant", "Bucket Wheel", "Falling Bench",
            "Cave Mouth", "Dripstone", "Crystal Corridor", "Mine Rails", "Underground River", "Geyser Field", "Water Wheel", "Dark Chamber", "Giant Crystal", "Falling Ceiling",
            "Bright Avenue", "Night Market", "Laser Fence", "Data Road", "Transformer", "Flying Signs", "Overpass", "Blackout", "High Voltage", "Holo Tower",
            "Landing Zone", "Dome City", "Crater", "Solar Panels", "Satellite Station", "Fuel Depot", "Ring Arch", "Cargo Line", "Meteor Shower", "Launch"
        };
        static readonly string[] CarTr =
        {
            "Sokak coupesi", "Sıcak hatchback", "Kaslı coupe", "Turbo sedan", "Kama süper araç",
            "Pist GT'si", "Turing sedanı", "Kupa hatchi", "Dayanıklılık prototipi", "Klasik yarışçı",
            "Ralli coupesi", "Etap vagonu", "Kuyruk motorlu kış coupesi", "Çivili hatchback", "Buz pisti prototipi",
            "Çöl akıncısı", "Çöl yarış kamyoneti", "Kum böceği", "Çöl geçişi aracı", "Kum rüzgârı prototipi",
            "Orman kurdu", "Köşeli ralli hatchback'i", "Tomruk yolu canavarı", "Klasik ralli coupe'si", "Orta motorlu orman yarışçısı",
            "Mercan kıyı GT'si", "Dalga kaması", "Sörfçü steyşını", "Plaj böceği", "Marina grand touring",
            "Rıhtım kurdu", "Vinç operatörü", "Açık deniz prototipi", "Mavna kamyoneti", "Liman feneri coupe'si",
            "Zirve tırmanıcısı", "Kaya keçisi hatchback", "Viraj ustası sedan", "Tırmanış prototipi", "Klasik geçit GT'si",
            "Magma", "Obsidyen coupe", "Kor avcısı", "Kül fırtınası sedan", "Krater prototipi",
            "Şerit avcısı", "Gece kurdu sedan", "Rampa kaması", "Uzun yol steyşını", "Tam gaz prototipi",
            "Uçurum coupe", "Çakal", "Demiryolu klasiği", "Yarık ralli", "Denge kaması",
            "Pres hatch", "Örs", "Kaynak kaması", "Vardiya sedan", "Turbo GT",
            "Sağanak GT", "Son metro sedanı", "Çatı kedisi", "Gece ekspresi", "Cam gövdeli prototip",
            "Cevher coupe", "Damar avcısı", "Granit steyşın", "Ocakbaşı kamyoneti", "Elmas kama",
            "Fenerci hatch", "Ametist coupe", "Sarkıt steyşın", "Obruk kamyoneti", "Yeraltı ışığı prototipi",
            "Lazer kama", "Gece yarısı GT", "Turkuaz gece hatch'i", "Mor ötesi sedan", "Yüksek gerilim prototipi",
            "Yörünge prototipi", "Turkuaz astro coupe", "Sarı gezegen aracı", "Bulutsu kaması", "Kızıl gezegen vagonu"
        };
        static readonly string[] CarEn =
        {
            "Street Coupe", "Hot Hatchback", "Muscle Coupe", "Turbo Sedan", "Wedge Supercar",
            "Track GT", "Touring Sedan", "Cup Hatch", "Endurance Prototype", "Classic Racer",
            "Rally Coupe", "Stage Wagon", "Rear-Engine Winter Coupe", "Studded Hatchback", "Ice Track Prototype",
            "Desert Raider", "Desert Race Truck", "Sand Buggy", "Desert Crosser", "Sand Wind Prototype",
            "Forest Wolf", "Boxy Rally Hatchback", "Log Road Beast", "Classic Rally Coupe", "Mid-Engine Forest Racer",
            "Coral Coast GT", "Wave Wedge", "Surfer Wagon", "Beach Buggy", "Marina Grand Tourer",
            "Dock Wolf", "Crane Operator", "Open Sea Prototype", "Barge Truck", "Harbor Light Coupe",
            "Summit Climber", "Mountain Goat Hatchback", "Corner Master Sedan", "Hill Climb Prototype", "Classic Pass GT",
            "Magma", "Obsidian Coupe", "Ember Hunter", "Ash Storm Sedan", "Crater Prototype",
            "Lane Hunter", "Night Wolf Sedan", "Ramp Wedge", "Long Haul Wagon", "Full Throttle Prototype",
            "Cliff Coupe", "Coyote", "Railway Classic", "Rift Rally", "Balance Wedge",
            "Press Hatch", "Anvil", "Welding Wedge", "Shift Sedan", "Turbo GT",
            "Downpour GT", "Last Metro Sedan", "Roof Cat", "Night Express", "Glass Body Prototype",
            "Ore Coupe", "Vein Hunter", "Granite Wagon", "Coal Face Truck", "Diamond Wedge",
            "Lantern Hatch", "Amethyst Coupe", "Stalactite Wagon", "Sinkhole Truck", "Underground Light Prototype",
            "Laser Wedge", "Midnight GT", "Turquoise Night Hatch", "Ultraviolet Sedan", "High Voltage Prototype",
            "Orbit Prototype", "Turquoise Astro Coupe", "Yellow Planet Rover", "Nebula Wedge", "Red Planet Wagon"
        };
    }
}
