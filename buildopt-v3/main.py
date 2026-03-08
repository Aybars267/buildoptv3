# main.py  –  CLI arayüzü (güncel API ile)
from cost_engine import (
    calculate_concrete_cost, calculate_rebar_cost,
    calculate_duration, calculate_profit, calculate_roi,
)

def main():
    print("=== BuildOpt CLI ===")
    concrete_volume = float(input("Beton miktarı (m³): "))
    rebar_weight    = float(input("Donatı miktarı (ton): "))
    concrete_price  = float(input("Beton birim fiyatı (TL/m³) [3000]: ") or 3000)
    rebar_price     = float(input("Donatı birim fiyatı (TL/ton) [25000]: ") or 25000)
    sale_price      = float(input("Toplam satış geliri (TL): "))
    floor_count     = int(input("Kat sayısı: "))

    concrete_cost = calculate_concrete_cost(concrete_volume, concrete_price)
    rebar_cost    = calculate_rebar_cost(rebar_weight, rebar_price)
    total_cost    = concrete_cost + rebar_cost
    duration      = calculate_duration(floor_count)
    profit        = calculate_profit(total_cost, sale_price)
    roi           = calculate_roi(total_cost, profit)

    print("\n--- SONUÇ ---")
    print(f"Beton Maliyeti:   {concrete_cost:,.0f} TL")
    print(f"Donatı Maliyeti:  {rebar_cost:,.0f} TL")
    print(f"Toplam Maliyet:   {total_cost:,.0f} TL")
    print(f"Tahmini Süre:     {duration:.1f} ay")
    print(f"Beklenen Kâr:     {profit:,.0f} TL")
    print(f"ROI:              {roi:.1f}%")

if __name__ == "__main__":
    main()
