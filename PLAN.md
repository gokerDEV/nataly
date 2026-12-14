# Nataly Güncelleme, Düzeltme ve Lisans Geçiş Planı

Bu plan, `nataly` kütüphanesindeki lisans uyumluluğu, hesaplama ve kod hataları, paketleme tutarsızlıkları, dokümantasyon sorunları, test eksikleri ve modernizasyon adımlarını öncelik sırasına göre tanımlar.

---

## 1. Lisans Değişikliği (Öncelikli — Yasal Uyumluluk): MIT → GNU AGPL-3.0

`pyswisseph` ve Swiss Ephemeris (`ephe/*.se1`) AGPL-3.0 (copyleft) lisanslı olduğu için tüm projenin AGPL-3.0 uyumlu hale getirilmesi gerekiyor.

- [x] `LICENSE` dosyasını tam **GNU Affero General Public License v3.0 (AGPL-3.0)** metniyle değiştir.
- [x] `pyproject.toml` içindeki lisans bilgisini modern SPDX formatına uygun şekilde (`license = "AGPL-3.0-or-later"` veya `license = {file = "LICENSE"}`) güncelle; setuptools PEP 639 uyumluluğunu kontrol ederek gerekirse classifier'ı `License :: OSI Approved :: GNU Affero General Public License v3 or later (AGPLv3+)` olarak ayarla.
- [x] Ana kaynak dosyalarının (`nataly/*.py`) başına kısa AGPL-3.0 telif ve lisans bildirim başlığını ekle.
- [x] `README.md` içindeki **License** bölümünü AGPL-3.0 olarak güncelle ve **Swiss Ephemeris (Astrodienst AG)** / `pyswisseph` telif ve lisans atfını açıkça ekle.
- [x] `CHANGELOG.md` içine lisans değişikliği notunu (breaking/legal change olarak) ekle.
- [ ] Yeni sürüm yayınlandıktan sonra GitHub repository lisans algılamasını ve PyPI paket sayfasındaki lisans bilgisini doğrula.

---

## 2. Kritik Hesaplama, API ve Export Hatalarının Düzeltilmesi

### 2.1. Hesaplama ve Motor (`nataly/engine.py` & `nataly/constants.py`) Hataları
- [x] **Ev Başlangıcı (House Cusp) Deklinasyon Formülü:** `engine.py` içindeki hatalı küçük açı yaklaşımını (`obliquity * sin(lon)`) gerçek küresel trigonometri formülüyle (`arcsin(sin(true_obliquity) * sin(lon))`) ve `swe.calc_ut(jd_utc, swe.ECL_NUT)[0][0]` gerçek ekliptik eğikliği (true obliquity) ile değiştir.
- [x] **Açıların (AC, MC, IC, DC) Deklinasyonları:** `chart_angles` için `0.0` bırakılan deklinasyon değerlerini ekliptik boylamları üzerinden doğru formülle hesapla (1., 10., 4. ve 7. ev başlangıçlarıyla tutarlı hale getir).
- [x] **`Lilith` Hesaplaması:** `constants.py` içinde `PLANET_MAPPING_SWE["Lilith"] = None` olduğu için hiç hesaplanmayan `Lilith`'i Swiss Ephemeris'e (`swe.MEAN_APOG` — Mean Black Moon Lilith) bağla ve hesaplamaya dahil et.
- [x] **Transit Aspect (İki Harita Karşılaştırması) Hatası:** `AstroEngine.get_aspects(bodies1, bodies2)` içinde `body1.name == body2.name` atlamasını ve `tuple(sorted(...))` simetrik çift elemesini **yalnızca tek harita (`bodies2 is None` veya `bodies1 is bodies2`)** durumunda uygula; transit-natal karşılaştırmalarında aynı isimli gök cisimleri (ör. Transit Güneş – Natal Güneş) ve ters çiftlerin (Transit A – Natal B ile Transit B – Natal A) eksiksiz hesaplanmasını sağla.
- [x] **Zaman Hassasiyeti (Saniye Desteği):** `engine.py` içindeki `swe.julday` çağrısına `dt_utc.second / 3600.0` (ve mikro-saniye) katkısını ekle; `utils.to_utc` fonksiyonunun hem `YYYY-MM-DD HH:MM` hem de `YYYY-MM-DD HH:MM:SS` formatlarını desteklemesini ve UTC `tzinfo` bilgisini tutarlı döndürmesini sağla.
- [x] **Ev Sistemi (House System) Desteği:** `swe.houses(jd_utc, lat, lon, b'P')` içinde sabit kodlanmış Placidus yerine `NatalChart` ve `AstroEngine`'e yapılandırılabilir `house_system` parametresi (varsayılan Placidus `'P'`, alternatifler Whole Sign `'W'`, Koch `'K'`, Equal `'E'` vb.) ekle.

### 2.2. Veri Modelleri, Layout ve Yapılandırma (`models.py`, `layout.py`, `utils.py`)
- [x] **`OrbConfig` Uyumsuzluğu:** `models.py` içindeki `OrbConfig` sınıfı ile `constants.py`/`config.py` içindeki `ORB_CONFIGS` sözlük yapısını uyumlu hale getir; `AstroEngine` hem `OrbConfig` nesnesini hem de `dict` yapısını hatasız (`AttributeError` vermeden) kabul etsin.
- [x] **`ChartLayout` Transit Desteği:** `layout.py` içinde parametre olarak alınıp yoksayılan `transit_chart` ve `transit_vs_natal_aspects` verilerini işleyerek `get_data()["transit"]` çıktısını üret (ayrıca dosya başındaki `# natali/layout.py` yazım hatasını düzelt).
- [x] **Global Logging Kirliliği:** `nataly/utils.py` import edildiğinde çalışan `logging.basicConfig(level=logging.INFO)` çağrısını kaldır, kütüphane standardı olarak `logging.getLogger(__name__).addHandler(logging.NullHandler())` kullan.

### 2.3. Şablon Kalıntıları ve Bozuk Export'ların Temizlenmesi
- [x] `nataly/__init__.py` içindeki `__all__` listesini düzelt: import edilmemiş sembolleri (`PLANET_SYMBOLS`, `PLANET_NAMES`, `AXES_NAMES`, `MAJOR_ASPECTS`, `LUMINARIES`, `MAJOR_PLANETS`, `ASTEROIDS`, `LUNAR_NODES`, `LILITH_BODIES`, `ANGLES`, `PLANETS`, `ALL_BODIES`) ya `constants.py` içinde tanımlayıp import et ya da kullanılmayanları `__all__`'dan çıkar; `nataly/utils.py` içindeki `__all__` listesine `to_utc`'yi ekle.
- [x] Şablondan kalma ve astrolojiyle ilgisiz `nataly/core.py` modülünü (`NatalyCore`, `example_function`, `process_data`, `create_core`) kaldır; `nataly/__init__.py`, `tests/test_core.py` ve `examples/basic_usage.py` içindeki tüm referanslarını temizle.
- [x] `nataly/utils.py` içindeki şablondan kalma ve kütüphanede kullanılmayan genel dosya/veri fonksiyonlarını (`save_to_json`, `load_from_json`, `validate_data`, `create_directory`, `get_file_info`, `format_timestamp`) gözden geçir; astroloji kapsamı dışındakileri temizleyip `test_utils.py`'yi güncelle.
- [x] `from nataly import *` davranışını doğrulayan bir birim testi ekle.

---

## 3. Ephemeris Dosyaları ve Paketleme Tutarsızlığının Giderilmesi

- [x] **Paket İçi Ephemeris Dağıtımı (Önerilen Strateji):**
  - Kök dizindeki `ephe/*.se1` dosyalarını `nataly/ephe/` altına taşı ve pakete dahil et.
  - `pyproject.toml` içine `[tool.setuptools.packages.find]` ve `[tool.setuptools.package-data]` (`nataly = ["ephe/*.se1"]`) ayarlarını ekle; `MANIFEST.in` ile tam uyumlu hale getir.
- [x] **Varsayılan `ephe_path` Çözümlemesi:**
  - `NatalChart.__init__` ve `AstroEngine.__init__` içindeki kırılgan `ephe_path='./nataly/ephe'` varsayılan değerini `ephe_path: Optional[str] = None` yap.
  - `ephe_path is None` olduğunda `config.get_ephe_path()` üzerinden paket içi `nataly/ephe` dizinini otomatik kullan; kullanıcı özel bir `ephe_path` verirse onu uygula.
- [x] **Sabit Kodlanmış Yolların Temizlenmesi:**
  - `examples/` altındaki dosyalarda yer alan makineye özel mutlak yolları (`/Users/goker/codes/nataly/ephe`) ve `tests/` dosyalarının import anında çalışma dizinine bağımlı `./ephe` kontrollerini kaldırıp paket içi varsayılan yolu kullanacak şekilde sadeleştir.
- [x] `README.md` içindeki birbiriyle çelişen *"otomatik dahil"* vs. *"ephe_path zorunludur"* ifadelerini tekilleştir.

---

## 4. Dokümantasyon Temizliği (`README.md` ve `CHANGELOG.md`)

- [x] `README.md` ve `CHANGELOG.md` içindeki **"AI Agent Apology"** metinlerini tamamen kaldır.
- [x] `CHANGELOG.md` içindeki hatalı/placeholder tarihleri (`2024-12-19`, `2024-01-XX`) git geçmişine göre düzelt ve ev deklinasyonu için yazılmış hatalı formül açıklamasını güncelle.
- [x] `README.md` içindeki eski/yanlış bağımlılık bilgilerini düzelt:
  - `swisseph>=2.10.0` → `pyswisseph>=2.10.3.2`
  - Kaldırılmış olan `pytz>=2021.1` ve kullanılmayan opsiyonel bağımlılık (`numpy`, `pandas`, `matplotlib`, `seaborn`) listesini gerçek `pyproject.toml` ile uyumlu hale getir.
- [x] `README.md` içindeki tüm kod örneklerinin (özellikle `OrbConfig`, `ChartLayout`, `Transit Analysis`, `ephe_path`) güncel API ile hatasız çalıştığını doğrula.

---

## 5. Çalışma Dizini ve Git Temizliği

- [x] Değişmiş ve untracked dosyaları temizle / düzenle:
  - Geçici çıktı dosyalarını (`astrological_report.txt`, `nataly_example_data.json`) repodan/çalışma dizininden temizle ve `.gitignore`'a ekle.
  - `examples/basic_usage.py` dosyasını `core.py` kalıntılarından arındırıp gerçek astroloji kullanım örneğine dönüştür.
  - `examples/reference_1_test.py` ve `examples/reference_2_*.py` dosyalarından faydalı olanları temizleyip düzenle, mükerrer deneme script'lerini kaldır.
  - `tests/references_2.py` ve `tests/test_reference_2.py` dosyalarını düzeltilmiş halleriyle test süitine dahil et.

---

## 6. Test Altyapısı ve Kapsamının İyileştirilmesi

- [x] `tests/test_nataly_library.py` içindeki eksik `import pytest` ifadesini ekle ve gereksiz `try/except pytest.skip` bloklarını gerçek assertion'lara dönüştür.
- [x] `tests/test_reference_2.py` içindeki ev başlangıcı (house cusp) hatasını gider: astro.com referans koordinatı olan `BIRTH_LOCATION` (`41°01'N, 29°01'E` → `41 + 1/60, 29 + 1/60`) ile `BIRTH_LOCATION_DETAILED` ayrımını netleştirerek referans testinin %100 geçmesini sağla; ayrıca gezegen ve ev deklinasyon karşılaştırmalarını da bu teste ekle.
- [x] `tests/test_reference.py` ve `tests/test_reference_2.py` dosyalarını script yapısından çıkarıp `pytest` tarafından otomatik çalıştırılan `test_*` fonksiyonlarına (`assert` ile doğrulayan) dönüştür.
- [x] Yeni düzeltilen özellikler ve düşük coverage'a sahip modüller için birim testler ekle:
  - `nataly/layout.py` (natal + transit layout)
  - `nataly/config.py` (`NatalyConfig`, `ephe_path`, `OrbConfig`)
  - `nataly/models.py` (DMS dönüşümleri, `BodyFilter`, `Body`/`House`/`Aspect` özellikleri)
  - `nataly/engine.py` (`Lilith`, açı deklinasyonları, transit-natal aynı gezegen açıları, farklı ev sistemleri)
- [x] Hedef: Tüm testlerin `pytest` ile herhangi bir dizinden çalıştırıldığında geçmesi ve toplam coverage'ın **%85+** seviyesine çıkarılması.

---

## 7. Tip Güvenliği, Modernizasyon ve CI/CD Güncellemesi

- [x] **Python Sürüm Desteği (`>=3.10`):**
  - `pyproject.toml` içinde `requires-python = ">=3.10"` yap ve classifier'ları `3.10`, `3.11`, `3.12`, `3.13` olarak güncelle.
  - `pyproject.toml` içindeki `[tool.black]` (`target-version = ['py310']`) ve `[tool.mypy]` (`python_version = "3.10"`) hedeflerini `3.7`'den `3.10`'a yükselt.
- [x] **Tip Anotasyonları ve `mypy` Uyumluluğu:**
  - `engine.py` ve `layout.py` içindeki geçersiz tuple dönüş tipi yazımlarını (`-> (float, float)` → `-> tuple[float, float]`) ve eksik fonksiyon tip anotasyonlarını `disallow_untyped_defs = true` kuralıyla tam uyumlu olacak şekilde düzelt.
  - PEP 561 tip desteği bildirimi için `nataly/py.typed` işaret dosyasını ekle (ve `package-data` içine dahil et).
- [x] **Paket Yapılandırması ve Yardımcı Dosyaların Sadeleştirilmesi:**
  - `setup.py` ve mükerrer `requirements.txt` dosyalarını kaldırıp tüm bağımlılık ve metadata yönetimini tek kaynak olarak `pyproject.toml` üzerinden yap (`MANIFEST.in` içinden `requirements.txt` satırını temizle).
  - `Makefile` içindeki eski `python setup.py sdist bdist_wheel` ve `python setup.py check` komutlarını `python -m build` ve `twine check dist/*` olarak güncelle (`build` ve `twine` paketlerini `dev` bağımlılıklarına ekle).
- [x] **GitHub Actions (`.github/workflows/python-app.yml`) Güncellemesi:**
  - Python test matrisini `["3.10", "3.11", "3.12", "3.13"]` yap.
  - CI pipeline'ına `black --check`, `flake8` (veya `ruff`) ve `mypy nataly/` adımlarını ekle.
  - `build` ve `publish` job'larındaki tekrar eden `pip install build` adımlarını temizle, `publish` Python sürümünü `3.12`'ye güncelle ve `twine upload` öncesine `twine check dist/*` doğrulaması ekle.

---

## 8. Doğrulama ve Sürüm Yayını (`0.2.0`)

- [x] Versiyonu `0.2.0` olarak güncelle (`pyproject.toml`, `nataly/__init__.py`, `CHANGELOG.md`) — AGPL-3.0 lisans geçişi ve `core.py` şablon temizliği nedeniyle minor/breaking sürüm artışı.
- [x] Tüm kalite ve paketleme kontrollerini lokalde çalıştırıp doğrula:
  - `pytest` (coverage %85+ kontrolü)
  - `flake8 nataly/ tests/`, `black --check nataly/ tests/`, `mypy nataly/`
  - `python -m build` ve `twine check dist/*`
  - Oluşan `.whl` ve `.tar.gz` arşivlerinin içeriğini kontrol et (`LICENSE`, `nataly/py.typed` ve `nataly/ephe/*.se1` dosyalarının eksiksiz paketlendiğini ve kurulum sonrası harici `ephe_path` vermeden çalıştığını doğrula).
- [ ] Değişiklikleri commit et, mevcut repo tag standardına uygun tag oluştur (`0.2.0` / `v0.2.0`) ve GitHub / PyPI sürümünü yayınla.
