#!/usr/bin/env python3
"""
Enhanced Natal Chart Report for Reference 2
Jane Doe - March 28, 1997, 4:00 PM UTC, Uskudar, Istanbul, Turkey
Shows both relative and absolute longitude, plus declination data
"""

from nataly import NatalChart, to_utc


def print_enhanced_bodies_table(chart, title):
    print(f"\n=== {title} ===")
    print(f"{'Body':<12} {'Type':<10} {'Sign':<12} {'Rel.Long.':<12} {'Abs.Long.':<15} {'House':<5} {'Speed':<12} {'Latitude':<12} {'Declination':<12} {'Dignity':<10}")
    print("-" * 120)
    for body in chart.bodies_dict.values():
        print(f"{body.name:<12} {body.body_type:<10} {body.sign.name:<12} {body.dms:<12} {body.absolute_dms:<15} {body.house:<5} {body.speed:.2f}°/day {body.latitude_dms:<12} {body.declination_dms:<12} {body.dignity or '-':<10}")

def print_planetary_comparison(chart, title):
    print(f"\n=== {title} ===")
    print(f"{'Body':<12} {'Sign':<12} {'Rel.Long.':<12} {'Abs.Long.':<15} {'House':<5} {'Speed':<12} {'Retrograde':<10}")
    print("-" * 90)
    
    # Only show major planets and luminaries
    major_bodies = ['Sun', 'Moon', 'Mercury', 'Venus', 'Mars', 'Jupiter', 'Saturn', 'Uranus', 'Neptune', 'Pluto']
    for body in chart.bodies_dict.values():
        if body.name in major_bodies:
            retrograde = "Yes" if body.is_retrograde else "No"
            print(f"{body.name:<12} {body.sign.name:<12} {body.dms:<12} {body.absolute_dms:<15} {body.house:<5} {body.speed:.2f}°/day {retrograde:<10}")

def print_asteroid_data(chart, title):
    print(f"\n=== {title} ===")
    print(f"{'Asteroid':<12} {'Sign':<12} {'Rel.Long.':<12} {'Abs.Long.':<15} {'House':<5} {'Speed':<12} {'Latitude':<12} {'Declination':<12}")
    print("-" * 100)
    
    asteroids = ['Ceres', 'Pallas', 'Juno', 'Vesta', 'Chiron']
    for body in chart.bodies_dict.values():
        if body.name in asteroids:
            print(f"{body.name:<12} {body.sign.name:<12} {body.dms:<12} {body.absolute_dms:<15} {body.house:<5} {body.speed:.2f}°/day {body.latitude_dms:<12} {body.declination_dms:<12}")

def print_node_data(chart, title):
    print(f"\n=== {title} ===")
    print(f"{'Node':<12} {'Sign':<12} {'Rel.Long.':<12} {'Abs.Long.':<15} {'House':<5} {'Speed':<12} {'Retrograde':<10}")
    print("-" * 90)
    
    nodes = ['True Node', 'Mean Node', 'South Node']
    for body in chart.bodies_dict.values():
        if body.name in nodes:
            retrograde = "Yes" if body.is_retrograde else "No"
            print(f"{body.name:<12} {body.sign.name:<12} {body.dms:<12} {body.absolute_dms:<15} {body.house:<5} {body.speed:.2f}°/day {retrograde:<10}")

def print_angle_data(chart, title):
    print(f"\n=== {title} ===")
    print(f"{'Angle':<12} {'Sign':<12} {'Rel.Long.':<12} {'Abs.Long.':<15} {'House':<5}")
    print("-" * 70)
    
    angles = ['AC', 'MC', 'IC', 'DC']
    for body in chart.bodies_dict.values():
        if body.name in angles:
            print(f"{body.name:<12} {body.sign.name:<12} {body.dms:<12} {body.absolute_dms:<15} {body.house:<5}")

def print_reference_comparison(chart, title):
    print(f"\n=== {title} ===")
    print(f"{'Body':<12} {'Ref.Sign':<12} {'Ref.Long.':<12} {'Lib.Sign':<12} {'Lib.Long.':<12} {'Abs.Long.':<15} {'Status':<8}")
    print("-" * 100)
    
    # Reference data from references_2.py
    reference_data = {
        'Sun': {'sign': 'Aries', 'longitude': '8°0\'44"'},
        'Moon': {'sign': 'Scorpio', 'longitude': '29°6\'19"'},
        'Mercury': {'sign': 'Aries', 'longitude': '23°56\'2"'},
        'Venus': {'sign': 'Aries', 'longitude': '6°45\'48"'},
        'Mars': {'sign': 'Virgo', 'longitude': '22°27\'13"'},
        'Jupiter': {'sign': 'Aquarius', 'longitude': '14°24\'23"'},
        'Saturn': {'sign': 'Aries', 'longitude': '9°57\'54"'},
        'Uranus': {'sign': 'Aquarius', 'longitude': '7°50\'0"'},
        'Neptune': {'sign': 'Capricorn', 'longitude': '29°38\'12"'},
        'Pluto': {'sign': 'Sagittarius', 'longitude': '5°29\'19"'},
        'Mean Node': {'sign': 'Virgo', 'longitude': '28°27\'57"'},
        'True Node': {'sign': 'Virgo', 'longitude': '28°41\'58"'},
        'Chiron': {'sign': 'Scorpio', 'longitude': '0°29\'49"'}
    }
    
    for body in chart.bodies_dict.values():
        if body.name in reference_data:
            ref_data = reference_data[body.name]
            ref_sign = ref_data['sign']
            ref_long = ref_data['longitude']
            lib_sign = body.sign.name
            lib_long = body.dms
            abs_long = body.absolute_dms
            
            # Check if signs match
            sign_match = "✅" if ref_sign == lib_sign else "❌"
            
            print(f"{body.name:<12} {ref_sign:<12} {ref_long:<12} {lib_sign:<12} {lib_long:<12} {abs_long:<15} {sign_match:<8}")

def main():
    """Generate enhanced natal chart report for Reference 2."""
    
    # Birth data for Reference 2
    name = "Jane Doe"
    dob = "1997-03-28 16:00"
    tz_offset = "Z"
    latitude, longitude = 41.0 + 1.0 / 60.0, 29.0 + 1.0 / 60.0  # Uskudar, Istanbul, Turkey

    print("🔮 ENHANCED NATAL CHART REPORT - REFERENCE 2 🔮")
    print("=" * 80)
    print(f"Person: {name}")
    print(f"Birth: {dob} UTC")
    print(f"Location: Uskudar, Istanbul, Turkey ({latitude:.4f}°N, {longitude:.4f}°E)")
    print("=" * 80)
    
    try:
        # Convert to UTC
        birth_dt_utc = to_utc(dob, tz_offset)
        
        # Create natal chart
        chart = NatalChart(
            person_name=name,
            dt_utc=birth_dt_utc,
            lat=latitude,
            lon=longitude,
        )
        
        # Print enhanced tables
        print_enhanced_bodies_table(chart, "ALL BODIES WITH ABSOLUTE LONGITUDE & DECLINATION")
        print_planetary_comparison(chart, "MAJOR PLANETS COMPARISON")
        print_asteroid_data(chart, "ASTEROID DATA")
        print_node_data(chart, "LUNAR NODES DATA")
        print_angle_data(chart, "ANGULAR POINTS DATA")
        print_reference_comparison(chart, "REFERENCE DATA COMPARISON")
        
        # Summary
        print(f"\n=== ENHANCED SUMMARY ===")
        print(f"Total Bodies: {len(chart.bodies_dict)}")
        print(f"Major Planets: {len([b for b in chart.bodies_dict.values() if b.name in ['Sun', 'Moon', 'Mercury', 'Venus', 'Mars', 'Jupiter', 'Saturn', 'Uranus', 'Neptune', 'Pluto']])}")
        print(f"Asteroids: {len([b for b in chart.bodies_dict.values() if b.name in ['Ceres', 'Pallas', 'Juno', 'Vesta', 'Chiron']])}")
        print(f"Lunar Nodes: {len([b for b in chart.bodies_dict.values() if b.name in ['True Node', 'Mean Node', 'South Node']])}")
        print(f"Angular Points: {len([b for b in chart.bodies_dict.values() if b.name in ['AC', 'MC', 'IC', 'DC']])}")
        print(f"Retrograde Bodies: {len([b for b in chart.bodies_dict.values() if b.is_retrograde])}")
        
        print("\n" + "=" * 80)
        print("✅ ENHANCED NATAL CHART REPORT COMPLETE - REFERENCE 2 ✅")
        print("=" * 80)
        
    except Exception as e:
        print(f"\n❌ Error generating report: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main() 