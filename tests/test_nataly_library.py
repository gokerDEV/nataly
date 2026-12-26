"""Core unit and integration tests for the Nataly library."""

import datetime
import pytest

import nataly
from nataly import (
    ASPECT_DATA,
    SIGNS,
    AstroEngine,
    BodyFilter,
    ChartLayout,
    NatalChart,
    NatalyConfig,
    OrbConfig,
    create_config,
    create_orb_config,
    get_config,
    get_default_orb_config,
    get_ephe_path,
    set_default_orb_config,
    set_ephe_path,
)
from nataly.models import (
    decimal_to_dms_string,
    get_sign,
    parse_dms_to_decimal,
    parse_longitude_to_decimal,
)


class TestPublicExports:
    """Verify package exports and star-import integrity."""

    def test_star_exports_all_present(self) -> None:
        """Every symbol listed in nataly.__all__ must exist on the package."""
        assert len(nataly.__all__) > 20
        for symbol in nataly.__all__:
            assert hasattr(nataly, symbol), f"Symbol '{symbol}' in __all__ is not defined"

    def test_star_import_exec(self) -> None:
        """Executing `from nataly import *` must succeed without NameError/AttributeError."""
        namespace: dict[str, object] = {}
        exec("from nataly import *", namespace)  # noqa: S102
        for symbol in nataly.__all__:
            assert symbol in namespace


class TestConfigAndOrbs:
    """Verify ephemeris path configuration and OrbConfig behavior."""

    def test_bundled_ephe_path_valid(self) -> None:
        """Bundled nataly/ephe directory must exist and validate out of the box."""
        cfg = get_config()
        assert cfg.validate_ephe_path() is True
        assert get_ephe_path() == cfg.ephe_path

    def test_custom_invalid_ephe_path_warns(
        self, tmp_path: pytest.TempPathFactory, caplog: pytest.LogCaptureFixture
    ) -> None:
        """NatalyConfig should return False and log warning when .se1 files are absent."""
        empty_dir = str(tmp_path)
        custom_cfg = create_config(ephe_path=empty_dir)
        assert isinstance(custom_cfg, NatalyConfig)
        assert custom_cfg.validate_ephe_path() is False
        returned = custom_cfg.get_ephe_path()
        assert returned == empty_dir

        original = get_ephe_path()
        try:
            set_ephe_path(empty_dir)
            assert get_config().ephe_path == empty_dir
        finally:
            set_ephe_path(original)

    def test_orb_config_presets_and_from_dict(self) -> None:
        """Test Default, Classical, fallback, and OrbConfig.from_dict integration."""
        default_cfg = create_orb_config("Default")
        classical_cfg = create_orb_config("Classical")
        fallback_cfg = create_orb_config("UnknownPreset")
        assert default_cfg == fallback_cfg
        assert classical_cfg["orb_personal"]["major"] == 7.0

        custom = OrbConfig.from_dict(
            {
                "luminaries": {"Conjunction": 8.0, "Sextile": 4.0},
                "planets": {"Conjunction": 6.0, "Trine": 5.0},
                "angles": {"Conjunction": 2.0},
            }
        )
        assert custom.get("orb_luminaries")["major"] == 8.0
        assert custom.get("orb_luminaries")["sextile"] == 4.0
        assert custom.get("orb_personal")["major"] == 6.0
        assert custom.get("orb_points")["major"] == 2.0
        assert custom.get("nonexistent", {"x": 1.0}) == {"x": 1.0}

        from_orb_obj = create_orb_config(custom_orbs=custom)
        assert from_orb_obj["orb_points"]["major"] == 2.0

        prev_default = get_default_orb_config()
        try:
            set_default_orb_config(custom)
            assert get_default_orb_config()["orb_luminaries"]["major"] == 8.0
            set_default_orb_config(prev_default)
            assert get_default_orb_config() == prev_default
        finally:
            set_default_orb_config(prev_default)


class TestModelsAndConversions:
    """Verify coordinate parsing, formatting, and BodyFilter rules."""

    def test_dms_parsing_and_formatting(self) -> None:
        assert parse_dms_to_decimal(123) == 0.0  # type: ignore[arg-type]
        assert abs(parse_dms_to_decimal("8°30'00\"") - 8.5) < 1e-6
        assert abs(parse_dms_to_decimal("8°30'00\"S") + 8.5) < 1e-6
        assert abs(parse_dms_to_decimal("-15°00'00\"") + 15.0) < 1e-6
        assert abs(parse_dms_to_decimal("bad°xx'") - 0.0) < 1e-6

        assert abs(parse_longitude_to_decimal("0°00'00\"", "Aries") - 0.0) < 1e-6
        assert abs(parse_longitude_to_decimal("15°00'00\"", "Taurus") - 45.0) < 1e-6
        assert abs(parse_longitude_to_decimal("45°00'00\"", None) - 45.0) < 1e-6

        assert decimal_to_dms_string(45.5, "position") == "15°30'00\""
        assert decimal_to_dms_string(45.5, "speed") == "45°30'00\""
        assert get_sign("Aries") is not None
        assert get_sign("NotASign") is None


class TestNatalChartAndEngine:
    """Verify NatalChart calculations, Lilith, house systems, filtering, and transits."""

    @pytest.fixture()
    def sample_chart(self) -> NatalChart:
        birth_dt = datetime.datetime(1990, 2, 27, 7, 15, tzinfo=datetime.timezone.utc)
        return NatalChart(
            person_name="Test Person",
            dt_utc=birth_dt,
            lat=38.4167,
            lon=27.15,
        )

    def test_constants_and_chart_creation(self, sample_chart: NatalChart) -> None:
        assert "Aries" in SIGNS
        assert "Conjunction" in ASPECT_DATA
        assert sample_chart.name == "Test Person"
        assert "NatalChart(name='Test Person'" in repr(sample_chart)
        assert len(sample_chart.houses) == 12
        assert len(sample_chart.get_asteroids()) == 5
        assert len(sample_chart.get_luminaries()) == 2
        assert len(sample_chart.get_axes()) == 4
        assert len(sample_chart.get_lunar_nodes()) == 3

        # Lilith must now be calculated
        lilith_list = sample_chart.get_lilith_bodies()
        assert len(lilith_list) == 1
        assert lilith_list[0].name == "Lilith"
        assert 0.0 <= lilith_list[0].longitude < 360.0

        # Chart angles must have proper declinations matching their house cusps
        ac = sample_chart.get_body_by_name("AC")
        mc = sample_chart.get_body_by_name("MC")
        assert ac is not None and mc is not None
        assert abs(ac.declination - sample_chart.houses[0].declination) < 1e-6
        assert abs(mc.declination - sample_chart.houses[9].declination) < 1e-6

        # Body & House properties
        assert isinstance(ac.signed_dms, str)
        assert ac.absolute_longitude == ac.longitude
        assert isinstance(ac.absolute_dms, str)
        assert isinstance(ac.latitude_dms, str)
        assert isinstance(ac.declination_dms, str)
        assert sample_chart.houses[0].absolute_longitude == sample_chart.houses[0].cusp_longitude
        assert isinstance(sample_chart.houses[0].absolute_dms, str)
        assert isinstance(sample_chart.houses[0].declination_dms, str)

        # Element-modality matrix must sum to 14 standard distribution bodies
        matrix_total = sum(
            cell["count"]
            for row in sample_chart.element_modality_matrix.values()
            for cell in row.values()
        )
        assert matrix_total == 14

    def test_house_systems(self) -> None:
        birth_dt = datetime.datetime(1990, 2, 27, 7, 15, tzinfo=datetime.timezone.utc)
        placidus = NatalChart("P", birth_dt, 38.4167, 27.15, house_system="Placidus")
        whole_sign = NatalChart("W", birth_dt, 38.4167, 27.15, house_system="Whole Sign")
        assert whole_sign.houses[0].cusp_longitude % 30.0 == 0.0
        assert placidus.houses[0].cusp_longitude != whole_sign.houses[0].cusp_longitude

        with pytest.raises(ValueError, match="Unsupported house_system"):
            NatalChart("Invalid", birth_dt, 38.4167, 27.15, house_system="InvalidSys")

    def test_custom_orb_config_on_chart(self) -> None:
        birth_dt = datetime.datetime(1990, 2, 27, 7, 15, tzinfo=datetime.timezone.utc)
        orb_cfg = OrbConfig.from_dict(
            {"luminaries": {"Conjunction": 5.0}, "angles": {"Conjunction": 2.0}}
        )
        chart = NatalChart("OrbTest", birth_dt, 38.4167, 27.15, orb_config=orb_cfg)
        assert len(chart.aspects) > 0

    def test_filtering_methods(self, sample_chart: NatalChart) -> None:
        with pytest.raises(ValueError, match="Invalid body_type"):
            sample_chart.get_bodies_by_type("InvalidType")  # type: ignore[arg-type]

        assert len(sample_chart.get_planets(include_luminaries=True)) == 10
        assert len(sample_chart.get_planets(include_luminaries=False)) == 8
        assert len(sample_chart.get_bodies_by_names(["Sun", "Moon"])) == 2
        assert len(sample_chart.get_bodies_by_signs(["Pisces"])) >= 1
        assert len(sample_chart.get_bodies_by_elements(["Water"])) >= 1
        assert len(sample_chart.get_bodies_by_modalities(["Mutable"])) >= 1
        assert len(sample_chart.get_bodies_by_houses([10, 11])) >= 1
        assert len(sample_chart.get_bodies_by_dignities(["domicile"])) >= 1

        retro = sample_chart.get_retrograde_bodies()
        direct = sample_chart.get_direct_bodies()
        assert len(retro) + len(direct) == len(sample_chart.bodies_dict)

        assert isinstance(sample_chart.get_bodies_in_house(10), list)
        assert isinstance(sample_chart.get_bodies_in_sign("Capricorn"), list)
        assert isinstance(sample_chart.get_bodies_in_element("Earth"), list)
        assert isinstance(sample_chart.get_bodies_in_modality("Cardinal"), list)
        assert isinstance(sample_chart.get_bodies_with_dignity("exaltation"), list)

        # Dict-based and BodyFilter-based comprehensive filter checks
        filtered_via_dict = sample_chart.get_bodies(
            {
                "include_planets": True,
                "include_luminaries": False,
                "include_asteroids": False,
                "include_axes": False,
                "include_lunar_nodes": False,
                "include_lilith": False,
                "exclude_bodies": ["Mercury"],
                "include_elements": ["Earth"],
                "exclude_signs": ["Taurus"],
                "include_modalities": ["Cardinal"],
                "exclude_modalities": ["Fixed"],
                "include_houses": [9, 10],
                "exclude_houses": [1],
                "include_dignities": ["domicile", "exaltation", ""],
                "exclude_dignities": ["fall"],
                "include_retrograde": False,
            }
        )
        assert all(b.name != "Mercury" and b.sign.element == "Earth" for b in filtered_via_dict)

        specific_filter = BodyFilter(
            include_bodies=["Sun"],
            include_signs=["Pisces"],
            exclude_elements=["Fire"],
        )
        only_sun = sample_chart.get_bodies(specific_filter)
        assert [b.name for b in only_sun] == ["Sun"]

    def test_transit_aspect_asymmetry_and_same_body(self, sample_chart: NatalChart) -> None:
        """Transit vs Natal aspects must include same-body aspects (e.g. Sun conjunct Sun)."""
        same_dt_transit = NatalChart(
            person_name="Exact Return",
            dt_utc=sample_chart.datetime_utc,
            lat=sample_chart.latitude,
            lon=sample_chart.longitude,
        )
        engine = AstroEngine()
        cross_aspects = engine.get_aspects(same_dt_transit.bodies_dict, sample_chart.bodies_dict)
        sun_to_sun = [
            a
            for a in cross_aspects
            if a.body1.name == "Sun" and a.body2.name == "Sun" and a.aspect_type == "Conjunction"
        ]
        assert len(sun_to_sun) == 1
        assert abs(sun_to_sun[0].orb) < 1e-6


class TestChartLayout:
    """Verify geometric ChartLayout for single natal and bi-wheel transit charts."""

    def test_natal_and_transit_layout(self) -> None:
        natal_dt = datetime.datetime(1990, 2, 27, 7, 15, tzinfo=datetime.timezone.utc)
        transit_dt = datetime.datetime(2025, 3, 20, 12, 0, tzinfo=datetime.timezone.utc)
        natal_chart = NatalChart("Natal", natal_dt, 38.4167, 27.15)
        transit_chart = NatalChart("Transit", transit_dt, 38.4167, 27.15)

        single_layout = ChartLayout(natal_chart, radius=400, rotation_angle=15.0)
        single_data = single_layout.get_data()
        assert single_data["radius"] == 400
        assert single_data["center"] == (400, 400)
        assert single_data["rotation_angle"] == 15.0
        assert len(single_data["natal"]["houses"]) == 12
        assert len(single_data["natal"]["bodies"]) == len(natal_chart.bodies_dict)
        assert len(single_data["natal"]["aspects"]) == len(natal_chart.aspects)
        assert single_data["transit"] is None

        biwheel_layout = ChartLayout(natal_chart, transit_chart=transit_chart)
        biwheel_data = biwheel_layout.get_data()
        assert biwheel_data["transit"] is not None
        assert len(biwheel_data["transit"]["bodies"]) == len(transit_chart.bodies_dict)
        assert len(biwheel_data["transit"]["aspects"]) > 0

    def test_timezone_aware_non_utc_normalization(self) -> None:
        tz_plus2 = datetime.timezone(datetime.timedelta(hours=2))
        local_aware = datetime.datetime(1990, 2, 27, 9, 15, tzinfo=tz_plus2)
        utc_aware = datetime.datetime(1990, 2, 27, 7, 15, tzinfo=datetime.timezone.utc)

        chart_local = NatalChart("LocalAware", local_aware, 38.4167, 27.15)
        chart_utc = NatalChart("UtcAware", utc_aware, 38.4167, 27.15)

        assert chart_local.datetime_utc == chart_utc.datetime_utc
        assert (
            abs(chart_local.bodies_dict["AC"].longitude - chart_utc.bodies_dict["AC"].longitude)
            < 1e-9
        )
